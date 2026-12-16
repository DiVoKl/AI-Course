"""probe_team10_changes.py - "live change" probe: change world properties after generation and re-check team10.

For hidden-size campuses (n=110, cap=50, budget 1200) we apply one change at a time:
  charge_time=2.5 (not an integer), charge_time=20, 6 random other chargers, capacity=20.
For each change: 3 far-apart solvable queries (like grader.gen_queries) -> plan validated by campus.validate_plan,
cost compared with my_oracle, calls compared with the budget; plus the grader-style heuristic check on 60 states.
  python3 probe_team10_changes.py team10.py
"""
import copy, math, random, sys, time
import campus, grader
from my_oracle import oracle

CHANGES = ["charge_time=2.5", "charge_time=20", "6 random other chargers", "capacity=20"]


def apply(d, change, rng):
    d = copy.copy(d)
    if change == "charge_time=2.5":
        d.tc = 2.5
    elif change == "charge_time=20":
        d.tc = 20
    elif change == "6 random other chargers":
        d.chargers = frozenset(rng.sample([u for u in range(d.n) if u not in d.chargers], 6))
    elif change == "capacity=20":
        d.cap = 20
    return d


def main():
    mod = grader.load_module(sys.argv[1])
    budget = grader.SIZES["hidden"]["budget"]
    n_q = n_ok = n_states = 0
    max_calls, worst = 0, 0.0
    bad = []
    for seed in range(7000, 7012):
        base, _ = grader.build(seed, "hidden")
        for change in CHANGES:
            rng = random.Random(seed * 101 + CHANGES.index(change))
            d = apply(base, change, rng)
            ow = campus.make_world(d, 10 ** 9)
            qs, tries = [], 0
            while len(qs) < 3 and tries < 5000:
                tries += 1
                s, g = rng.sample(range(d.n), 2)
                if math.dist(d.pos[s], d.pos[g]) < 400:
                    continue
                q = (s, g, rng.randint(max(4, d.cap // 8), d.cap // 2))
                if oracle(ow, *q) is not None:
                    qs.append(q)
            for q in qs:
                opt = oracle(ow, *q)
                w = campus.make_world(d, budget)
                t0 = time.process_time()
                try:
                    plan = mod.solve(w, *q); err = None
                except Exception as ex:  # noqa
                    plan, err = None, "%s: %s" % (type(ex).__name__, ex)
                secs = time.process_time() - t0
                worst = max(worst, secs); max_calls = max(max_calls, w.calls_used()); n_q += 1
                if err:
                    bad.append((seed, change, q, err)); continue
                ok, cost, msg = campus.validate_plan(d, q[0], q[1], q[2], [tuple(a) for a in plan])
                if ok and cost <= opt + 1e-9:
                    n_ok += 1
                else:
                    bad.append((seed, change, q, "valid=%s cost=%s opt=%s %s" % (ok, cost, opt, msg)))
            # grader-style heuristic check: 60 random states towards the first query's goal
            if qs:
                goal = qs[0][1]
                for _ in range(60):
                    u, b = rng.randrange(d.n), rng.randint(0, d.cap)
                    true = 0 if u == goal else oracle(ow, u, goal, b)
                    true = float("inf") if true is None else true
                    h = mod.heuristic(campus.make_world(d, 10 ** 9), u, b, goal)
                    n_states += 1
                    if h > true + 1e-9:
                        bad.append((seed, change, (u, b, goal), "heuristic %s > true %s" % (h, true)))
            print("seed %d  %-24s %d queries  problems so far %d" % (seed, change, len(qs), len(bad)))
    print("\nSUMMARY: %d queries, %d legal and optimal, %d heuristic states checked, max %d calls (budget %d), "
          "worst %.2fs, problems %d" % (n_q, n_ok, n_states, max_calls, budget, worst, len(bad)))
    for b in bad[:20]:
        print("  ", b)


if __name__ == "__main__":
    main()
