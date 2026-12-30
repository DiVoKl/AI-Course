"""more_days.py - 48 extra days on campus 1009: new orders (day numbers we chose ourselves), with the delay tables of the 6
practice days; rain on 36% of them, as in the history. Only for measuring: nothing here is used by team09_c.py.
Weak point: only 6 different delay tables, so the days are less varied than real new days."""
import json, os, shutil, sys, tempfile
import system_test as t
from system_test import runner_c, world_c, history, DATA, OURS

CAMPUS = 1009
RAINY, DRY = (101, 103, 105, 106), (102, 104)
DAYS = [(5000 + i, RAINY[i % 4] if i % 25 < 9 else DRY[i % 2]) for i in range(48)]


def part(job):
    way, tmp = job
    a, b, risk = way
    src = open(os.path.join(OURS, "team09_c.py"), encoding="utf-8").read()
    path = os.path.join(tmp, "way_%d_%d_%s.py" % way)
    with open(path, "w", encoding="utf-8") as f:
        f.write(src + "\nORDER_SHIFT, SCORE_SHIFT = %d, %d\n" % (a, b) + (t.SAME if risk == "same" else ""))
    tp = runner_c.TeamProcess(path, os.path.join(tmp, "team09.py"))
    tp.call(200, "train", history(CAMPUS))
    base, res, orders = {}, {}, []
    for n, (day, table) in enumerate(DAYS):
        real = world_c.load(os.path.join(DATA, "realdays", "%d_%d.json" % (CAMPUS, table)))
        x = runner_c.run_real_day(tp, CAMPUS, "public", day, real, True, rng_seed=day)
        assert x["check_ok"] and not x["schedule_error"]
        res[day] = (x["cost"], len(x["late"]) + len(x["missed"]))
        if way == t.WAYS[0]:
            y = runner_c.run_real_day(tp, CAMPUS, "public", day, real, False, rng_seed=day)
            base[day] = (y["cost"], len(y["late"]) + len(y["missed"]))
            ids = sorted(y["features"]); late = set(y["late"]) | set(y["missed"])
            orders += [(day, p, int(i in late)) for i, p in zip(ids, tp.call(60, "predict", [y["features"][i] for i in ids]))]
        elif b == 3000 and a == 0 and risk == "model":
            orders += [(day, x["risk"][i], int(i in x["late"] or i in x["missed"])) for i in sorted(x["risk"])]
    tp.close()
    return "%d/%d/%s" % way, base, res, orders




if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    tmp = tempfile.mkdtemp(prefix="more_")
    for f in ("team09.py", "baseline_b.py", "features_c.py", "world_c.py"):
        shutil.copy(os.path.join(OURS, f), tmp)
    with ThreadPoolExecutor(2) as ex:
        parts = list(ex.map(part, [(w, tmp) for w in t.WAYS]))
    shutil.rmtree(tmp)
    base = parts[0][1]
    json.dump([[CAMPUS, base, {p[0]: p[2] for p in parts}]], open(sys.argv[1], "w"))
    json.dump({"baseline": parts[0][3], "with_model": next(p[3] for p in parts if p[0] == "0/3000/model")}, open(sys.argv[2], "w"))
