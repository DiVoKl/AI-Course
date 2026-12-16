"""Plan B2/B6 potential: for every order that arrives during the day, was a robot idle at that moment? (measurement only)"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
S2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path[:0] = [os.path.join(S2, "teachers_stage2")]
os.chdir(os.path.join(S2, "teachers_stage2"))
import grader_b, fleet
team = os.path.join(S2, "our_stage2", "team09_b.py"); router = os.path.join(S2, "our_stage2", "team09.py")
def one(seed):
    day = fleet.make_day(seed, "public", "dynamic")
    r = grader_b.run_once(team, router, seed, "public", "dynamic", None, seed * 1000, len(day.events))
    segs = {int(k): sorted(v, key=lambda s: s[0]) for k, v in r["segs"].items()}
    pick = {}
    for rid, lg in r["logs"].items():
        for e in lg:
            if e[0] == "pickup":
                pick[e[4]] = (e[1], int(rid))
    rows = []
    for o in day.orders:
        if o.known_at <= 0 or o.id not in pick:
            continue
        t = o.known_at
        idle = []
        for rid, ss in segs.items():
            cur = [s for s in ss if s[0] <= t < s[1]]
            if not cur:
                idle.append(rid)
        t_pick, rid = pick[o.id]
        late = o.weight * max(0, r["delivered"][o.id] - o.deadline)
        rows.append((seed, len(idle), t_pick - t, late, rid in idle))
    return rows
seeds = [int(x) for x in sys.argv[1:]]
with ThreadPoolExecutor(4) as ex:
    rows = [x for rs in ex.map(one, seeds) for x in rs]
for name, sel in (("a robot was idle when the order arrived", [x for x in rows if x[1] > 0]),
                  ("NO robot was idle", [x for x in rows if x[1] == 0])):
    n = len(sel)
    if not n: continue
    print("%-42s %3d orders (%2.0f%%) | wait until pickup avg %5.0f s | late %2.0f%% | weighted lateness %7.0f (%2.0f%% of arrived-order lateness)" % (
        name, n, 100 * n / len(rows), sum(x[2] for x in sel) / n, 100 * sum(x[3] > 0 for x in sel) / n, sum(x[3] for x in sel),
        100 * sum(x[3] for x in sel) / max(1, sum(x[3] for x in rows))))
sel = [x for x in rows if x[1] > 0]
print("  of those with an idle robot: picked up by an idle robot %d, by a busy one %d" % (sum(x[4] for x in sel), sum(not x[4] for x in sel)))
