"""system_test.py - ways to use the risk in the scheduler, on the practice days of several campuses (each with its own model).
Every way is compared with the same scheduler without the model, on the same real day. Our code runs in the grader's
separate process, as in the grading.   python tools/system_test.py <campus> ... """
import json, os, sys, tempfile
from multiprocessing import Process, Queue
HERE = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(HERE)
DATA = os.path.join(HERE, "..", "..", "..", "..", "teachers", "stage3")
sys.path[:0] = [DATA]
import runner_c, world_c
from validate import history

# ORDER_SHIFT, SCORE_SHIFT, risk: "model" = ours; "same" = every order gets the average late rate, so no knowledge of single orders
WAYS = [(1200, 0, "model"), (0, 1200, "model"), (0, 2000, "model"), (0, 3000, "model"), (0, 4500, "model"), (600, 3000, "model"),
        (1200, 1200, "model"), (0, 3000, "same")]
SAME = "\n_RATE = [0.0]\n_train = train\ndef train(rows):\n    _RATE[0] = sum(r['late'] for r in rows) / len(rows)\n    return _train(rows)\n" \
       "def predict_proba(model, row):\n    return _RATE[0]\n"


def run(campus, out):
    src = open(os.path.join(OURS, "team09_c.py"), encoding="utf-8").read()
    rows, base, res = history(campus), {}, {}
    for a, b, risk in WAYS:
        fd, path = tempfile.mkstemp(suffix=".py", prefix="way_", dir=TMP); os.close(fd)
        with open(path, "w", encoding="utf-8") as f:
            f.write(src + "\nORDER_SHIFT, SCORE_SHIFT = %d, %d\n" % (a, b) + (SAME if risk == "same" else ""))
        tp = runner_c.TeamProcess(path, os.path.join(TMP, "team09.py"))
        tp.call(200, "train", rows)
        for day in range(101, 107):
            real = world_c.load(os.path.join(DATA, "realdays", "%d_%d.json" % (campus, day)))
            if day not in base:
                x = runner_c.run_real_day(tp, campus, "public", day, real, False, rng_seed=day)
                base[day] = (x["cost"], len(x["late"]) + len(x["missed"]))
            x = runner_c.run_real_day(tp, campus, "public", day, real, True, rng_seed=day)
            assert x["check_ok"] and not x["schedule_error"], x
            res.setdefault("%d/%d/%s" % (a, b, risk), {})[day] = (x["cost"], len(x["late"]) + len(x["missed"]))
        tp.close()
    out.put((campus, base, res))


if __name__ == "__main__":
    import shutil
    TMP = tempfile.mkdtemp(prefix="ways_")
    for f in ("team09.py", "baseline_b.py", "features_c.py", "world_c.py"):
        shutil.copy(os.path.join(OURS, f), TMP)
    todo, q, results, live = [int(c) for c in sys.argv[2:]], Queue(), [], 0
    while todo or live:
        while todo and live < 2:
            Process(target=run, args=(todo.pop(0), q)).start(); live += 1
        results.append(q.get()); live -= 1
        print("done", results[-1][0], flush=True)
    shutil.rmtree(TMP)
    json.dump(results, open(sys.argv[1], "w"))
