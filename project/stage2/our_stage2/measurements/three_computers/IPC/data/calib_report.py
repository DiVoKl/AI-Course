import sqlite3, sys, statistics as st
con = sqlite3.connect("file:%s?mode=ro" % sys.argv[1], uri=True)
tags = sys.argv[2:]
R = {t: {r[0]: r[1:] for r in con.execute("SELECT seed,status,cost,sched,max_replan,wall,n_replans,sched_over,replan_failed,run_id FROM v_runs WHERE tag=?", (t,))} for t in tags}
rp = {t: {s: [x[0] for x in con.execute("SELECT secs FROM replans WHERE run_id=? ORDER BY rowid", (v[8],))] for s, v in R[t].items()} for t in tags}
base = tags[0]
print("seed  " + "".join("%22s" % t for t in tags) + "   (cost / schedule s / max replan s)")
for s in sorted(R[base]):
    print(s, "".join("%22s" % ("%.0f/%.1f/%.2f" % (R[t][s][1], R[t][s][2], R[t][s][3]) if s in R[t] and R[t][s][1] is not None else "-") for t in tags))
for t in tags:
    ss = [s for s in R[t] if s in R[base] and R[t][s][1] is not None and R[base][s][1] is not None]
    if not ss: continue
    same = sum(abs(R[t][s][1] - R[base][s][1]) < .01 for s in ss)
    infl = st.median(R[t][s][2] / R[base][s][2] for s in ss)
    allrp = [x for s in ss for x in rp[t][s]]
    print("%-12s n=%d ok=%d same_as_%s=%d mean=%.1f (base %.1f) sched_cpu_ratio=%.3f mean_replan=%.2f replans_at_clock(>=2.9s)=%d/%d over=%d replan_fail=%d sum_wall=%.0f wall_mean=%.1f" % (
        t, len(ss), sum(R[t][s][0] == "ok" for s in ss), base, same, st.mean(R[t][s][1] for s in ss), st.mean(R[base][s][1] for s in ss), infl,
        st.mean(allrp), sum(x >= 2.9 for x in allrp), len(allrp), sum(R[t][s][6] for s in ss), sum(R[t][s][7] != "[]" for s in ss), sum(R[t][s][4] for s in ss), st.mean(R[t][s][4] for s in ss)))
