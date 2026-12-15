"""Per-order breakdown of dynamic days: ours (team09_b.py) vs lecturer (baseline_b.py)."""
import sys, os, json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, "..", "..", "teachers_stage2")); O = os.path.abspath(os.path.join(T, "..", "our_stage2"))
sys.path.insert(0, T); os.chdir(T)
import grader_b, fleet
SOL = {"ours": os.path.join(O, "team09_b.py"), "lect": os.path.join(T, "baseline_b.py")}
def run(a):
    seed, sol = a
    d = fleet.make_day(seed, "public", "dynamic")
    r = grader_b.run_once(SOL[sol], os.path.join(O, "team09.py"), seed, "public", "dynamic", None, seed * 1000, len(d.events))
    kinds = Counter(); secs = defaultdict(float)
    for rid, lg in r["logs"].items():
        for e in lg:
            kinds[e[0]] += 1; secs[e[0]] += e[2] - e[1]
    orders = []
    for o in d.orders:
        t = r["delivered"].get(o.id)
        orders.append({"id": o.id, "w": o.weight, "known": o.known_at, "rel": o.release, "dl": o.deadline, "del": t,
                       "late": o.weight * max(0, t - o.deadline) if t is not None else None})
    downs = [e for e in d.events if e["kind"] == "robot_down"]
    return {"sol": sol, "seed": seed, "cost": r["cost"], "orders": orders, "secs": dict(secs), "downs": downs,
            "end": r["end_time"], "queue": r["queue_wait"]}
seeds = [int(x) for x in sys.argv[1:]]
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(run, [(s, m) for s in seeds for m in ("ours", "lect")]))
with open(os.path.join(HERE, "diag.jsonl"), "a") as f:
    for x in res: f.write(json.dumps(x) + "\n")
print("done", len(res))
