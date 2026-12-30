"""set_threshold.py - the number for THRESHOLD: choose_threshold(target TARGET_RECALL) on unseen-day probabilities of all 50 days, for 12
different splits; the median is used. Then: what each threshold would give on 20-day periods drawn from these days."""
import random, statistics as st
from multiprocessing import Pool
from choose_final import points
from validate import history, measure, shuffled_days, team, unseen_probs


def split(seed):
    rows = history(); mixed = shuffled_days(rows, seed)
    return unseen_probs(mixed, team.split_by_day(mixed, 5))


if __name__ == "__main__":
    rows = history(); y = [r["late"] for r in rows]
    with Pool(2) as pool:
        P = pool.map(split, range(12))
    chosen = sorted(team.choose_threshold(p, y, team.TARGET_RECALL) for p in P)
    print("thresholds of the 12 splits:", [round(t, 3) for t in chosen], " median %.3f" % st.median(chosen))
    by_day = {}
    for i, r in enumerate(rows): by_day.setdefault(r["day"], []).append(i)
    rnd = random.Random(1)
    periods = [[i for d in rnd.choices(sorted(by_day), k=20) for i in by_day[d]] for _ in range(300)]
    print("threshold  recall  cost   saving | 20-day periods: recall>=80%  points  recall 10-90%  cost 10-90%")
    for t in (.055, .06, .065, .067, .068, .07, .075, .08, .09):
        whole = [measure(p, y, t) for p in P]
        m = [measure([P[k % 12][i] for i in idx], [y[i] for i in idx], t) for k, idx in enumerate(periods)]
        q = lambda j: "%.2f-%.2f" % (sorted(x[j] for x in m)[30], sorted(x[j] for x in m)[270])
        print("%.3f      %.3f   %.3f  %.3f  |               %3.0f%%         %.1f    %s      %s" % (
            t, *(st.mean(w[j] for w in whole) for j in range(3)), 100 * st.mean(x[0] >= .8 for x in m),
            st.mean(points(x[0], x[2]) for x in m), q(0), q(1)))
