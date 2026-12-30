"""Exports tag IPC from results.db to CSV + JSON summary, after checking that every seed is there exactly once."""
import collections, csv, json, math, os, sqlite3, statistics as st, sys
db, out, plans = sys.argv[1:4]; FIRST, LAST = 7000, 8499
con = sqlite3.connect("file:%s?mode=ro" % db, uri=True); con.row_factory = sqlite3.Row
rows = [dict(r) for r in con.execute("SELECT * FROM v_runs WHERE tag='IPC' ORDER BY seed")]
want = set(range(FIRST, LAST + 1)); cnt = collections.Counter(r["seed"] for r in rows)
integ = {"expected": len(want), "rows": len(rows), "missing": sorted(want - set(cnt)), "extra": sorted(set(cnt) - want),
         "duplicates": [s for s, c in cnt.items() if c > 1], "status": dict(collections.Counter(r["status"] for r in rows)),
         "file_hashes": sorted({r["file_hash"] for r in rows}), "env_hashes": sorted({r["env_hash"] for r in rows}),
         "modes": sorted({r["mode"] for r in rows})}
lect = {r["seed"]: r["cost"] for r in con.execute("SELECT seed,cost FROM v_runs WHERE tag='lecturer' AND mode='dynamic' AND status='ok'")}
cols = ["seed", "mode", "status", "cost", "baseline", "result", "valid", "late_orders", "lateness", "work", "queue", "sched", "max_replan",
        "n_replans", "sched_over", "sched_error", "replan_failed", "missed", "stranded", "router_errors", "warnings", "violations", "wall", "error", "created"]
for r in rows:
    b = r["baseline"] = lect.get(r["seed"]); c = r["cost"]
    r["result"] = None if not b or c is None else "win" if c < .9 * b else "loss" if c > 1.1 * b else "tie"
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "IPC_per_seed.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
ok = [r for r in rows if r["status"] == "ok"]; c = [r["cost"] for r in ok]; n = len(c); m, sd = st.mean(c), st.stdev(c)
bad = lambda k: [r["seed"] for r in ok if r[k] not in (None, "[]", 0, "")]
S = {"integrity": integ, "n_ok": n, "mean": m, "median": st.median(c), "stdev": sd, "min": min(c), "min_seed": min(ok, key=lambda r: r["cost"])["seed"],
     "max": max(c), "max_seed": max(ok, key=lambda r: r["cost"])["seed"], "ci95": [m - 1.96 * sd / math.sqrt(n), m + 1.96 * sd / math.sqrt(n)],
     "not_ok": [(r["seed"], r["status"], r["error"]) for r in rows if r["status"] != "ok"], "invalid": [r["seed"] for r in ok if not r["valid"]],
     **{k: bad(k) for k in ("sched_error", "sched_over", "replan_failed", "missed", "stranded", "router_errors", "warnings")},
     "sched_mean": st.mean(r["sched"] for r in ok), "sched_max": max(r["sched"] for r in ok), "max_replan": max(r["max_replan"] for r in ok),
     "sum_day_wall_s": sum(r["wall"] for r in ok), "first": min(r["created"] for r in rows), "last": max(r["created"] for r in rows)}
wb = [r for r in ok if r["result"]]
if wb:
    k = collections.Counter(r["result"] for r in wb); A = sum(r["cost"] for r in wb); B = sum(r["baseline"] for r in wb)
    S["vs_lecturer"] = {"days": len(wb), **k, "total_change_pct": 100 * (A - B) / B, "lecturer_mean": B / len(wb)}
S["vs_earlier"] = {}
mine = {r["seed"]: r["cost"] for r in ok}
for f, name in (("results_public.json", "d17v6r2"), ("results_public_new.json", "d17v4r2"), ("results_public.json", "current"), ("results_public_new.json", "current")):
    old = {x["seed"]: x["cost"] for x in json.load(open(os.path.join(plans, f))) if x["name"] == name and x.get("cost") is not None}
    ss = sorted(set(old) & set(mine)); d = [mine[s] - old[s] for s in ss]
    S["vs_earlier"]["%s:%s" % (f, name)] = {"days": len(ss), "seeds": [ss[0], ss[-1]], "ipc_mean": st.mean(mine[s] for s in ss), "old_mean": st.mean(old[s] for s in ss),
        "change_pct": 100 * sum(d) / sum(old[s] for s in ss), "mean_diff_ci95": [st.mean(d) - 1.96 * st.stdev(d) / len(d) ** .5, st.mean(d) + 1.96 * st.stdev(d) / len(d) ** .5],
        "identical": sum(abs(x) < .01 for x in d), "cheaper": sum(x < -.01 for x in d), "dearer": sum(x > .01 for x in d)}
json.dump(S, open(os.path.join(out, "IPC_summary.json"), "w"), indent=1)
print(json.dumps(S, indent=1))
