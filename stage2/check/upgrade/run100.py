"""v3b on seeds, static+dynamic, 4 at a time. Saves each job as it finishes to results_v3b_100.jsonl; skips done jobs."""
import sys, os, json
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "compare_8001_8100"))
argv, sys.argv = sys.argv, sys.argv[:1]
import run_pair
sys.argv = argv
run_pair.SOL["v3b"] = os.path.join(HERE, "team09_b_v3b.py")
OUT = os.path.join(HERE, "results_v3b_100.jsonl")
done = set()
if os.path.exists(OUT):
    for l in open(OUT):
        x = json.loads(l); done.add((x["seed"], x["mode"]))
jobs = [(s, m) for s in range(int(argv[1]), int(argv[2]) + 1) for m in ("static", "dynamic") if (s, m) not in done]
with ThreadPoolExecutor(4) as ex:
    futs = {ex.submit(run_pair.job, "v3b", s, m): (s, m) for s, m in jobs}
    for f in as_completed(futs):
        x = f.result()
        with open(OUT, "a") as fh: fh.write(json.dumps(x, default=str) + "\n")
        print(x["seed"], x["mode"], round(x.get("cost", -1)), x["status"], flush=True)
