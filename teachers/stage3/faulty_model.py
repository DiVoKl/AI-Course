"""
faulty_model.py - a model that looks EXCELLENT in its own validation, and fails when it is used for real.
For the bug-hunt exercise of part C.

Run its own validation:     py faulty_model.py history/history_1007.csv
Run it like the grader:     py grader_c.py faulty_model.py --team 7 --part model

Your job: explain the difference between the two results. Find the exact cause in the code, explain why the
validation below did not catch it, fix it, and show the real quality after the fix.
(The scheduler and the monitor come from the template; only the model is interesting here.)
"""
import csv, math, random, sys
import team_c_template as tmpl

PART_A_FILE = "team00.py"            # change to your part A file to run it with the grader
THRESHOLD = 0.35
K = 15
USE = ["plan_slack_s", "est_slack_s", "rain", "n_pending", "pickup_delay_s"]

schedule, replan, monitor = tmpl.schedule, tmpl.replan, tmpl.monitor


def _vector(row):
    start = max(row["release_s"], row["known_s"])
    picked = row.get("picked_s", start)
    if picked is None or picked < 0:
        picked = start
    v = dict(row, pickup_delay_s=picked - start)
    return [float(v[c]) for c in USE]


def train(rows):
    X = [_vector(r) for r in rows]
    y = [int(r["late"]) for r in rows]
    mean = [sum(col) / len(col) for col in zip(*X)]
    std = [max(1e-9, math.sqrt(sum((x - m) ** 2 for x in col) / len(col))) for col, m in zip(zip(*X), mean)]
    Z = [[(x - m) / s for x, m, s in zip(v, mean, std)] for v in X]
    return {"Z": Z, "y": y, "mean": mean, "std": std}


def predict_proba(model, row):
    z = [(x - m) / s for x, m, s in zip(_vector(row), model["mean"], model["std"])]
    d = sorted((sum((a - b) ** 2 for a, b in zip(z, q)), lab) for q, lab in zip(model["Z"], model["y"]))
    return sum(lab for _, lab in d[:K]) / K


def _validate(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append({k: float(v) for k, v in r.items()})
    days = sorted({r["day"] for r in rows})
    random.Random(0).shuffle(days)
    test_days = set(days[: len(days) // 5])
    train_rows = [r for r in rows if r["day"] not in test_days]
    test_rows = [r for r in rows if r["day"] in test_days]
    m = train(train_rows)
    tp = fn = fp = 0
    for r in test_rows:
        flag = predict_proba(m, r) >= THRESHOLD
        late = r["late"] == 1
        tp += flag and late; fn += (not flag) and late; fp += flag and not late
    print("validation on %d held-out days (%d orders): recall %.1f%%  precision %.1f%%  cost/order %.3f"
          % (len(test_days), len(test_rows), 100 * tp / max(1, tp + fn), 100 * tp / max(1, tp + fp),
             (5 * fn + fp) / len(test_rows)))


if __name__ == "__main__":
    _validate(sys.argv[1] if len(sys.argv) > 1 else "history/history_1001.csv")
