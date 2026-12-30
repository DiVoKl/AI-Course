#!/usr/bin/env python3
"""
grader_c.py - checks your part C file: the model, the system with the model, and the monitor.

  py grader_c.py team07_c.py                       everything, on your own campus (team 7 -> campus 1007)
  py grader_c.py team07_c.py --part tools          only YOUR split_by_day and choose_threshold
  py grader_c.py team07_c.py --part model          only the model
  py grader_c.py team07_c.py --part system         only the system (practice real days, with and without the model)
  py grader_c.py team07_c.py --part monitor        only the monitor
  py grader_c.py team07_c.py --part system --show  + a visual replay of a practice day, with the risk of each order
  py grader_c.py team07_c.py --team 7              if your file name does not contain the team number
  py grader_c.py team07_c.py --predictions predictions_c.json

What it does (the same way the hidden grading does it, but on practice data):
  tools   : tests YOUR split_by_day and choose_threshold (the hidden grader: the same kind of tests, other data)
  model   : calls YOUR train() on history days 1-40, then YOUR predict_proba() on days 41-50 (features only)
  system  : calls train() on all 50 history days, then runs the 6 practice real days twice: with your model
            (ctx.risk gives probabilities) and without it (ctx.risk gives None). Same scheduler, real delays.
  monitor : calls monitor() on a normal week and on a week with drift.
Your code runs in a separate process (runner_c.py) and never sees the real delays or future orders.
"""
import argparse, csv, json, math, multiprocessing as mp, os, re, statistics, sys
import runner_c, world_c, features_c

HERE = os.path.dirname(os.path.abspath(__file__))
F = features_c.FEATURES
NUMERIC_OUT = ["day", "order", "deadline_s", "picked_s", "robot", "delivered_s", "actual_trip_s", "lateness_s", "late"]


