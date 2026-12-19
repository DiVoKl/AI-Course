#!/usr/bin/env python3
"""event_test.py - robustness test for replan() against events the grader does not (yet) generate.
Test code, NOT part of the submission: it uses the course internals to inject events.

It runs one day like grader_b.py (schedule() 30 s limit, each replan() 5 s limit, CPU time), adds extra events,
and checks the result with the official checker (validate_b.check, with the campus valid at each moment).

Scenarios (all on top of the day's own events):
  mystery      - an event kind nobody has seen: {"kind": "mystery"}
  fake_strand  - a "robot_stranded" event for a robot that is fine (replan must not crash or drop it)
  no_charger   - world_change: the charger used most by the plan disappears
  no_road      - world_change: a busy road disappears (only roads whose removal keeps the campus strongly connected)
  slow_charge  - world_change: charge_time doubles (code must read numbers from ctx, not hard-code them)
  small_battery- world_change: capacity drops to 70% (robots above it keep their charge; new charging stops lower)

  python tools/event_test.py team09_scheduler.py --seeds 1 2 3 --scenarios all
  python tools/event_test.py ../teachers_stage2/baseline_b.py --seeds 1 --scenarios no_charger
"""
import argparse, copy, importlib.util, json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
OURS = os.path.dirname(HERE)
TEACH = os.path.join(os.path.dirname(OURS), "teachers_stage2")
sys.path[:0] = [TEACH, OURS]
import campus, fleet, engine, validate_b  # noqa: E402

SCENARIOS = ["mystery", "fake_strand", "no_charger", "no_road", "slow_charge", "small_battery"]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def clone(d):
    n = campus._Data()
    for k, v in d.__dict__.items():
        setattr(n, k, v)
    n.out = [list(x) for x in d.out]
    return n


def rebuild_inn(d):
    d.inn = [[] for _ in range(d.n)]
    for u in range(d.n):
        for e in d.out[u]:
            d.inn[e.to].append((u, e))


def busiest(day, logs, kind):
    cnt = {}
    for lg in logs.values():
        for k, t0, t1, a, b in lg:
            if k == kind:
                key = a if kind == "charge" else (a, b)
                cnt[key] = cnt.get(key, 0) + 1
    return sorted(cnt, key=lambda x: -cnt[x])


def run_day(team_path, router_path, seed, size, mode, extra_events, world_change, rng_seed, overrides=None):
    day = fleet.make_day(seed, size, mode)
    day.events = sorted(list(day.events) + extra_events, key=lambda e: (e["time"], e["kind"]))
    dref = [day.data]
    history = [(0, day.data)]
    rmod = load(router_path, "router_%d" % random.random().__hash__())
    mod = load(team_path, "team_%d" % random.random().__hash__())
    for k, v in (overrides or {}).items():
        setattr(mod, k, v)
    R = engine.Router(dref, rmod.solve, day.router_budget)
    ctx = engine.Context(day, R, random.Random(rng_seed), engine.Log(), dref)
    ctx._deadline = time.process_time() + 30.0
    t0 = time.process_time()
    err = None
    try:
        plan = mod.schedule(ctx.day, ctx)
    except Exception as ex:  # noqa
        plan, err = {}, "%s: %s" % (type(ex).__name__, ex)
    sched = time.process_time() - t0
    replans = []

    def rp(state, ev):
        ctx._deadline = time.process_time() + 5.0
        t1 = time.process_time()
        new, e2 = None, None
        try:
            new = mod.replan(state, ev, ctx)
        except Exception as ex:  # noqa
            e2 = "%s: %s" % (type(ex).__name__, ex)
        secs = time.process_time() - t1
        replans.append({"time": ev["time"], "kind": ev["kind"], "secs": round(secs, 3), "error": e2})
        return None if (secs > 5.0 or e2) else new

    def wc(d, e):
        nd = world_change(d, e)
        history.append((e["time"], nd))
        return nd

    starts = [(r.id, r.start, r.battery, 0, 0) for r in day.robots]
    sim = engine.Sim(day, R, plan, starts, events=day.events, replan=rp, record=True, alpha=day.alpha,
                     service=day.service_time, missed_penalty=day.missed_penalty, data_ref=dref, world_change=wc)
    res = sim.run()

    def data_at(t):
        cur = history[0][1]
        for tt, d in history:
            if tt <= t:
                cur = d
        return cur

    logs = {r.id: r.log for r in sim.robots.values()}
    chk = validate_b.check(day, logs, data_at=data_at)
    return {"cost": chk["cost"], "ok": chk["ok"], "violations": chk["violations"][:2], "schedule_secs": round(sched, 1),
            "schedule_error": err, "replans": replans, "stranded": res.stranded, "missed": chk["missed"],
            "late": len(chk["late"]), "warnings": res.warnings[:3], "n_warnings": len(res.warnings),
            "router_errors": R.stats["errors"], "logs": logs,
            "winners": list(getattr(mod, "_STATS", {}).get("winners", []))}


