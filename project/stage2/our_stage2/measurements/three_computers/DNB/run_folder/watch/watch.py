"""--go-on: do not stop at lost days, only save them in watch.db. Compares every finished run in DNBRES/results.db with the lecturer's baseline on the same day. Read-only on results.db.
Exits (= wakes Claude) on: a new lost day (dearer than the baseline, by any amount), an error / missed / stranded / invalid run, a stall, or the end.
  python watch/watch.py            watch      python watch/watch.py --once   only what is finished now, then a summary"""
import ctypes, json, os, sqlite3, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
TARGET, STALL = 3000, 1800
LIMIT = float(os.environ.get("LOST_LIMIT", "1.0"))      # only the test of this script changes it

def low_priority():                       # idle priority, efficiency cores 12-19 only; child processes inherit both
    k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p
    h = ctypes.c_void_p(k.GetCurrentProcess())
    a = k.SetPriorityClass(h, 0x40); b = k.SetProcessAffinityMask(h, ctypes.c_size_t(0xFF000))
    if not (a and b): print("WARNING: low priority / affinity not set", a, b)

def ro():
    return sqlite3.connect("file:%s?mode=ro" % os.path.join(ROOT, "DNBRES", "results.db").replace("\\", "/"), uri=True, timeout=30)

def main():
    low_priority()
    sys.path.insert(0, os.path.join(ROOT, "bench")); import bench
    w = sqlite3.connect(os.path.join(HERE, "watch.db"))
    w.execute("CREATE TABLE IF NOT EXISTS cmp(seed INT, mode TEXT, ours REAL, base REAL, ratio REAL, flag TEXT, base_json TEXT, PRIMARY KEY(seed,mode))")
    once, last_new, seen_n = "--once" in sys.argv, time.time(), -1
    while True:
        c = ro()
        rows = c.execute("SELECT seed,mode,status,cost,valid,missed,stranded,replan_failed,sched_over,router_errors,error FROM runs WHERE repeat=0 AND rng=0 ORDER BY run_id").fetchall()
        c.close()
        done = {(s, m) for s, m in w.execute("SELECT seed,mode FROM cmp")}
        if len(rows) != seen_n: seen_n, last_new = len(rows), time.time()
        for s, m, st, cost, valid, missed, stranded, rf, over, rerr, err in rows:
            if (s, m) in done: continue
            flags = []
            if st == "skipped": w.execute("INSERT INTO cmp VALUES(?,?,?,?,?,?,?)", (s, m, None, None, None, "skipped", None)); w.commit(); continue
            if st != "ok" or not valid: flags.append("ERROR %s %s" % (st, str(err)[-200:]))
            for v, n in ((missed, "MISSED"), (stranded, "STRANDED"), (rf, "REPLAN_FAILED")):
                if v and v != "[]": flags.append("%s %s" % (n, v))
            if over: flags.append("SCHEDULE_OVER_TIME")
            if rerr: flags.append("ROUTER_ERRORS %s" % rerr)
            b = bench.one_day(bench.LECTURER, s, m.split("@")[0], 0, "hidden")
            base = b.get("cost"); ratio = cost / base if cost and base else None
            if not base: flags.append("BASELINE_FAILED %s" % b.get("error"))
            if ratio and ratio > LIMIT: flags.append("LOST")
            w.execute("INSERT INTO cmp VALUES(?,?,?,?,?,?,?)", (s, m, cost, base, ratio, "; ".join(flags), json.dumps(b))); w.commit()
            if flags and not once and "--go-on" not in sys.argv:
                print("EVENT day %s %s ours %s baseline %s ratio %s: %s" % (s, m, cost, base, ratio and round(ratio, 2), "; ".join(flags)), flush=True); summary(w); return
        if once: summary(w); return
        if len(rows) >= TARGET: print("ALL RUNS DONE"); summary(w); return
        if time.time() - last_new > STALL: print("STALLED: no new run for 30 minutes"); summary(w); return
        time.sleep(20)

def summary(w):
    for m in ("static@hidden", "dynamic@hidden"):
        r = [x for x in w.execute("SELECT seed,ours,base,ratio,flag FROM cmp WHERE mode=? AND base>0 AND ours>0", (m,))]
        if r: print("%-15s days %d | lost %d %s | of them >10%% dearer %d | cost/baseline %.3f | worst %s | flagged %d" % (m, len(r), sum(x[3] > 1 for x in r),
              [(x[0], round(x[3], 2)) for x in r if x[3] > 1], sum(x[3] > 1.1 for x in r), sum(x[1] for x in r) / sum(x[2] for x in r),
              max((round(x[3], 2), x[0]) for x in r), sum(bool(x[4]) for x in r)))
if __name__ == "__main__": main()