def read_csv(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append({k: (float(v) if "." in v else int(v)) for k, v in r.items()})
    return rows


OUTCOME_COLUMNS = ["day", "order", "deadline_s", "picked_s", "robot", "delivered_s", "actual_trip_s", "lateness_s", "late"]


PATHS = {}        # the sandbox folder -> your folder, so that error messages show your own file names


def explain(err):
    """An error from YOUR code (it comes from your process as text) -> a short message, plus a hint for common mistakes."""
    s = str(err).strip()
    for a, b in PATHS.items():
        s = s.replace(a, b)
    lines = [l for l in s.splitlines() if l.strip() and not set(l.strip()) <= set("~^")]
    msg = "\n      ".join(lines[-4:])
    m = re.search(r"KeyError: '([^']+)'", s)
    if m and m.group(1) in OUTCOME_COLUMNS:
        msg += ("\n   HINT: predict_proba gets ONLY the FEATURES columns. '%s' is not one of them: it is not known when"
                "\n         the order arrives (see the document, section 'the data')." % m.group(1))
    if "No module named 'sklearn'" in s or "No module named 'numpy'" in s:
        msg += "\n   HINT: install it once:   py -m pip install scikit-learn numpy"
    if "No such file or directory" in s and any(d in s for d in runner_c.DATA_DIRS):
        msg += ("\n   HINT: your code may not read the data files itself (history, realdays, monitor): it gets its data"
                "\n         only from the grader - train(rows), predict_proba(model, row), monitor(model, rows).")
    if "float() argument" in s or "could not convert" in s:
        msg += "\n   HINT: predict_proba must return ONE number between 0 and 1."
    return msg


def features_only(row):
    return {k: row[k] for k in F}


def metrics(y, p, thr):
    tp = sum(1 for a, b in zip(y, p) if a == 1 and b >= thr)
    fn = sum(1 for a, b in zip(y, p) if a == 1 and b < thr)
    fp = sum(1 for a, b in zip(y, p) if a == 0 and b >= thr)
    n = len(y)
    return {"recall": tp / max(1, tp + fn), "precision": tp / max(1, tp + fp), "cost_per_order": (5 * fn + fp) / n,
            "flagged": (tp + fp) / n, "auc": auc(y, p)}


def auc(y, p):
    pos = [b for a, b in zip(y, p) if a == 1]
    neg = [b for a, b in zip(y, p) if a == 0]
    if not pos or not neg:
        return None
    pairs = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg])
    rank, i, rsum = 1, 0, 0.0
    while i < len(pairs):                      # average ranks for ties
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        avg = (rank + rank + (j - i) - 1) / 2
        rsum += avg * sum(1 for k in range(i, j) if pairs[k][1] == 1)
        rank += j - i
        i = j
    return (rsum - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def rule_threshold(train_rows):
    """The comparison rule: flag when plan_slack_s is below a limit, the limit chosen on the training days
    (recall >= 80% there, lowest 5 FN + FP)."""
    y = [r["late"] for r in train_rows]
    s = [-r["plan_slack_s"] for r in train_rows]
    best = None
    for t in sorted(set(s)):
        m = metrics(y, s, t)
        if m["recall"] >= 0.8 and (best is None or m["cost_per_order"] < best[0]):
            best = (m["cost_per_order"], t)
    return best[1] if best else min(s)


def router_path_of(team_path):
    src = open(team_path, encoding="utf-8").read()
    m = re.search(r'^PART_A_FILE\s*=\s*[\'"]([^\'"]+)[\'"]', src, re.M)
    if not m:
        raise SystemExit("No PART_A_FILE in %s" % team_path)
    p = os.path.join(os.path.dirname(os.path.abspath(team_path)), m.group(1))
    if not os.path.exists(p):
        raise SystemExit("PART_A_FILE = %r, but %s does not exist (put your part A file next to it)." % (m.group(1), p))
    return p


def team_constants(tp):
    """THRESHOLD as your file really sets it (asked from your process, so a computed value works too)."""
    out = {"recall": 0.8}                       # the requirement (the same for everybody)
    try:
        out["threshold"] = tp.call(30, "threshold")
    except RuntimeError as e:
        print("   your file has no usable THRESHOLD (%s) - using 0.5" % str(e).strip().splitlines()[-1])
        out["threshold"] = 0.5
    return out


# ------------------------------------------------------------------ your validation tools
def _cost_recall(probs, labels, thr):
    fn = sum(1 for p, y in zip(probs, labels) if y == 1 and p < thr)
    fp = sum(1 for p, y in zip(probs, labels) if y == 0 and p >= thr)
    pos = sum(labels)
    return 5 * fn + fp, (pos - fn) / pos if pos else 1.0


def threshold_cases(seed=4030641):
    """Test cases for choose_threshold: (name, probs, labels, min_recall). The hidden grader uses another seed."""
    import random
    rnd = random.Random(seed)
    cases = []
    for n, rate, mr in ((600, 0.3, 0.8), (600, 0.3, 0.9), (400, 0.12, 0.8)):
        labels = [1 if rnd.random() < rate else 0 for _ in range(n)]
        probs = [round(min(1, max(0, rnd.gauss(0.55 if y else 0.35, 0.18))), 2) for y in labels]   # with ties
        cases.append(("%d orders, %d%% late, min_recall %.1f" % (n, 100 * rate, mr), probs, labels, mr))
    return cases


def check_tools(tp, hist, k=5, quiet=False, seed=4030641):
    """Tests split_by_day and choose_threshold. Returns {"split": bool, "threshold": bool, "notes": [...]}."""
    say = (lambda *a: None) if quiet else print
    out = {"split": False, "threshold": False, "notes": []}
    def note(t):
        out["notes"].append(t); say("      " + t)
    say("   split_by_day(history, %d):" % k)
    try:
        folds = tp.call(60, "split_by_day", hist, k)
        ok = True
        if not isinstance(folds, (list, tuple)) or len(folds) != k:
            note("expected a list of %d lists" % k); ok = False
        else:
            seen = {}
            for f, fold in enumerate(folds):
                for i in fold:
                    try:
                        i = int(i) if int(i) == i else None          # numpy integers are fine too
                    except (TypeError, ValueError):
                        i = None
                    if i is None or not 0 <= i < len(hist):
                        note("fold %d has something that is not a row index" % (f + 1)); ok = False; break
                    if i in seen:
                        note("row %d is in fold %d and in fold %d" % (i, seen[i] + 1, f + 1)); ok = False; break
                    seen[i] = f
            if ok and len(seen) != len(hist):
                note("%d of the %d rows are in no fold" % (len(hist) - len(seen), len(hist))); ok = False
            if ok:
                where = {}
                for i, f in seen.items():
                    where.setdefault(hist[i]["day"], set()).add(f)
                split = [d for d, fs in sorted(where.items()) if len(fs) > 1]
                if split:
                    note("%d days have orders in more than one fold (for example day %d: folds %s)"
                         % (len(split), split[0], sorted(f + 1 for f in where[split[0]]))); ok = False
                else:
                    ndays = [sum(1 for d, fs in where.items() if f in fs) for f in range(k)]
                    if max(ndays) - min(ndays) > 1:
                        note("days per fold are %s - not balanced (at most 1 apart)" % ndays); ok = False
                    else:
                        note("days per fold: %s" % ndays)
        out["split"] = ok
    except Exception as e:
        note("error: %s" % str(e).strip().splitlines()[-1])
    say("      -> %s" % ("PASS" if out["split"] else "FAIL"))
    say("   choose_threshold(probs, labels, min_recall):")
    ok = True
    for name, probs, labels, mr in threshold_cases(seed):
        try:
            t = tp.call(60, "choose_threshold", probs, labels, mr)
        except Exception as e:
            note("%s: error: %s" % (name, str(e).strip().splitlines()[-1])); ok = False; continue
        best = min(c for c, r in (_cost_recall(probs, labels, u) for u in set(probs)) if r >= mr)
        c, r = _cost_recall(probs, labels, t)
        good = r >= mr and c <= best
        ok = ok and good
        note("%s: you chose %.3f -> recall %.1f%%, cost %d  (%s)" % (
            name, t, 100 * r, c, "the lowest possible" if good else
            ("recall is below %.0f%%" % (100 * mr) if r < mr else "a lower cost is possible")))
    out["threshold"] = ok
    say("      -> %s" % ("PASS" if ok else "FAIL"))
    return out


def part_tools(tp, hist, report):
    print("\n=== YOUR VALIDATION TOOLS (the hidden grader runs the same kind of tests on other data)")
    report["tools"] = check_tools(tp, hist)


# ------------------------------------------------------------------ parts
def part_model(tp, hist, consts, report):
    train = [r for r in hist if r["day"] <= 40]
    test = [r for r in hist if r["day"] > 40]
    print("\n=== MODEL: train() on history days 1-40 (%d orders), predict_proba() on days 41-50 (%d orders)"
          % (len(train), len(test)))
    secs = tp.call(runner_c.TRAIN_LIMIT * 3 + 60, "train", train)
    print("   train() took %.1f s%s" % (secs, "  - MORE than the limit (%d s): on the hidden days this gives 0 points"
                                       " for the model!" % runner_c.TRAIN_LIMIT if secs > runner_c.TRAIN_LIMIT else ""))
    p = tp.call(300, "predict", [features_only(r) for r in test])
    y = [r["late"] for r in test]
    bad = [v for v in p if not (0.0 <= v <= 1.0) or v != v]
    if bad:
        print("   predict_proba returned %d values outside 0..1 (e.g. %r)" % (len(bad), bad[0]))
    thr = consts["threshold"]
    m = metrics(y, p, thr)
    rt = rule_threshold(train)
    mr = metrics(y, [-r["plan_slack_s"] for r in test], rt)
    late = sum(y) / len(y)
    print("   %d%% of these orders were late. Requirement: recall >= 80%%, and as low a cost 5*FN + FP as possible." % round(100 * late))
    print("   %-30s recall %5.1f%%  precision %5.1f%%  flagged %5.1f%%  cost/order %.3f  AUC %s" %
          ("YOUR MODEL (THRESHOLD %.3g)" % thr, 100 * m["recall"], 100 * m["precision"], 100 * m["flagged"],
           m["cost_per_order"], "%.3f" % m["auc"] if m["auc"] is not None else "-"))
    print("   %-30s recall %5.1f%%  precision %5.1f%%  flagged %5.1f%%  cost/order %.3f  AUC %s" %
          ("rule: plan_slack_s", 100 * mr["recall"], 100 * mr["precision"], 100 * mr["flagged"], mr["cost_per_order"],
           "%.3f" % mr["auc"] if mr["auc"] is not None else "-"))
    print("   %-30s recall 100.0%%  precision %5.1f%%  flagged 100.0%%  cost/order %.3f" %
          ("flag every order", 100 * late, 1 - late))
    if consts["recall"] is not None:
        ok = m["recall"] >= consts["recall"]
        print("   requirement recall >= 80%%: on these practice days %s" % ("MET" if ok else "NOT MET"))
    report["model"] = {"train_secs": secs, "threshold": thr, "you": m, "rule": mr, "late_rate": late,
                       "below_flag_all": 1 - m["cost_per_order"] / (1 - late) if late < 1 else None,
                       "out_of_range": len(bad)}
    if late < 1:
        print("   your cost is %.0f%% %s than flagging every order (this is what the grade looks at, with recall >= 80%%)"
              % (abs(100 * (1 - m["cost_per_order"] / (1 - late))),
                 "lower" if m["cost_per_order"] < 1 - late else "HIGHER"))


def part_system(tp, seed, hist, consts, report, show, tag):
    print("\n=== SYSTEM: train() on all 50 history days, then the practice real days with and without your model")
    secs = tp.call(runner_c.TRAIN_LIMIT * 3 + 60, "train", hist)
    rows, first = [], None
    for k in range(101, 107):
        path = os.path.join(HERE, "realdays", "%d_%d.json" % (seed, k))
        if not os.path.exists(path):
            print("   (no practice day %s)" % path); continue
        real = world_c.load(path)
        a = runner_c.run_real_day(tp, seed, "public", k, real, True, rng_seed=k, record=show and first is None,
                                  threshold=consts["threshold"])
        b = runner_c.run_real_day(tp, seed, "public", k, real, False, rng_seed=k)
        if show and first is None:
            first = a
        for x, name in ((a, "with"), (b, "without")):
            if not x["check_ok"]:
                print("   RULE VIOLATION (%s model):" % name, x["violations"][:2])
            if x.get("schedule_error"):
                print("   schedule() crashed (%s model):\n      %s" % (name, x["schedule_error"].replace("\n", "\n      ")))
            bad = [r for r in x["replans"] if r["error"] or r["over"]]
            if bad:
                print("   replan() failed %d times (%s model): %s" % (len(bad), name, bad[0]["error"] or "over time"))
        late_with = len(a["late"]) + len(a["missed"])
        late_without = len(b["late"]) + len(b["missed"])
        print("   day %d%s: cost with model %9.1f (late %2d) | without %9.1f (late %2d)" %
              (k, " (rain)" if real.rain else "       ", a["cost"], late_with, b["cost"], late_without))
        rows.append({"day": k, "rain": real.rain, "with": a["cost"], "without": b["cost"],
                     "late_with": late_with, "late_without": late_without})
    if rows:
        tw, to = sum(r["with"] for r in rows), sum(r["without"] for r in rows)
        change = sum((r["with"] - r["without"]) / r["without"] for r in rows if r["without"]) / len(rows)
        print("   total: with %.0f, without %.0f" % (tw, to))
        print("   on an average day the model %s the day's cost by %.1f%%  (each day counts the same; this is what the grade looks at)" %
              ("LOWERS" if change < 0 else "raises", abs(100 * change)))
        report["system"] = {"days": rows, "with": tw, "without": to, "change": change, "train_secs": secs}
    if show and first is not None:
        import replay
        name = "replay_%s_day%d.html" % (tag, first["day"].day_number)
        replay.write(name, first["day"], first, title="%s - campus %d, practice real day %d (with model)" %
                     (tag, seed, first["day"].day_number),
                     extra={"risk": {str(k): v for k, v in first["risk"].items()}, "threshold": consts["threshold"]})
        print("   replay written to", name)
        report["replay"] = name


def part_monitor(tp, seed, report, hist=None):
    print("\n=== MONITOR: monitor() on a normal week and on a week with drift (feature rows only, no labels)")
    if hist is not None:
        tp.call(runner_c.TRAIN_LIMIT * 3 + 60, "train", hist)   # monitor() compares against a model trained on all 50 days
    out = {}
    for name in ("normal", "drift"):
        path = os.path.join(HERE, "monitor", "monitor_%d_%s.csv" % (seed, name))
        if not os.path.exists(path):
            print("   (missing %s)" % path); continue
        rows = [features_only(r) for r in read_csv(path)]
        res = tp.call(120, "monitor", rows)
        alarm = bool(res.get("alarm")) if isinstance(res, dict) else None
        if alarm is None:
            print('   monitor() must return a dict like {"alarm": True, "why": "..."}; it returned %r' % (res,))
        want = name == "drift"
        print("   %-7s week: alarm=%s  %s   why: %s" % (name, alarm, "(as it should be)" if alarm == want else
                                                       "(NOT what you want)", res.get("why", "") if isinstance(res, dict) else res))
        out[name] = {"alarm": alarm, "why": res.get("why") if isinstance(res, dict) else str(res)}
    report["monitor"] = out


def main():
    ap = argparse.ArgumentParser(description="Part C grader")
    ap.add_argument("team_file")
    ap.add_argument("--team", type=int, default=None)
    ap.add_argument("--campus", type=int, default=None, help="use another campus (e.g. 1, 2, 3)")
    ap.add_argument("--part", choices=["all", "tools", "model", "system", "monitor"], default="all")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--predictions", default=None)
    a = ap.parse_args()
    team = os.path.abspath(a.team_file)
    tag = os.path.splitext(os.path.basename(team))[0]
    if a.campus:
        seed = a.campus
    else:
        num = a.team
        if num is None:
            m = re.search(r'team0*(\d+)', tag)
            if not m:
                raise SystemExit("Cannot find the team number in the file name; use --team N.")
            num = int(m.group(1))
        seed = 1000 + num
    hpath = os.path.join(HERE, "history", "history_%d.csv" % seed)
    if not os.path.exists(hpath):
        raise SystemExit("No history file %s - is the team number right? (or use --campus 1)" % hpath)
    hist = read_csv(hpath)
    rpath = router_path_of(team)
    print("team file %s, campus %d, robots drive with %s" % (os.path.basename(team), seed, os.path.basename(rpath)))
    import shutil
    team_copy, router_copy, tmp = runner_c.sandbox(team, rpath)       # your folder without the data folders
    PATHS[os.path.join(tmp, "team")] = os.path.dirname(team)
    try:
        tp = runner_c.TeamProcess(team_copy, router_copy, cwd=os.path.dirname(team_copy))
    except (RuntimeError, TimeoutError) as e:
        print("\nYour files could not be loaded (an error while Python reads them):\n      %s" % explain(e))
        shutil.rmtree(tmp, ignore_errors=True)
        raise SystemExit(1)
    consts = team_constants(tp)
    report = {"team_file": os.path.basename(team), "campus": seed, "constants": consts}
    parts = [("tools", lambda: part_tools(tp, hist, report)),
             ("model", lambda: part_model(tp, hist, consts, report)),
             ("system", lambda: part_system(tp, seed, hist, consts, report, a.show, tag)),
             ("monitor", lambda: part_monitor(tp, seed, report, None if a.part == "all" and "system" in report else hist))]
    try:
        for name, run in parts:
            if a.part not in ("all", name):
                continue
            try:
                run()
            except RuntimeError as e:          # an error inside YOUR code: show it, go on with the next part
                print("\n   YOUR CODE CRASHED in the %s part:\n      %s" % (name.upper(), explain(e)))
                report.setdefault("errors", {})[name] = str(e)[-600:]
            except TimeoutError as e:          # your process was stopped: the next parts cannot run
                print("\n   STOPPED in the %s part: %s (an endless loop? a very slow train?)" % (name.upper(), e))
                report.setdefault("errors", {})[name] = str(e)
                break
    finally:
        tp.close()
        shutil.rmtree(tmp, ignore_errors=True)
    if a.predictions:
        pred = json.load(open(a.predictions))
        print("\n=== predictions vs measurements (practice data)")
        pairs = [("recall", report.get("model", {}).get("you", {}).get("recall")),
                 ("cost_per_order", report.get("model", {}).get("you", {}).get("cost_per_order")),
                 ("system_change", report.get("system", {}).get("change"))]
        for k, v in pairs:
            if k in pred and v is not None:
                print("   %-15s predicted %8.3f  measured %8.3f" % (k, float(pred[k]), v))
        report["predictions"] = pred
    out = "results_%s.json" % tag
    json.dump(report, open(out, "w"), indent=1, default=str)
    print("\nresults written to", out)
    if a.show and report.get("replay") and not a.no_open:
        import webbrowser
        webbrowser.open("file://" + os.path.abspath(report["replay"]))


if __name__ == "__main__":
    main()
