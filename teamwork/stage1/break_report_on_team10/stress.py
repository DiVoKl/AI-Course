"""Deeper stress test for a team solution (beyond break_it.py).

For each campus:
  * exact cost-to-goal for EVERY state (building, battery) via a backward Dijkstra
    over the state graph (independent of the oracle and of the team code);
  * heuristic check on ALL states (not 60 samples);
  * solve() on many random queries (any distance, battery 0..cap) compared with my_oracle,
    with plan validation, call count vs budget, and wall time.
Usage: python3 stress.py team10.py --campuses 200 --start-seed 20000 [--extreme]
"""
import argparse, heapq, json, math, random, sys, time
import campus, grader
from my_oracle import oracle


def all_true_costs(d, goal):
    """Backward Dijkstra from every (goal, b). Returns dict (u, b) -> min remaining time."""
    INF = float("inf")
    dist = {}
    pq = []
    for b in range(d.cap + 1):
        dist[(goal, b)] = 0
        pq.append((0, goal, b))
    heapq.heapify(pq)
    while pq:
        t, v, b2 = heapq.heappop(pq)
        if t > dist.get((v, b2), INF):
            continue
        # predecessors via a move u -> v with energy e: (u, b2 + e)
        for u, e in d.inn[v]:
            b1 = b2 + e.energy
            if b1 <= d.cap:
                nt = t + e.time
                if nt < dist.get((u, b1), INF):
                    dist[(u, b1)] = nt
                    heapq.heappush(pq, (nt, u, b1))
        # predecessor via charge at v: (v, b2 - 1)
        if v in d.chargers and b2 >= 1:
            nt = t + d.tc
            if nt < dist.get((v, b2 - 1), INF):
                dist[(v, b2 - 1)] = nt
                heapq.heappush(pq, (nt, v, b2 - 1))
    return dist


def random_params(rng, extreme):
    p = {"n": rng.choice([40, 60, 80, 110, 140]), "cap": rng.choice([30, 40, 50, 60, 80]),
         "charger_frac": rng.choice([0.05, 0.08, 0.12, 0.2]), "one_way_frac": rng.choice([0.0, 0.15, 0.3]),
         "wait_frac": rng.choice([0.0, 0.15, 0.4])}
    if extreme:
        p.update({"n": rng.choice([20, 40, 140, 200]),
                  "cap": rng.choice([6, 8, 12, 20, 150, 300]),
                  "charger_frac": rng.choice([0.0, 0.03, 0.5, 1.0]),
                  "one_way_frac": rng.choice([0.0, 0.3, 0.6]),
                  "wait_frac": rng.choice([0.0, 0.4, 1.0]),
                  "speed": rng.choice([0.5, 1.0, 2.0, 3.0, 7.5]),
                  "charge_time": rng.choice([0, 1, 2, 6, 30, 200])})
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("team_file")
    ap.add_argument("--campuses", type=int, default=100)
    ap.add_argument("--start-seed", type=int, default=20000)
    ap.add_argument("--queries", type=int, default=15)
    ap.add_argument("--extreme", action="store_true")
    a = ap.parse_args()
    mod = grader.load_module(a.team_file)
    rng = random.Random(a.start_seed)
    problems = []
    worst_secs = 0.0
    max_calls_ratio = 0.0
    n_states = n_queries = 0
    for k in range(a.campuses):
        seed = a.start_seed + k
        params = random_params(rng, a.extreme)
        try:
            d, _ = grader.build(seed, "hidden", None, params)
        except Exception as ex:  # generator may reject odd params
            print("seed %d params %s: generator error %s" % (seed, params, ex))
            continue
        budget = int(grader.SIZES["hidden"]["budget"] * params["n"] / 110)
        qrng = random.Random(seed * 31 + 7)
        goal = qrng.randrange(d.n)
        true = all_true_costs(d, goal)
        # 1) heuristic on every state
        hw = campus.make_world(d, 10 ** 9)
        for u in range(d.n):
            for b in range(d.cap + 1):
                tv = true.get((u, b), float("inf"))
                h = mod.heuristic(hw, u, b, goal)
                n_states += 1
                if h > tv + 1e-9:
                    problems.append({"seed": seed, "params": params, "kind": "heuristic",
                                     "node": u, "battery": b, "goal": goal, "h": h, "true": tv})
        # 2) solve on random queries (any distance, battery 0..cap)
        for _ in range(a.queries):
            s, g = qrng.sample(range(d.n), 2)
            b0 = qrng.randint(0, d.cap)
            ow = campus.make_world(d, 10 ** 9)
            opt = oracle(ow, s, g, b0)
            w = campus.make_world(d, budget)
            t0 = time.process_time()
            try:
                plan = mod.solve(w, s, g, b0)
                status = "returned"
            except campus.BudgetExceeded:
                status, plan = "over_budget", None
            except Exception as ex:  # noqa
                status, plan = "%s: %s" % (type(ex).__name__, ex), None
            secs = time.process_time() - t0
            worst_secs = max(worst_secs, secs)
            n_queries += 1
            calls = w.calls_used()
            max_calls_ratio = max(max_calls_ratio, calls / budget)
            q = {"seed": seed, "params": params, "query": [s, g, b0], "optimal": opt, "calls": calls,
                 "budget": budget, "secs": round(secs, 3)}
            if opt is None:
                if status == "returned":
                    problems.append(dict(q, kind="returned plan for unsolvable query", plan_len=len(plan)))
                continue
            if status != "returned":
                problems.append(dict(q, kind=status))
                continue
            ok, cost, msg = campus.validate_plan(d, s, g, b0, [tuple(x) for x in plan])
            if not ok:
                problems.append(dict(q, kind="invalid plan: " + msg))
            elif cost > opt + 1e-9:
                problems.append(dict(q, kind="suboptimal", cost=cost))
            if secs > 20:
                problems.append(dict(q, kind="too slow"))
        print("campus %3d seed %d %s -> %s" % (k, seed, params, "problems so far: %d" % len(problems)))
        sys.stdout.flush()
    print("\nSUMMARY: %d campuses, %d heuristic states checked, %d solve queries, "
          "worst solve time %.2fs, max calls/budget %.3f, problems %d"
          % (a.campuses, n_states, n_queries, worst_secs, max_calls_ratio, len(problems)))
    for p in problems[:20]:
        print("  ", p)
    json.dump(problems, open("stress_%s_%d%s.json" % (a.team_file.replace(".py", ""), a.start_seed,
                                                     "_extreme" if a.extreme else ""), "w"), indent=1)


if __name__ == "__main__":
    main()
