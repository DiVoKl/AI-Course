#!/usr/bin/env python3
"""
grader_b.py - runs your part B scheduler on delivery days, checks everything and reports.

  py grader_b.py team07_b.py                          # public days 1 2 3, static and dynamic
  py grader_b.py team07_b.py --seeds 1007 --show      # your personal day + open the visual replay
  py grader_b.py team07_b.py --size hidden --seeds 77 # bigger days, like the grading days
  py grader_b.py team07_b.py --mode static            # only static days (all orders known at the start)
  py grader_b.py team07_b.py --runs 5                 # 5 runs with different random seeds: mean and spread
  py grader_b.py team07_b.py --predictions predictions_b.json
  py grader_b.py team07_b.py --tiny --seeds 1 2 3 --oracle my_oracle_b.py   # tiny days vs YOUR exact oracle
  py grader_b.py faulty_scheduler.py --router team07.py --seeds 1 2 3       # bug hunt

The robots drive with the part A file named in PART_A_FILE inside your file (or the one given with --router).
Writes results_<your file>.json (kept for grading; contains no personal data) and, with --show, replay files.
"""
import argparse, importlib.util, json, math, multiprocessing as mp, os, random, statistics, sys, time, traceback
import campus, fleet, engine, validate_b

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEDULE_LIMIT = 30.0      # CPU seconds for schedule()
REPLAN_LIMIT = 5.0         # CPU seconds for each replan()
TINY = {"robots": 2, "orders": 5, "downs": 0}


def load_module(path, name="team_solution"):
    folder = os.path.dirname(os.path.abspath(path))
    if folder not in sys.path:
        sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def router_path_of(team_path, router=None):
    if router:
        return os.path.abspath(router)
    src = open(team_path, encoding="utf-8").read()
    import re
    m = re.search(r'^PART_A_FILE\s*=\s*[\'"]([^\'"]+)[\'"]', src, re.M)
    name = m.group(1) if m else None
    if not name or name == "None":
        raise SystemExit("No PART_A_FILE in %s and no --router given." % team_path)
    p = os.path.join(os.path.dirname(os.path.abspath(team_path)), name)
    if not os.path.exists(p):
        raise SystemExit("PART_A_FILE = %r in %s, but %s does not exist. Put your part A solution next to it "
                         "(or run with --router your_part_a_file.py)." % (name, os.path.basename(team_path), p))
    return p


# ------------------------------------------------------------------ one run, in a separate process
def _blocked(*a, **k):
    raise RuntimeError("forbidden: use only ctx and the world given to your router")


def _short_tb():
    lines = traceback.format_exc().strip().splitlines()
    return "\n".join(lines[-6:])


def _worker(team_path, router_path, seed, size, mode, params, rng_seed, conn):
    out = {"status": "ok"}
    try:
        day = fleet.make_day(seed, size, mode, params)
        dref = [day.data]
        mk = campus.make_world
        for name in ("generate_data", "validate_plan", "make_world"):
            setattr(campus, name, _blocked)
        fleet.make_day = _blocked
        rmod = load_module(router_path, "part_a_router")
        mod = load_module(team_path)
        R = engine.Router(dref, rmod.solve, day.router_budget, make_world=mk)
        log = engine.Log()
        ctx = engine.Context(day, R, random.Random(rng_seed), log, dref)
        ctx._deadline = time.process_time() + SCHEDULE_LIMIT
        t0 = time.process_time()
        plan, err = {}, None
        try:
            plan = mod.schedule(ctx.day, ctx)
        except Exception:  # noqa
            err = _short_tb()
        out["schedule_secs"] = round(time.process_time() - t0, 2)
        out["schedule_error"] = err
        out["schedule_over"] = out["schedule_secs"] > SCHEDULE_LIMIT
        out["router_after_schedule"] = dict(R.stats)
        replans = []

        def rp(state, ev):
            ctx._deadline = time.process_time() + REPLAN_LIMIT
            t1 = time.process_time()
            new, e2 = None, None
            try:
                new = mod.replan(state, ev, ctx)
            except Exception:  # noqa
                e2 = _short_tb()
            secs = time.process_time() - t1
            over = secs > REPLAN_LIMIT
            replans.append({"time": ev["time"], "kind": ev["kind"], "secs": round(secs, 3), "error": e2, "over": over})
            return None if (over or e2) else new

        starts = [(r.id, r.start, r.battery, 0, 0) for r in day.robots]
        sim = engine.Sim(day, R, plan, starts, events=day.events, replan=rp, record=True, alpha=day.alpha,
                         service=day.service_time, missed_penalty=day.missed_penalty, data_ref=dref)
        res = sim.run()
        out.update({
            "cost": round(res.cost, 2), "lateness": res.lateness, "work": res.work, "late": res.late,
            "missed": res.missed, "stranded": res.stranded, "queue_wait": res.queue_wait, "end_time": res.end_time,
            "delivered": res.delivered, "warnings": res.warnings, "replans": replans,
            "router": dict(R.stats), "router_failures": R.failures[:20], "what_ifs": ctx.what_ifs,
            "logs": {r.id: r.log for r in sim.robots.values()}, "segs": {r.id: r.segs for r in sim.robots.values()},
            "series": log.series, "notes": log.notes,
            "contract": getattr(mod, "CONTRACT", None)})
    except Exception:  # noqa
        out = {"status": "error", "error": _short_tb()}
    conn.send(out)


