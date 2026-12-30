"""compare_models.py - all models on the same splits (split_by_day), each with the threshold choose_threshold picks for it
(recall >= TARGET_RECALL). Mean of 5 different splits. Also the experiment "random split against split by day"."""
import random, statistics as st
from multiprocessing import Pool
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import roc_auc_score
from validate import history, measure, shuffled_days, team, unseen_probs

MODELS = {
    "k-NN (k=25)": lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(25)),
    "decision tree (depth 4)": lambda: DecisionTreeClassifier(max_depth=4, min_samples_leaf=20, random_state=0),
    "logistic regression": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
    "random forest (150 trees)": lambda: RandomForestClassifier(150, min_samples_leaf=5, max_features=.3, random_state=0),
    "Naive Bayes": lambda: make_pipeline(StandardScaler(), GaussianNB()),
}


def probs(rows, folds, make):
    p = np.zeros(len(rows))
    for fold in folds:
        hidden = set(fold); seen = [r for i, r in enumerate(rows) if i not in hidden]
        learned = (team.learn_slowness(seen), team.learn_buildings(seen, "pickup_building"), team.learn_buildings(seen, "dropoff_building"))
        clf = make().fit([team.order_features(r, *learned) for r in seen], [r["late"] for r in seen])
        p[fold] = clf.predict_proba([team.order_features(rows[i], *learned) for i in fold])[:, 1]
    return [float(v) for v in p]


def random_split(rows, seed):
    idx = list(range(len(rows))); random.Random(seed).shuffle(idx)
    return [idx[f::5] for f in range(5)]


def one(job):
    name, seed, kind = job
    rows = shuffled_days(history(), seed); y = [r["late"] for r in rows]
    folds = team.split_by_day(rows, 5) if kind == "by day" else random_split(rows, seed)
    if name == "rule: plan_slack_s": p = [-float(r["plan_slack_s"]) for r in rows]
    elif name.startswith("OURS"): p = unseen_probs(rows, folds)
    else: p = probs(rows, folds, MODELS[name])
    return (roc_auc_score(y, p),) + measure(p, y, team.choose_threshold(p, y, team.TARGET_RECALL))


if __name__ == "__main__":
    names = ["rule: plan_slack_s"] + list(MODELS) + ["OURS: Naive Bayes, calibrated"]
    jobs = [(n, s, k) for k in ("by day", "random") for n in names for s in range(5)]
    with Pool(2) as pool: out = dict(zip(jobs, pool.map(one, jobs, chunksize=1)))
    late = st.mean(r["late"] for r in history())
    for kind in ("by day", "random"):
        print("\nsplit %s\n%-32s AUC    recall  cost   saving" % (kind, "model"))
        print("%-32s  -     1.000   %.3f  0.000" % ("flag every order", 1 - late))
        for n in names:
            print("%-32s %.3f  %.3f   %.3f  %.3f" % (n, *(st.mean(out[n, s, kind][j] for s in range(5)) for j in range(4))))