def scenario(name, base_day, base_logs, t_change):
    """Returns (extra_events, world_change function)."""
    if name == "mystery":
        return [{"time": t_change, "kind": "mystery", "note": "an event kind nobody has seen"}], None
    if name == "fake_strand":
        return [{"time": t_change, "kind": "robot_stranded", "robot": 0}], None
    ev = {"time": t_change, "kind": "world_change", "note": name}
    if name == "no_charger":
        top = busiest(base_day, base_logs, "charge")
        c = top[0] if top else sorted(base_day.data.chargers)[0]
        ev["note"] = "charger %s removed" % c

        def f(d, e, c=c):
            nd = clone(d); nd.chargers = frozenset(x for x in d.chargers if x != c); rebuild_inn(nd); return nd
        return [ev], f
    if name == "no_road":
        d0 = base_day.data
        for (a, b) in busiest(base_day, base_logs, "move"):
            test = [[e for e in d0.out[u] if not (u == a and e.to == b)] for u in range(d0.n)]
            if campus._strongly_connected(d0.n, test):
                break
        ev["note"] = "road %s->%s removed" % (a, b)

        def f(d, e, a=a, b=b):
            nd = clone(d); nd.out[a] = [x for x in nd.out[a] if x.to != b]; rebuild_inn(nd); return nd
        return [ev], f
    if name == "slow_charge":
        def f(d, e):
            nd = clone(d); nd.tc = d.tc * 2; rebuild_inn(nd); return nd
        ev["note"] = "charge_time doubled"
        return [ev], f
    if name == "small_battery":
        def f(d, e):
            nd = clone(d); nd.cap = int(d.cap * 0.7); rebuild_inn(nd); return nd
        ev["note"] = "capacity -> 70%"
        return [ev], f
    raise SystemExit("unknown scenario " + name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("team_file")
    ap.add_argument("--router", default=os.path.join(OURS, "team09_router.py"))
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--size", default="public")
    ap.add_argument("--mode", default="dynamic")
    ap.add_argument("--scenarios", nargs="+", default=["all"])
    ap.add_argument("--at", type=float, default=0.35, help="when the change happens, as a share of the day")
    ap.add_argument("--baseline", action="store_true", help="also run the official baseline on the same scenario")
    ap.add_argument("--out", default=None)
    ap.add_argument("--set", nargs="*", default=[], help="NAME=VALUE constants for OUR file (numbers or True/False)")
    a = ap.parse_args()
    over = {k: eval(v) for k, v in (x.split("=", 1) for x in a.set)}
    names = SCENARIOS if a.scenarios == ["all"] else a.scenarios
    base_path = os.path.join(TEACH, "baseline_b.py")
    rows = []
    for seed in a.seeds:
        plain = run_day(base_path, a.router, seed, a.size, a.mode, [], None, 0)   # where do robots charge/drive?
        day = fleet.make_day(seed, a.size, a.mode)
        t_change = int(a.at * day.day_len) // 10 * 10
        for name in names:
            extra, wc = scenario(name, day, plain["logs"], t_change)
            r = run_day(a.team_file, a.router, seed, a.size, a.mode, extra, wc, seed * 1000, over)
            b = run_day(base_path, a.router, seed, a.size, a.mode, extra, wc, 0) if a.baseline else None
            mx = max([x["secs"] for x in r["replans"]] or [0])
            bad = [x for x in r["replans"] if x["error"]]
            line = ("%s day %s %-13s cost %9.1f%s | sched %.1fs, replans %d (max %.2fs, %d crashed) | stranded %s missed %s "
                    "warnings %d router_err %d checker %s" % (
                        a.size, seed, name, r["cost"], ("  (baseline %9.1f)" % b["cost"]) if b else "",
                        r["schedule_secs"], len(r["replans"]), mx, len(bad), r["stranded"], r["missed"],
                        r["n_warnings"], r["router_errors"], "ok" if r["ok"] else "VIOLATIONS %s" % r["violations"]))
            print(line, flush=True)
            for x in bad[:2]:
                print("      replan crash at t=%s (%s): %s" % (x["time"], x["kind"], x["error"]))
            for w in r["warnings"][:2]:
                print("      warning:", w)
            r.pop("logs")
            rows.append({"seed": seed, "scenario": name, "ours": r,
                         "baseline_cost": b["cost"] if b else None})
    if a.out:
        json.dump(rows, open(a.out, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
