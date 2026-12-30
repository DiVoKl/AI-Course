"""choose_final.py - which recall should we ask for? Many times: hide 20 random days, choose the threshold on the other 30
with choose_threshold, and measure on the hidden 20. Scored with the course's points table."""
import random, statistics as st, sys
from multiprocessing import Pool
from validate import history, measure, shuffled_days, team, team_features, unseen_probs

TARGETS = [0.80, 0.84, 0.86, 0.88, 0.90, 0.92, 0.94]


def points(recall, saving):
    if recall >= 0.8:
        return 30 if saving >= .20 else 26 if saving >= .12 else 22 if saving >= .05 else 18 if saving >= 0 else 14
    return 14 if saving >= .12 else 10 if saving >= 0 else 6


def one(job):
    campus, seed = job
    rows = history(campus)
    days = list(range(1, 51)); random.Random(seed).shuffle(days)
    new = set(days[:20])
    past, future = [r for r in rows if r["day"] not in new], [r for r in rows if r["day"] in new]
    p = unseen_probs(past, team.split_by_day(past, 5))
    model = team.train(past)
    q = [team.predict_proba(model, {k: r[k] for k in team_features()}) for r in future]
    out = []
    for target in TARGETS:
        threshold = team.choose_threshold(p, [r["late"] for r in past], target)
        recall, cost, saving, _ = measure(q, [r["late"] for r in future], threshold)
        out.append((recall, cost, saving, points(recall, saving)))
    return out


if __name__ == "__main__":
    campuses = [1009] if sys.argv[1] == "own" else [1, 2, 3] + list(range(1001, 1036))
    jobs = [(c, s) for s in range(int(sys.argv[2])) for c in campuses]
    with Pool(2) as pool:
        runs = pool.map(one, jobs, chunksize=1)
    print("campus 1009" if len(campuses) == 1 else "all 38 campuses", "-", len(jobs), "random hidden sets of 20 days")
    print("target  points  recall>=80%  recall (sd)    cost (sd)      saving (sd)  saving>=20%")
    for i, t in enumerate(TARGETS):
        r, c, s, pt = zip(*[run[i] for run in runs])
        print("%.2f    %4.1f    %3.0f%%         %.3f (%.3f)  %.3f (%.3f)  %.3f (%.3f)  %3.0f%%" % (
            t, st.mean(pt), 100 * st.mean(x >= .8 for x in r), st.mean(r), st.pstdev(r), st.mean(c), st.pstdev(c),
            st.mean(s), st.pstdev(s), 100 * st.mean(x >= .2 for x in s)))
