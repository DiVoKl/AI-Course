#!/usr/bin/env python3
"""
show_route.py - SEE your part A router at work (works for part A and part B).

It runs your part A solve() on one query and writes an html replay: the robot driving, its battery,
the charging stops, and - press "Show search" - every building your search looked at, in the order it
looked (blue = early, red = late). Compare a blind search with your A*: the difference is visible.

  py show_route.py team07.py --seed 1007 --query 0          # query 0 of your personal campus (part A queries)
  py show_route.py team07.py --seed 1 --start 3 --goal 41 --battery 20
  py show_route.py team07.py --size hidden --seed 77 --query 2
"""
import argparse, json, os, time, types, webbrowser
import campus, fleet, engine, replay

HERE = os.path.dirname(os.path.abspath(__file__))


def load_module(path):
    import importlib.util, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec = importlib.util.spec_from_file_location("part_a", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part_a_file")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--size", choices=list(fleet.SIZES), default="public")
    ap.add_argument("--query", type=int, default=None, help="index of a part A test query (from part_a_reference.json)")
    ap.add_argument("--start", type=int); ap.add_argument("--goal", type=int); ap.add_argument("--battery", type=int)
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    p = fleet.SIZES[a.size]
    d = campus.generate_data(a.seed, **p["campus"])
    budget = p["router_budget"]
    opt = None
    if a.query is not None:
        ref = json.load(open(os.path.join(HERE, "part_a_reference.json")))
        e = ref["entries"].get("%s:%s" % (a.size, a.seed))
        if e is None:
            raise SystemExit("no part A queries for seed %s (available: %s). Use --start --goal --battery." % (a.seed, ref["seeds_text"]))
        s, g, b0 = e["queries"][a.query]; opt = e["opt"][a.query]
    else:
        if a.start is None or a.goal is None or a.battery is None:
            raise SystemExit("give --query K, or --start S --goal G --battery B")
        s, g, b0 = a.start, a.goal, a.battery
    mod = load_module(a.part_a_file)
    w = campus.make_world(d, budget)
    looked = []
    ef, et = w.edges_from, w.edges_to
    def edges_from(u):
        looked.append([u, 0]); return ef(u)
    def edges_to(v):
        looked.append([v, 1]); return et(v)
    w.edges_from, w.edges_to = edges_from, edges_to
    t0 = time.process_time()
    err = None
    try:
        plan = mod.solve(w, s, g, b0)
    except campus.BudgetExceeded:
        plan, err = None, "over the call budget (%d)" % budget
    except Exception as ex:  # noqa
        plan, err = None, "%s: %s" % (type(ex).__name__, ex)
    secs = time.process_time() - t0
    if plan is None:
        err = err or "solve() returned None"
        plan, cost = [], None
    else:
        ok, cost, en, endb, msg = engine.expand_plan(d, s, g, b0, plan)
        if not ok:
            err, plan, cost = "invalid plan: " + msg, [], None
    segs, logs, t, u, b, route = [], [], 0, s, b0, [s]
    charges = 0
    for act in plan:
        if act[0] == "move":
            e = engine.edge(d, u, act[1])
            segs.append([t, t + e.time, "drive", u, e.to, b, b - e.energy, -1]); t += e.time; b -= e.energy; u = e.to; route.append(u)
        else:
            if segs and segs[-1][2] == "charge":
                segs[-1][1] += d.tc; segs[-1][6] += 1
            else:
                segs.append([t, t + d.tc, "charge", u, u, b, b + 1, -1])
            t += d.tc; b += 1; charges += 1
    day = types.SimpleNamespace(data=d, robots=[fleet.Robot(id=0, start=s, battery=b0)], orders=[], events=[],
                                mode="part A", alpha=0, missed_penalty=0, day_len=t, router_budget=budget)
    run = {"segs": {0: segs}, "logs": {0: []}, "delivered": {}, "cost": cost, "router": None, "replans": [],
           "series": {}, "notes": ["query: from %s to %s with battery %s" % (s, g, b0)], "warnings": []}
    name = "route_%s_%s_%s_%s.html" % (os.path.splitext(os.path.basename(a.part_a_file))[0], a.size, a.seed,
                                       a.query if a.query is not None else "%s-%s-%s" % (s, g, b0))
    title = "part A route: %s -> %s, battery %s (seed %s)" % (s, g, b0, a.seed)
    if err:
        title += "  -  FAILED: " + err
    replay.write(name, day, run, title=title,
                 extra={"part_a": {"calls": len(looked), "budget": budget, "cost": cost, "opt": opt, "secs": secs,
                                   "charges": charges, "error": err, "start": s, "goal": g},
                        "search": looked, "route": route if not err else [], "official_cost": cost})
    if err:
        print("solve() FAILED: %s  (%d edge calls). The replay shows how far the search got." % (err, len(looked)))
    else:
        print("route time %s s%s, %d edge calls (budget %d), %d charging units, solve() %.2f s" %
              (cost, " (optimal %s)" % opt if opt is not None else "", len(looked), budget, charges, secs))
    print("replay written to", name)
    if not a.no_open:
        webbrowser.open("file://" + os.path.abspath(name))


if __name__ == "__main__":
    main()
