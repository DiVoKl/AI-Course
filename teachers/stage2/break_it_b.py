#!/usr/bin/env python3
"""
break_it_b.py - try to BREAK another team's part B scheduler (peer-breaking exercise).

It generates many different days (different seeds and settings: more orders, tighter deadlines, fewer
chargers, smaller batteries, more break-downs ...) and looks for one where the scheduler:
  crashes, takes too long (schedule() or replan()), breaks a rule, gets a robot stranded,
  makes the router fail with an error, or leaves orders undelivered.

  py break_it_b.py other_team_b.py --tries 30
  py break_it_b.py other_team_b.py --params "{\"orders\": 30, \"tightness\": 0.5}" --tries 10   # your own idea
The other team's PART_A_FILE must be next to their file (or use --router).
A break COUNTS only if the day is solvable: show that your own scheduler (or another one) does better on
the same day - e.g. delivers the orders the other team missed. A day that nobody can serve is not a break.
Prints the first day that breaks it; reproduce it with:
  py grader_b.py other_team_b.py --seeds <seed> --mode dynamic --params "<the params>" --show
"""
import argparse, json, random
import grader_b, fleet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("team_file")
    ap.add_argument("--tries", type=int, default=30)
    ap.add_argument("--start-seed", type=int, default=7000)
    ap.add_argument("--router", default=None)
    ap.add_argument("--params", default=None, help="JSON with fixed settings to try (your own attack idea)")
    a = ap.parse_args()
    rpath = grader_b.router_path_of(a.team_file, a.router)
    rng = random.Random(a.start_seed)
    fixed = json.loads(a.params) if a.params else {}
    for t in range(a.tries):
        seed = a.start_seed + t
        params = {"robots": rng.choice([2, 3, 4, 6]), "orders": rng.choice([10, 18, 25, 35]),
                  "tightness": rng.choice([0.4, 0.7, 1.0, 1.5]), "downs": rng.choice([0, 1, 2, 3]),
                  "campus": {"cap": rng.choice([40, 50, 60, 80]), "charger_frac": rng.choice([0.05, 0.08, 0.12, 0.2]),
                             "one_way_frac": rng.choice([0.0, 0.15, 0.3])}}
        params.update(fixed)
        try:
            fleet.make_day(seed, "public", "dynamic", params)
        except fleet.DayError as ex:
            print("try %2d seed %d %s -> skipped: %s" % (t, seed, json.dumps(params), ex))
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
                problems.append("replan() failed %d times (%s)" % (len(bad), bad[0]["error"] and "crash" or "too slow"))
            if r["stranded"]:
                problems.append("robots stranded: %s" % r["stranded"])
            if r["router"] and r["router"]["errors"]:
                problems.append("router errors: %d" % r["router"]["errors"])
            if r["missed"]:
                problems.append("orders never delivered: %s" % r["missed"])
        print("try %2d seed %d %s -> %s" % (t, seed, json.dumps(params), "BROKEN" if problems else "ok"))
        if problems:
            for p in problems:
                print("      ", p)
            json.dump({"seed": seed, "params": params, "problems": problems}, open("break_report_b.json", "w"), indent=1)
            print("\nRemember: it counts only if the day is solvable - run YOUR scheduler on the same day and compare.")
            print("Saved break_report_b.json. Reproduce:\n  py grader_b.py %s --seeds %d --mode dynamic --params \"%s\" --show"
                  % (a.team_file, seed, json.dumps(params).replace('"', '\\"')))
            return
    print("\nNo failure in %d tries. Think about what the other team's design ignores, and try --params." % a.tries)


if __name__ == "__main__":
    main()
