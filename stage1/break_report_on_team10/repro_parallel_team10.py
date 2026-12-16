"""repro_parallel_team10.py - self-contained reproduction of the parallel-road failure (mutual break, team 09 -> team 10).

Usage (from the folder that contains campus.py):
    py repro_parallel_team10.py team10.py

Imports only the standard library, campus.py and the solver file given on the command line.

What it does, for two tiny hand-made worlds A and B that contain PARALLEL roads (two roads u -> v):
  1. runs solver.solve(world, start, goal, battery) on a world object with the public World API;
  2. checks the returned plan with campus.validate_plan (the lecturer's simulator). It executes ("move", v)
     along the FIRST road u -> v in the road list;
  3. computes the true optimum by BRUTE FORCE: it tries every action sequence up to a proven maximum length
     and lets campus.validate_plan judge each one; the optimum is the cheapest legal plan. No other solver is used.
     A sequence whose prefix is already illegal is skipped: validate_plan rejects it at that same action
     whatever follows, so skipping it changes nothing;
  4. control: runs the solver again on the same world WITHOUT the second (parallel) road. There the solver
     must be right, which shows that the parallel road alone causes the failure.

campus.generate_data never creates parallel roads (it adds one road per direction for each building pair),
so these worlds are built by hand: random campuses from break_it.py cannot trigger this failure.
Every road still keeps the campus guarantees: length >= straight line, time >= length / speed_max,
energy >= length * min_energy_per_meter.
"""
import importlib.util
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


def world_a(parallel=True):
    # 0 (0,0) -- 1 (150,0) -- 2 (300,0), plus a direct road 0 -> 2. No chargers.
    # Two roads 0 -> 1: the FIRST is slow (time 400), the SECOND is fast (time 75).
    w = HandWorld([(0, 0), (150, 0), (300, 0)], capacity=30)
    w.road(0, 1, 150, 400, 6)          # first road 0 -> 1 (the one the grader executes)
    if parallel:
        w.road(0, 1, 150, 75, 6)       # parallel road 0 -> 1, never used by the grader
    w.road(1, 2, 150, 75, 6)
    w.road(0, 2, 300, 200, 12)
    return w


def world_b(parallel=True):
    # 0 (0,0) -> 1 (100,0). Building 0 HAS a charger. Two roads 0 -> 1:
    # the FIRST needs 9 energy, the SECOND only 4. Start with battery 4.
    w = HandWorld([(0, 0), (100, 0)], capacity=20, chargers=[0])
    w.road(0, 1, 100, 50, 9)           # first road 0 -> 1 (the one the grader executes)
    if parallel:
        w.road(0, 1, 100, 50, 4)       # parallel road 0 -> 1, never used by the grader
    return w


# (label, world builder, query, max plan length, why that length is enough, hand calculation)
CASES = [
    ("A", world_a, (0, 2, 30), 5,
     "no charger, so the battery never goes up and every move costs >= 6: at most 30 // 6 = 5 actions",
     "by hand: [move 2] = 200; [move 1, move 2] = 400 (first road 0->1) + 75 = 475. Optimum 200."),
    ("B", world_b, (0, 1, 4), 17,
     "building 1 has no roads out, so a plan has at most 1 move; before it the robot is at 0 and can charge "
     "at most capacity - battery = 16 times: at most 17 actions",
     "by hand: the grader drives the first road 0->1 (energy 9), so charge 5 units (5*6 = 30) and drive (50). "
     "Optimum 80. Driving at once with battery 4 is illegal."),
]


def _end(start, plan):
    u = start
    for a in plan:
        if a[0] == "move":
            u = a[1]
    return u


