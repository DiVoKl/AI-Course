"""repro_parallel_team09.py - self-contained reproduction of the parallel-road failure (mutual break, team 08 -> team 09).

Usage (from the folder that contains campus.py):
    py repro_parallel_team09.py team09.py

Imports only the standard library, campus.py and the solver file given on the command line.

What it does, for two tiny hand-made worlds A and B that contain PARALLEL roads (two roads u -> v):
  1. runs solver.solve(world, start, goal, battery) on a world object with the public World API;
  2. checks the returned plan with campus.validate_plan (the lecturer's simulator). It executes ("move", v)
     along the FIRST road u -> v in the road list;
  3. computes the true optimum by BRUTE FORCE: it lists every action sequence up to a proven maximum length
     and lets campus.validate_plan judge each one; the optimum is the cheapest legal plan. No other solver is used.

Why the length bound is exact: neither world has a charger, so the battery never goes up and every move
uses at least the smallest road energy. A legal plan therefore has at most battery // min_energy actions.

campus.generate_data never creates parallel roads (it adds one road per direction for each building pair),
so these worlds are built by hand: random campuses from break_it.py cannot trigger this failure.
"""
import importlib.util
import itertools
import os
import sys
import types

import campus

Edge = campus.Edge


class HandWorld:
    """A small world with the same public API as campus.make_world (no call budget in practice)."""

    def __init__(self, positions, capacity, chargers=(), speed_max=2.0, charge_time=6, min_energy_per_meter=1 / 25):
        self.nodes = tuple(range(len(positions)))
        self.pos = {i: p for i, p in enumerate(positions)}
        self.chargers = frozenset(chargers)
        self.capacity = capacity
        self.speed_max = speed_max
        self.charge_time = charge_time
        self.min_energy_per_meter = min_energy_per_meter
        self.budget = 10 ** 9
        self._out = {u: [] for u in self.nodes}
        self._used = 0

    def road(self, u, v, length, time, energy):
        """Add ONE directed road u -> v. Order matters: the grader uses the first road u -> v."""
        self._out[u].append(Edge(v, length, time, energy))
        return self

    def edges_from(self, u):
        self._used += 1
        return tuple(self._out[u])

    def edges_to(self, v):
        self._used += 1
        return tuple(Edge(u, e.length, e.time, e.energy) for u in self.nodes for e in self._out[u] if e.to == v)

    def calls_used(self):
        return self._used

    def simulator_data(self):
        """The fields campus.validate_plan reads."""
        return types.SimpleNamespace(out=self._out, chargers=self.chargers, cap=self.capacity, tc=self.charge_time)


# Road values follow the campus guarantees: length >= straight line, time >= length / speed_max,
# energy >= length * min_energy_per_meter.
def world_a():
    # 0 (0,0) -- 1 (100,0) -- 2 (200,0), plus a direct road 0 <-> 2.
    # Two roads 0 -> 1: the FIRST is slow (time 300), the SECOND is fast (time 50).
    w = HandWorld([(0, 0), (100, 0), (200, 0)], capacity=20)
    w.road(0, 1, 100, 300, 4)      # first road 0 -> 1 (the one the grader executes)
    w.road(0, 1, 100, 50, 4)       # parallel road 0 -> 1, never used by the grader
    w.road(1, 2, 100, 50, 4).road(2, 1, 100, 50, 4)
    w.road(0, 2, 200, 150, 8).road(2, 0, 200, 150, 8)
    return w


def world_b():
    # 0 (0,0) -> 1 (100,0), no chargers. Two roads 0 -> 1: the FIRST needs 10 energy, the SECOND only 4.
    w = HandWorld([(0, 0), (100, 0)], capacity=20)
    w.road(0, 1, 100, 50, 10)      # first road 0 -> 1 (the one the grader executes)
    w.road(0, 1, 100, 50, 4)       # parallel road 0 -> 1, never used by the grader
    return w


CASES = [
    ("A", world_a, (0, 2, 20),
     "by hand: [move 2] = 150; [move 1, move 2] = 300 (first road 0->1) + 50 = 350. Optimum 150."),
    ("B", world_b, (0, 1, 5),
     "by hand: the only executable road 0->1 is the first one, energy 10 > battery 5, no charger. No legal plan."),
]


def brute_force_optimum(make_world, start, goal, battery):
    """Cheapest plan accepted by campus.validate_plan, over ALL action sequences up to the exact length bound."""
    w = make_world()
    assert not w.chargers, "the length bound below needs a world without chargers"
    min_energy = min(e.energy for u in w.nodes for e in w._out[u])
    max_len = battery // min_energy
    actions = [("move", v) for v in w.nodes] + [("charge",)]
    d = w.simulator_data()
    best, best_plan, tried = None, None, 0
    for k in range(0, max_len + 1):
        for plan in itertools.product(actions, repeat=k):
            tried += 1
            ok, cost, _ = campus.validate_plan(d, start, goal, battery, list(plan))
            if ok and (best is None or cost < best):
                best, best_plan = cost, list(plan)
    return best, best_plan, tried, max_len


def load_solver(path):
    spec = importlib.util.spec_from_file_location("solver_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    if len(sys.argv) != 2:
        print("usage: py repro_parallel_team09.py <solver.py>")
        return 2
    path = os.path.abspath(sys.argv[1])
    name = os.path.basename(path)
    solver = load_solver(path)
    print("solver:", name, " CONTRACT:", getattr(solver, "CONTRACT", None))
    failures = 0
    for label, make_world, q, hand in CASES:
        start, goal, battery = q
        w = make_world()
        print("\n== world %s  query (start=%s, goal=%s, battery=%s)" % (label, start, goal, battery))
        for u in w.nodes:
            print("   roads from %s (in order): %s" % (u, [tuple(e) for e in w._out[u]]))
        opt, opt_plan, tried, max_len = brute_force_optimum(make_world, *q)
        print("   brute-force optimum (all %d plans of length <= %d, judged by campus.validate_plan): %s %s"
              % (tried, max_len, opt if opt is not None else "none - no legal plan exists",
                 opt_plan if opt is not None else ""))
        print("   " + hand)
        plan = solver.solve(make_world(), start, goal, battery)
        print("   %s plan: %s" % (name, plan))
        if not plan:                                   # None or []: the solver says "unreachable"
            verdict = "OK (solver and brute force agree: unreachable)" if opt is None else \
                      "FAIL - solver says unreachable, but optimum is %s" % opt
        else:
            ok, cost, msg = campus.validate_plan(w.simulator_data(), start, goal, battery, [tuple(a) for a in plan])
            print("   campus.validate_plan: (%s, %s, %r)" % (ok, cost, msg))
            if not ok:
                verdict = "FAIL - ILLEGAL PLAN (%s)" % msg
            elif opt is not None and cost > opt:
                verdict = "FAIL - CONTRACT MISSED: cost %s vs optimum %s (x%.3f)" % (cost, opt, cost / opt)
            else:
                verdict = "OK (cost %s = optimum)" % cost
        failures += verdict.startswith("FAIL")
        print("   VERDICT:", verdict)
    print("\n%d of %d worlds failed." % (failures, len(CASES)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