def run_once(team_path, router_path, seed, size, mode, params=None, rng_seed=0, events=0):
    parent, child = mp.Pipe(duplex=False)
    pr = mp.Process(target=_worker, args=(team_path, router_path, seed, size, mode, params, rng_seed, child))
    pr.start()
    timeout = SCHEDULE_LIMIT + REPLAN_LIMIT * (events + 5) + 240
    if parent.poll(timeout):
        res = parent.recv()
    else:
        res = {"status": "timeout", "error": "the whole day took longer than %d s" % timeout}
    pr.join(2)
    if pr.is_alive():
        pr.terminate()
    return res


# ------------------------------------------------------------------ grading
def load_reference():
    p = os.path.join(HERE, "reference_b.json")
    return json.load(open(p))["best"] if os.path.exists(p) else {}


def oracle_cost(oracle_path, router_path, seed, params):
    """Runs YOUR oracle (any seed, tiny days only) in this process - it may be slow."""
    day = fleet.make_day(seed, "public", "static", params)
    dref = [day.data]
    rmod = load_module(router_path, "part_a_router")
    om = load_module(oracle_path, "oracle_b")
    R = engine.Router(dref, rmod.solve, day.router_budget)
    ctx = engine.Context(day, R, random.Random(0), engine.Log(), dref)
    return om.oracle(ctx.day, ctx)


def grade_day(team_path, router_path, seed, size, mode, params, runs, ref, baseline_cache, quiet, show, tag, oracle=None):
    day = fleet.make_day(seed, size, mode, params)
    rows = []
    for k in range(runs):
        r = run_once(team_path, router_path, seed, size, mode, params, rng_seed=seed * 1000 + k, events=len(day.events))
        if r.get("status") == "ok":
            chk = validate_b.check(day, {int(a): b for a, b in r["logs"].items()})
            r["check_ok"], r["violations"], r["official_cost"] = chk["ok"], chk["violations"], chk["cost"]
        rows.append(r)
    row0 = rows[0]
    entry = {"seed": seed, "size": size, "mode": mode, "params": params or {}, "runs": []}
    for r in rows:
        e = {k: r.get(k) for k in ("status", "error", "official_cost", "check_ok", "violations", "schedule_secs",
                                   "schedule_error", "schedule_over", "late", "missed", "stranded", "queue_wait",
                                   "replans", "router", "router_failures", "what_ifs", "warnings")}
        e["valid"] = r.get("status") == "ok" and r.get("check_ok") and not r.get("schedule_over") and not r.get("schedule_error")
        entry["runs"].append(e)
    costs = [e["official_cost"] for e in entry["runs"] if e["valid"]]
    entry["cost"] = statistics.mean(costs) if costs else None
    if len(costs) > 1:
        entry["spread"] = {"min": min(costs), "max": max(costs), "stdev": round(statistics.stdev(costs), 1)}
    key = "%s:%s" % (size, seed)
    if not params:
        bkey = "%s:%s:%s" % (size, seed, mode)
        if bkey not in baseline_cache:
            b = run_once(os.path.join(HERE, "baseline_b.py"), router_path, seed, size, mode, None, rng_seed=0,
                         events=len(day.events))
            baseline_cache[bkey] = b.get("cost") if b.get("status") == "ok" else None
        entry["baseline"] = baseline_cache[bkey]
        if entry["cost"] is not None and entry["baseline"]:
            entry["vs_baseline"] = round(1 - entry["cost"] / entry["baseline"], 3)
    if mode == "static" and not params and key in ref:
        entry["best_known"] = ref[key]
        if entry["cost"] is not None and entry.get("baseline") is not None:
            room = entry["baseline"] - entry["best_known"]
            entry["improvement"] = round((entry["baseline"] - entry["cost"]) / room, 3) if room > 1e-9 else None
    if oracle:
        entry["oracle_cost"] = oracle_cost(oracle, router_path, seed, params)
    if not quiet:
        print_entry(entry, tag)
    if show and row0.get("status") == "ok":
        import replay
        name = "replay_%s_%s_%s_%s.html" % (tag, size, seed, mode if not params else "custom")
        replay.write(name, day, row0, title="%s - %s day %s (%s)" % (tag, size, seed, mode), entry=entry)
        entry["replay"] = name
        if not quiet:
            print("     replay written to %s" % name)
    return entry


