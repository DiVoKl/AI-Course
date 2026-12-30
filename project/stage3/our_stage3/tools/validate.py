"""validate.py - our own checks on the history: unseen-day probabilities and what a threshold gives on them."""
import csv, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import team09_c as team

DATA = os.path.join(HERE, "..", "..", "..", "..", "teachers", "stage3")


def history(campus=1009):
    with open(os.path.join(DATA, "history", "history_%d.csv" % campus), newline="") as f:
        return [{k: float(v) if "." in v else int(v) for k, v in r.items()} for r in csv.DictReader(f)]


def shuffled_days(rows, seed):
    """The same rows with the days renamed at random: split_by_day then makes other folds."""
    days = sorted({r["day"] for r in rows})
    new = days[:]
    random.Random(seed).shuffle(new)
    name = dict(zip(days, new))
    return [dict(r, day=name[r["day"]]) for r in rows]


def unseen_probs(rows, folds, train=None, predict=None):
    """For every row the probability from a model that did not see its fold."""
    train, predict = train or team.train, predict or team.predict_proba
    probs = [0.0] * len(rows)
    for fold in folds:
        hidden = set(fold)
        model = train([r for i, r in enumerate(rows) if i not in hidden])
        for i in fold:
            probs[i] = predict(model, {k: rows[i][k] for k in team_features()})
    return probs


def team_features():
    import features_c
    return features_c.FEATURES


def measure(probs, labels, threshold):
    """(recall, cost per order, saving against flagging every order, share flagged)"""
    fn = sum(1 for p, y in zip(probs, labels) if y and p < threshold)
    fp = sum(1 for p, y in zip(probs, labels) if not y and p >= threshold)
    late, n = sum(labels), len(labels)
    cost = (5 * fn + fp) / n
    return 1 - fn / max(1, late), cost, 1 - cost / (1 - late / n), (late - fn + fp) / n
