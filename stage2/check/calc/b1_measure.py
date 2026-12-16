"""B1 estimate: how many router solves could be skipped by reusing the full-battery route (measurement only)."""
import os, random, sys, time
S2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path[:0] = [os.path.join(S2, "teachers_stage2"), os.path.join(S2, "our_stage2")]
import fleet, engine, team09, team09_b
size, seed = sys.argv[1], int(sys.argv[2])
day = fleet.make_day(seed, size, "static")
dref = [day.data]
R = engine.Router(dref, team09.solve, day.router_budget)
ctx = engine.Context(day, R, random.Random(seed * 1000), engine.Log(), dref)
keys = set(); orig = R.route
def route(a, b, battery):
    keys.add((a, b, int(battery))); return orig(a, b, battery)
R.route = route
ctx._deadline = time.process_time() + 30.0
t0 = time.process_time(); team09_b.schedule(ctx.day, ctx); secs = time.process_time() - t0
solves, solver_secs = R.stats["solver_runs"], R.stats["solver_secs"]
cap = day.data.cap
groups = {}
for a, b, bat in keys:
    groups.setdefault((a, b), []).append(bat)
need2 = 0
for (a, b), bats in groups.items():          # improved: reuse any route computed at a higher battery if it fits
    last = None
    for x in sorted(set(bats), reverse=True):
        if last is not None and last.energy <= x:
            continue
        need2 += 1
        last = orig(a, b, x)
        if last is None:
            break
print("improved reuse (any higher-battery route that fits): %d solves of %d -> %.0f%% fewer" % (need2, len(keys), 100 * (1 - need2 / len(keys))))
need = 0
for (a, b), bats in groups.items():
    full = orig(a, b, cap)                       # extra solves here are outside the measured schedule()
    need += 1
    if full is None:
        need += sum(1 for x in bats if x != cap)   # no full-battery route: every other battery still needs its own solve
        continue
    need += sum(1 for x in bats if x != cap and x < full.energy)
print("%s day %d: schedule() %.1f s CPU, router %.1f s in %d solves (%.0f%% of the time)" % (size, seed, secs, solver_secs, solves, 100 * solver_secs / secs))
print("distinct (from,to,battery) requests %d in %d (from,to) pairs -> with full-battery reuse %d solves: %.0f%% fewer"
      % (len(keys), len(groups), need, 100 * (1 - need / len(keys))))
print("router time that could be saved: about %.1f s of %.1f s" % (solver_secs * (1 - need / len(keys)), secs))