def print_entry(e, tag):
    r0 = e["runs"][0]
    head = "=== %s day %s, %s%s" % (e["size"], e["seed"], e["mode"], (" " + json.dumps(e["params"])) if e["params"] else "")
    print("\n" + head)
    if r0["status"] != "ok":
        print("   FAILED:", r0.get("error")); return
    if r0.get("schedule_error"):
        print("   schedule() CRASHED:\n      " + r0["schedule_error"].replace("\n", "\n      "))
    if r0.get("schedule_over"):
        print("   schedule() took %.1f s - more than the limit (%d s): the day does not count" % (r0["schedule_secs"], SCHEDULE_LIMIT))
    if not r0.get("check_ok"):
        print("   RULE VIOLATIONS (checker):", r0["violations"][:3])
    late, missed = r0["late"], r0["missed"]
    print("   cost %-10s late orders %-3d missed %-3d stranded robots %d   charger queues %d s" %
          (r0["official_cost"], len(late), len(missed), len(r0["stranded"]), r0["queue_wait"]))
    rs = r0["router"]
    print("   schedule() %.1f s | router: %d requests, %d cache hits, %d solver runs, %d 'no route', %d ERRORS | what-if simulations %d"
          % (r0["schedule_secs"], rs["requests"], rs["cache_hits"], rs["solver_runs"], rs["no_route"], rs["errors"], r0["what_ifs"]))
    for f in (r0.get("router_failures") or [])[:2]:
        print("      router error: from %s to %s with battery %s: %s" % tuple(f))
    if r0["replans"]:
        bad = [x for x in r0["replans"] if x["error"] or x["over"]]
        print("   replan(): %d calls, max %.2f s%s" % (len(r0["replans"]), max(x["secs"] for x in r0["replans"]),
                                                 ", %d FAILED or over time (the old plan was kept)" % len(bad) if bad else ""))
        for x in bad[:2]:
            print("      t=%s %s: %s" % (x["time"], x["kind"], x["error"] or "over the %d s limit" % REPLAN_LIMIT))
    if r0["warnings"]:
        print("   warnings: %d, first: %s" % (len(r0["warnings"]), r0["warnings"][0]))
    if "spread" in e:
        s = e["spread"]
        print("   %d runs: mean %.0f, min %.0f, max %.0f, stdev %.0f" % (len(e["runs"]), e["cost"], s["min"], s["max"], s["stdev"]))
    if e.get("baseline"):
        vb = e.get("vs_baseline")
        line = "   baseline cost %s -> yours is %s" % (e["baseline"], "-" if vb is None else
                                                    ("%.0f%% lower" % (100 * vb) if vb >= 0 else "%.0f%% HIGHER" % (-100 * vb)))
        if "best_known" in e:
            imp = e.get("improvement")
            line += " | best known %s | you got %s of the way from the baseline to the best known" % (
                e["best_known"], "%.0f%%" % (100 * imp) if imp is not None else "-")
        print(line)
    if "oracle_cost" in e:
        oc = e["oracle_cost"]
        msg = "your oracle says the best cost is %s" % oc
        if oc is not None and e["cost"] is not None:
            if e["cost"] < oc - 1e-6:
                msg += "  -> your scheduler BEATS your oracle: a bug in the oracle, or it does not try something (explain!)"
            else:
                msg += "  -> your cost is x%.3f of it" % (e["cost"] / oc if oc else float("inf"))
        print("   " + msg)


