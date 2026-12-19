#!/usr/bin/env python3
"""tune_dynamic.py - try values of a team09_scheduler constant on many dynamic days, in parallel (test code).

  python tools/tune_dynamic.py --name WAIT_PENALTY --values 0 0.05 0.1 0.2 0.5
Every run uses the grader's rng seed for run 0 (seed*1000), the 30 s / 5 s CPU limits, and the day's own events.
"""
import argparse, collections, json, multiprocessing as mp, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import event_test as T  # noqa: E402

DAYS = [("public", s) for s in (1, 2, 3, 4, 5, 1009)] + [("hidden", s) for s in (1, 2, 3, 4, 5, 77, 78)]
ROUTER = os.path.join(T.OURS, "team09_router.py")


def job(args):
    team, size, seed, overrides, off, mode = args
    path = os.path.join(T.TEACH, "baseline_b.py") if team == "baseline" else os.path.join(T.OURS, team)
    r = T.run_day(path, ROUTER, seed, size, mode, [], None, 0 if team == "baseline" else seed * 1000 + off, overrides)
    return {"team": team, "size": size, "seed": seed, "overrides": overrides, "cost": r["cost"], "late": r["late"],
            "stranded": r["stranded"], "missed": r["missed"], "warnings": r["n_warnings"], "ok": r["ok"],
            "sched": r["schedule_secs"], "replan_max": max([x["secs"] for x in r["replans"]] or [0]),
            "replan_crash": sum(1 for x in r["replans"] if x["error"]), "winners": r.get("winners", [])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", default="team09_scheduler.py")
    ap.add_argument("--name", default="WAIT_PENALTY")
    ap.add_argument("--values", type=float, nargs="+", default=[0.0])
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--out", default=None)
    ap.add_argument("--mode", default="dynamic")
    ap.add_argument("--fixed", nargs="*", default=[], help="NAME=VALUE constants set in every run (numbers or True/False)")
    ap.add_argument("--rng-offsets", type=int, nargs="+", default=[0], help="grader run k uses rng seed*1000+k")
    a = ap.parse_args()
    fixed = {k: eval(v) for k, v in (x.split("=", 1) for x in a.fixed)}
    days = DAYS
    jobs = [("baseline", sz, s, {}, 0, a.mode) for sz, s in days]
    jobs += [(a.team, sz, s, dict(fixed, **{a.name: v}), k, a.mode) for k in a.rng_offsets for v in a.values for sz, s in days]
    with mp.Pool(a.procs) as pool:
        res = pool.map(job, jobs)
    base = {(r["size"], r["seed"]): r["cost"] for r in res if r["team"] == "baseline"}
    print("%-12s" % "day" + "".join("%14s" % ("baseline",)) + "".join("%14s" % ("%s=%g" % (a.name, v)) for v in a.values))
    for sz, s in days:
        row = "%-12s%14.0f" % ("%s %s" % (sz, s), base[(sz, s)])
        for v in a.values:
            rr = [x for x in res if x["team"] != "baseline" and x["size"] == sz and x["seed"] == s and x["overrides"][a.name] == v]
            c = sum(x["cost"] for x in rr) / len(rr)
            flag = "" if all(not r["stranded"] and not r["missed"] and r["ok"] and not r["replan_crash"] for r in rr) else "!"
            row += "%13.0f%s" % (c, flag or ("*" if c > base[(sz, s)] else " "))
        print(row)
    print("(mean over rng offsets %s; * = worse than baseline, ! = stranded/missed/violation/crash)" % a.rng_offsets)
    for v in a.values:
        rs = [x for x in res if x["team"] != "baseline" and x["overrides"][a.name] == v]
        tot = sum(x["cost"] for x in rs) / len(a.rng_offsets); btot = sum(base.values())
        worse = sum(1 for x in rs if x["cost"] > base[(x["size"], x["seed"])])
        win = collections.Counter(w for x in rs for w in x["winners"])
        print("%s=%g: total %.0f (baseline %.0f, %.1f%% lower), worse than baseline on %d days, max sched %.1fs, "
              "max replan %.2fs, problems %d | winners %s" % (a.name, v, tot, btot, 100 * (1 - tot / btot), worse,
              max(x["sched"] for x in rs), max(x["replan_max"] for x in rs),
              sum(1 for x in rs if x["stranded"] or x["missed"] or not x["ok"] or x["replan_crash"]), dict(win)))
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
