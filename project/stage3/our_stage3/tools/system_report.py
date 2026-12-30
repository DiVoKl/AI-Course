"""system_report.py - reads the results of system_test.py and prints the change of the day's cost for every way."""
import json, statistics as st, sys
R = [r for f in sys.argv[1:] for r in json.load(open(f))]
print("%d campuses; change = mean over days of (with - without) / without, as in the grader" % len(R))
for way in R[0][2]:
    ch = [(res[way][d][0] - base[d][0]) / base[d][0] for _, base, res in R for d in base]
    late = sum(res[way][d][1] - base[d][1] for _, base, res in R for d in base)
    tot = sum(res[way][d][0] for _, base, res in R for d in base) / sum(base[d][0] for _, base, res in R for d in base) - 1
    per = [st.mean((res[way][d][0] - base[d][0]) / base[d][0] for d in base) for _, base, res in R]
    print("order/score shift %-17s change %+.3f (median day %+.3f, sd of days %.2f)  total cost %+.3f  late orders %+d  campuses better %d/%d"
          % (way, st.mean(ch), st.median(ch), st.pstdev(ch), tot, late, sum(p < 0 for p in per), len(per)))
