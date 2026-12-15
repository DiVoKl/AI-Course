import sys, os, json
from concurrent.futures import ThreadPoolExecutor
B = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bench"))
sys.path.insert(0, B)
import bench
team = os.path.join(os.path.dirname(os.path.abspath(__file__)), "team09_b_f4.py")
rule, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
os.environ["F4_RULE"] = rule
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(lambda s: bench.one_day(team, s, "dynamic", 0), seeds))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules_%s.json" % (rule or "none"))
old = json.load(open(out)) if os.path.exists(out) else {}
old.update({str(x["seed"]): x.get("cost") for x in res}); json.dump(old, open(out, "w"))
print(rule or "none", {x["seed"]: round(x.get("cost") or -1) for x in res})