def brute_force_optimum(make_world, start, goal, battery, max_len):
    """Cheapest plan accepted by campus.validate_plan, over ALL action sequences up to max_len."""
    w = make_world()
    d = w.simulator_data()
    actions = [("move", v) for v in w.nodes] + [("charge",)]
    best, best_plan, judged = None, None, 0
    stack = [[]]
    while stack:
        plan = stack.pop()
        judged += 1
        ok, cost, _ = campus.validate_plan(d, start, _end(start, plan), battery, plan)
        if not ok:
            continue                       # illegal prefix: every extension fails at the same action
        if _end(start, plan) == goal and (best is None or cost < best):
            best, best_plan = cost, list(plan)
        if len(plan) < max_len:
            stack.extend(plan + [a] for a in actions)
    return best, best_plan, judged


def load_solver(path):
    spec = importlib.util.spec_from_file_location("solver_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_solver(solver, w, q):
    """(plan, None) or (None, 'ExceptionName: message'). An exception or an empty plan means 'unreachable'."""
    try:
        return solver.solve(w, *q), None
    except Exception as ex:  # noqa - e.g. a NoRouteError of the solver
        return None, "%s: %s" % (type(ex).__name__, ex)


def judge(w, q, plan, err, opt):
    start, goal, battery = q
    if not plan:                                       # None or [] or exception: the solver says "unreachable"
        said = "raised %s" % err if err else "returned %r" % (plan,)
        if opt is None:
            return "OK (solver %s; brute force agrees: unreachable)" % said, None
        return "FAIL - solver %s, but optimum is %s" % (said, opt), None
    sim = campus.validate_plan(w.simulator_data(), start, goal, battery, [tuple(a) for a in plan])
    ok, cost, msg = sim
    if not ok:
        return "FAIL - ILLEGAL PLAN (%s)" % msg, sim
    if opt is not None and cost > opt:
        return "FAIL - CONTRACT MISSED: cost %s vs optimum %s (x%.3f)" % (cost, opt, cost / opt), sim
    return "OK (cost %s = optimum)" % cost, sim


def main():
    if len(sys.argv) != 2:
        print("usage: py repro_parallel_team10.py <solver.py>")
        return 2
    path = os.path.abspath(sys.argv[1])
    name = os.path.basename(path)
    solver = load_solver(path)
    print("solver:", name, " CONTRACT:", getattr(solver, "CONTRACT", None))
    failures = 0
    for label, make_world, q, max_len, why, hand in CASES:
        start, goal, battery = q
        w = make_world()
        print("\n== world %s  query (start=%s, goal=%s, battery=%s)  capacity=%s chargers=%s"
              % (label, start, goal, battery, w.capacity, sorted(w.chargers)))
        for u in w.nodes:
            print("   roads from %s (in order): %s" % (u, [tuple(e) for e in w._out[u]]))
        opt, opt_plan, judged = brute_force_optimum(make_world, start, goal, battery, max_len)
        print("   brute-force optimum (every plan of length <= %d, %d judged by campus.validate_plan): %s %s"
              % (max_len, judged, opt if opt is not None else "none - no legal plan exists",
                 opt_plan if opt is not None else ""))
        print("   length bound: " + why)
        print("   " + hand)
        plan, err = run_solver(solver, w, q)
        print("   %s plan: %s" % (name, plan if err is None else "exception " + err))
        verdict, sim = judge(w, q, plan, err, opt)
        if sim is not None:
            print("   campus.validate_plan: %r" % (sim,))
        failures += verdict.startswith("FAIL")
        print("   VERDICT:", verdict)
        # control: the same world without the parallel road
        wc = make_world(parallel=False)
        copt, _, _ = brute_force_optimum(lambda: make_world(parallel=False), start, goal, battery, max_len)
        cplan, cerr = run_solver(solver, wc, q)
        cverdict, _ = judge(wc, q, cplan, cerr, copt)
        print("   control (same world WITHOUT the parallel road): plan %s -> %s"
              % (cplan if cerr is None else "exception " + cerr, cverdict))
    print("\n%d of %d worlds failed." % (failures, len(CASES)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