def contract_report(entries, contract):
    stat = [e for e in entries if e.get("improvement") is not None and e["mode"] == "static"]
    if not stat:
        return None
    gain = sum(e["baseline"] - e["cost"] for e in stat)
    room = sum(e["baseline"] - e["best_known"] for e in stat)
    share = gain / room if room > 0 else 0
    promise = float((contract or {}).get("improve", 0))
    print("\n=== contract: you promise to get at least %.0f%% of the way from the baseline to the best known (static days)"
          % (100 * promise))
    print("    on %s you got %.0f%%  ->  %s" % ("this day" if len(stat) == 1 else "these %d days together" % len(stat),
                                                   100 * share, "MET" if share >= promise else "NOT MET"))
    return {"promise": promise, "share": round(share, 3), "met": share >= promise}


def prediction_report(entries, path):
    pred = json.load(open(path))
    print("\n=== predictions vs measurements (cost)")
    out = []
    for e in entries:
        k = "%s:%s" % (e["seed"], e["mode"])
        if k in pred and e["cost"] is not None:
            ratio = e["cost"] / float(pred[k]) if float(pred[k]) else float("inf")
            ok = 0.7 <= ratio <= 1.3
            print("  %s: predicted %s, measured %.0f  (measured/predicted = %.2f) %s" %
                  (k, pred[k], e["cost"], ratio, "within 30%" if ok else "OFF by more than 30% - explain in the report"))
            out.append({"key": k, "predicted": pred[k], "measured": e["cost"], "ratio": round(ratio, 3)})
    return out


def main():
    ap = argparse.ArgumentParser(description="Part B grader")
    ap.add_argument("team_file")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--size", choices=list(fleet.SIZES), default="public")
    ap.add_argument("--mode", choices=["static", "dynamic", "both"], default="both")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--router", default=None, help="part A file to drive the robots (instead of PART_A_FILE)")
    ap.add_argument("--predictions", default=None)
    ap.add_argument("--tiny", action="store_true", help="tiny days (2 robots, 5 orders) for testing")
    ap.add_argument("--oracle", default=None, help="your exact oracle for tiny days (see oracle_b_template.py)")
    ap.add_argument("--params", default=None, help='JSON day settings, e.g. "{\\"orders\\": 30}" (to reproduce break_it_b)')
    ap.add_argument("--show", action="store_true", help="write a visual replay of each day and open the first one")
    ap.add_argument("--no-open", action="store_true", help="with --show: do not open the browser")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.oracle and not a.tiny:
        raise SystemExit("--oracle works only with --tiny (an exact oracle is far too slow for real days)")
    team = os.path.abspath(a.team_file)
    rpath = router_path_of(team, a.router)
    tag = os.path.splitext(os.path.basename(team))[0]
    modes = ["static", "dynamic"] if a.mode == "both" else [a.mode]
    if a.tiny:
        modes = ["static"]
    ref = load_reference()
    print("team file %s, robots drive with %s" % (os.path.basename(team), os.path.basename(rpath)))
    entries, bcache = [], {}
    params = dict(TINY) if a.tiny else None
    if a.params:
        params = dict(params or {}); params.update(json.loads(a.params))
    for seed in a.seeds:
        try:
            fleet.make_day(seed, a.size, modes[0], params)
        except fleet.DayError as ex:
            print("\n=== %s day %s: %s" % (a.size, seed, ex))
            continue
        for mode in modes:
            entries.append(grade_day(team, rpath, seed, a.size, mode, params, a.runs, ref, bcache,
                                     False, a.show, tag, a.oracle))
    contract = None
    try:
        contract = load_module(team, "team_contract").CONTRACT
    except Exception:  # noqa
        pass
    report = {"team_file": os.path.basename(team), "router_file": os.path.basename(rpath), "size": a.size,
              "contract": contract, "days": entries}
    report["contract_check"] = contract_report(entries, contract)
    if a.predictions:
        report["predictions"] = prediction_report(entries, a.predictions)
    out = a.out or "results_%s.json" % tag
    json.dump(report, open(out, "w"), indent=1, default=str)
    print("\nresults written to", out)
    if a.show and not a.no_open:
        first = next((e["replay"] for e in entries if e.get("replay")), None)
        if first:
            import webbrowser
            webbrowser.open("file://" + os.path.abspath(first))


if __name__ == "__main__":
    main()
