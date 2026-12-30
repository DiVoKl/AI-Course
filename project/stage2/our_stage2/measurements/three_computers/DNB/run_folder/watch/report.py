"""Writes docs/stage2/our_stage2/LOST_DAYS.md from causes.json (our explanations) and watch.db (all compared runs)."""
import json, os, sqlite3
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, *[".."] * 4))
J = json.load(open(os.path.join(HERE, "causes.json"), encoding="utf-8")); w = sqlite3.connect(os.path.join(HERE, "watch.db"))
L = ["# Lost days of the big collection", "", "Final version on the notebook, hidden-size days. **Lost** = dearer than the lecturer's baseline on the same day, by any amount.",
     "This file is written by `stage2/check/dnb_run/watch/report.py`; the numbers are from the finished collection, days 8000-8499 (30.12). Each lost day was then run 4 more times.", "", "## Count", "",
     "| computer | days | compared | lost | of them more than 10% dearer | our cost / baseline |", "|---|---|---|---|---|---|"]
for m in ("static", "dynamic"):
    r = w.execute("SELECT ours,base,ratio FROM cmp WHERE mode=? AND ratio IS NOT NULL", (m + "@hidden",)).fetchall()
    if r: L.append("| DNB | %s | %d | **%d** | %d | %.1f%% |" % (m, len(r), sum(x[2] > 1 for x in r), sum(x[2] > 1.1 for x in r), 100 * sum(x[0] for x in r) / sum(x[1] for x in r)))
L += ["", "## Problems to fix", "", "**DNB** = notebook, **DPC** = PC, **IPC** = collaborator's computer; – = no runs yet. Each counter is the number of lost days with that cause. A day can have more than one. The computer is where the day was lost; it does not mean that the computer is the reason.", "", "| | problem | what happens | total | DNB | DPC | IPC | days |", "|---|---|---|---|---|---|---|---|"]
D = J["days"]; hit = lambda p: [d for d in D if p in d["causes"]]
for p, (t, x) in sorted(J["problems"].items(), key=lambda kv: (-len(hit(kv[0])), kv[0])):
    L.append("| %s | %s | %s | **%d** | %s | %s |" % (p, t, x, len(hit(p)), " | ".join(str(sum(d["computer"] == k for d in hit(p))) if k == "DNB" else "–" for k in ("DNB", "DPC", "IPC")), ", ".join("%d %s (%s)" % (d["seed"], d["mode"], d["computer"]) for d in hit(p)) or "–"))
L += ["", "## Each day, and why", ""] + ([] if D else ["None so far.", ""])
for d in D:
    r = w.execute("SELECT ours,base,ratio FROM cmp WHERE seed=? AND mode=?", (d["seed"], d["mode"] + "@hidden")).fetchone()
    L += ["### %d %s, %s: %s against %s (%+.0f%%)" % (d["seed"], d["mode"], d["computer"], format(r[0], ",.0f"), format(r[1], ",.0f"), 100 * (r[2] - 1)), "", "**Causes:** " + ", ".join(d["causes"]), "", d["why"], ""]
if J.get("earlier"):
    L += ["## Lost in the first runs, one at a time (28.12)", "", "Not in the counters. The collection was started again with two runs at a time; these days are run again there.", ""]
    for d in J["earlier"]: L += ["### %d %s, %s" % (d["seed"], d["mode"], d["computer"]), "", "**Causes:** " + ", ".join(d["causes"]), "", d["why"], ""]
known = {(d["seed"], d["mode"]) for d in D}
open_ = [(s, m.split("@")[0]) for s, m, f in w.execute("SELECT seed,mode,flag FROM cmp WHERE flag NOT IN ('','skipped')") if (s, m.split("@")[0]) not in known]
if open_: L += ["**Not explained yet:** " + ", ".join("%d %s" % x for x in open_), ""]
open(os.path.join(REPO, "docs", "stage2", "our_stage2", "LOST_DAYS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L).rstrip() + "\n")
print("written;", len(D), "explained,", len(open_), "open")
