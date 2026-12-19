#!/usr/bin/env python3
"""break_safe.py - break_it_b.py with a guard against days the course generator cannot make (test code).

Same random settings and same checks as ../teachers_stage2/break_it_b.py (it calls grader_b.grade_day the same way),
but before each try it generates the day in a separate process with a time limit. Reason: fleet.make_day loops
forever when the campus has fewer than two "serviceable" buildings at least 200 m apart (found on break_it try 51,
seed 8051: battery 40, 5% chargers -> only 6 serviceable buildings, no pair >= 200 m apart), so break_it_b hangs.

  python tools/break_safe.py team09_scheduler.py --tries 60 --start-seed 8000 --from-try 51
  python tools/break_safe.py team09_scheduler.py --tries 10 --start-seed 9000 --params '{"campus": {"cap": 30}}'
"""
import argparse, json, multiprocessing as mp, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEACH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "teachers_stage2")
sys.path.insert(0, TEACH)
import grader_b, fleet  # noqa: E402


def _make(seed, params, conn):
    fleet.make_day(seed, "public", "dynamic", params)
    conn.send(True)


def generable(seed, params, limit=20):
    a, b = mp.Pipe(duplex=False)
    p = mp.Process(target=_make, args=(seed, params, b))
    p.start()
    ok = a.poll(limit)
    p.terminate(); p.join(1)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("team_file")
    ap.add_argument("--tries", type=int, default=30)
    ap.add_argument("--start-seed", type=int, default=7000)
    ap.add_argument("--from-try", type=int, default=0, help="skip the first tries (same random settings as break_it_b)")
    ap.add_argument("--params", default=None)
    a = ap.parse_args()
    rpath = grader_b.router_path_of(a.team_file, None)
    rng = random.Random(a.start_seed)
    fixed = json.loads(a.params) if a.params else {}
    broken = 0
    for t in range(a.tries):
        seed = a.start_seed + t
        params = {"robots": rng.choice([2, 3, 4, 6]), "orders": rng.choice([10, 18, 25, 35]),
                  "tightness": rng.choice([0.4, 0.7, 1.0, 1.5]), "downs": rng.choice([0, 1, 2, 3]),
                  "campus": {"cap": rng.choice([40, 50, 60, 80]), "charger_frac": rng.choice([0.05, 0.08, 0.12, 0.2]),
                             "one_way_frac": rng.choice([0.0, 0.15, 0.3])}}
        params.update(fixed)
        if t < a.from_try:
            continue
        if not generable(seed, params):
            print("try %2d seed %d %s -> NOT A VALID DAY (the course generator cannot make it)" % (t, seed, json.dumps(params)), flush=True)
            continue
        e = grader_b.grade_day(a.team_file, rpath, seed, "public", "dynamic", params, 1, {}, {}, True, False, "break")
        r = e["runs"][0]
        problems = []
        if r["status"] != "ok":
            problems.append(r["status"] + ": " + str(r.get("error")))
        else:
            if r.get("schedule_error"):
                problems.append("schedule() crashed")
            if r.get("schedule_over"):
                problems.append("schedule() too slow (%.1f s)" % r["schedule_secs"])
            if not r.get("check_ok"):
                problems.append("rule violation: %s" % r["violations"][:1])
            bad = [x for x in r["replans"] if x["error"] or x["over"]]
            if bad:
                problems.append("replan() failed %d times" % len(bad))
            if r["stranded"]:
                problems.append("robots stranded: %s" % r["stranded"])
            if r["router"] and r["router"]["errors"]:
                problems.append("router errors: %d" % r["router"]["errors"])
            if r["missed"]:
                problems.append("orders never delivered: %s" % r["missed"])
        print("try %2d seed %d %s -> %s%s" % (t, seed, json.dumps(params), "BROKEN" if problems else "ok",
                                             "" if problems else "  (cost %s, sched %.1fs, max replan %.2fs)" % (
                                                 r["official_cost"], r["schedule_secs"],
                                                 max([x["secs"] for x in r["replans"]] or [0]))), flush=True)
        for p in problems:
            print("      ", p)
        broken += bool(problems)
    print("\n%d broken" % broken)


if __name__ == "__main__":
    main()
