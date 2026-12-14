"""Runs a team file on (seed, mode) jobs, 4 at a time; compares with ../compare_8001_8100/results.jsonl."""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "compare_8001_8100"))
argv, sys.argv = sys.argv, sys.argv[:1]
import run_pair  # sets path/cwd to teachers_stage2
sys.argv = argv
team = os.path.join(HERE, sys.argv[1]); tag = sys.argv[2]
run_pair.SOL[tag] = team
jobs = [(int(a.split(":")[0]), a.split(":")[1]) for a in sys.argv[3:]]
old = {}
for l in open(os.path.join(HERE, "..", "compare_8001_8100", "results.jsonl")):
    x = json.loads(l); old[(x["sol"], x["seed"], x["mode"])] = x
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(lambda j: run_pair.job(tag, j[0], j[1]), jobs))
with open(os.path.join(HERE, "results_%s.jsonl" % tag), "a") as f:
    for x in res: f.write(json.dumps(x, default=str) + "\n")
for x in res:
    o, b = old[("ours", x["seed"], x["mode"])], old[("lecturer", x["seed"], x["mode"])]
    print("%d %-7s old %7.0f  %s %7.0f  lect %7.0f  new-vs-lect %+5.0f%%  ok=%s sched=%.1f maxrp=%.2f" % (x["seed"], x["mode"], o["cost"], tag,
          x.get("cost", -1), b["cost"], 100 * (x.get("cost", 0) - b["cost"]) / b["cost"], x.get("check_ok"), x.get("sched", -1), x.get("max_replan", -1)), flush=True)
