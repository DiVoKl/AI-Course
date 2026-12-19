"""Router check: the old router (backups/base/team09.py) against ours (our_stage2/team09_router.py) on the same random requests.
Same times and same no-route answers expected. Test code.  py tools/router_check.py"""
import importlib.util, os, random, sys, time
S2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(S2, "teachers_stage2"))
import fleet, engine
def load(p, name):
    spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old = load(os.path.join(S2, "backups", "base", "team09_router.py"), "router_old")
new = load(os.path.join(S2, "our_stage2", "team09_router.py"), "router_b12")
tot = {"n": 0, "same_time": 0, "diff_time": 0, "both_none": 0, "none_mismatch": 0, "diff_energy": 0, "t_old": 0.0, "t_new": 0.0}
for size, seed in [("public", 1), ("public", 2), ("public", 3), ("hidden", 3), ("hidden", 78)]:
    day = fleet.make_day(seed, size, "static")
    dref = [day.data]
    Ro, Rn = engine.Router(dref, old.solve, day.router_budget), engine.Router(dref, new.solve, day.router_budget)
    rng = random.Random(seed)
    qs = [(rng.randrange(day.data.n), rng.randrange(day.data.n), rng.randint(0, day.data.cap)) for _ in range(500)]
    t0 = time.process_time(); lo = [Ro.route(*q) for q in qs]; t1 = time.process_time(); ln = [Rn.route(*q) for q in qs]; t2 = time.process_time()
    tot["t_old"] += t1 - t0; tot["t_new"] += t2 - t1
    bad = []
    for q, a, b in zip(qs, lo, ln):
        tot["n"] += 1
        if a is None and b is None: tot["both_none"] += 1
        elif (a is None) != (b is None): tot["none_mismatch"] += 1; bad.append((q, a and a.time, b and b.time))
        elif a.time == b.time:
            tot["same_time"] += 1
            if a.energy != b.energy: tot["diff_energy"] += 1
        else: tot["diff_time"] += 1; bad.append((q, a.time, b.time))
    print("%s %d: old %.2f s, B12 %.2f s (x%.1f faster) | router errors old %d / B12 %d | mismatches %s" % (
        size, seed, t1 - t0, t2 - t1, (t1 - t0) / max(1e-9, t2 - t1), Ro.stats["errors"], Rn.stats["errors"], bad[:3]))
print("TOTAL %d requests: same time %d, different time %d, both no-route %d, no-route mismatch %d; same time but other energy %d" % (
    tot["n"], tot["same_time"], tot["diff_time"], tot["both_none"], tot["none_mismatch"], tot["diff_energy"]))
print("CPU: old %.1f s, B12 %.1f s -> x%.1f faster" % (tot["t_old"], tot["t_new"], tot["t_old"] / max(1e-9, tot["t_new"])))
