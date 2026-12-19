#!/usr/bin/env python3
"""
bench.py - test bench for part B, with an SQLite database (for our own checking, NOT part of the solution).

No scheduling logic here: it only calls the course's grader (grader_b.run_once + validate_b.check), stores what comes
back in results.db, and compares versions with each other and with the lecturer's baseline.

  py bench.py run ../our_stage2/team09_scheduler.py --tag current --repeat 2     # 100 dynamic days x 2 repeats
  py bench.py run copy_f1.py --tag f1 --repeat 2
  py bench.py report f1 --vs current                                     # verdict: real gain or noise?
  py bench.py report current                                              # one version vs the lecturer
  py bench.py sql "SELECT seed, cost FROM v_runs WHERE tag='f1' ORDER BY cost DESC LIMIT 5"
  py bench.py versions                                                    # what is in the database

Days: seeds 8001-8100, public size, dynamic by default (--mode static|both). Stop any time; rerun = continue.
The lecturer's results are stored once per "environment" (hash of the teacher files + our router) and re-run
automatically only when one of those files changes.
Rules: tie = within +-10%; win = more than 10% cheaper; loss = more than 10% dearer.
"""
import argparse, datetime, hashlib, json, os, sqlite3, statistics as st, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE2 = os.path.dirname(HERE)
TEACH = os.path.join(STAGE2, "teachers_stage2")
ROUTER = os.path.join(STAGE2, "our_stage2", "team09_router.py")
LECTURER = os.path.join(TEACH, "baseline_b.py")
DB = os.path.join(HERE, "results.db")
ENV_FILES = ["campus.py", "fleet.py", "engine.py", "validate_b.py", "grader_b.py", "baseline_b.py"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS versions (version_id INTEGER PRIMARY KEY, tag TEXT, file_name TEXT, file_hash TEXT,
    git_commit TEXT, created TEXT, notes TEXT, UNIQUE(tag, file_hash));
CREATE TABLE IF NOT EXISTS runs (run_id INTEGER PRIMARY KEY, version_id INTEGER, env_hash TEXT, seed INTEGER,
    mode TEXT, rng INTEGER, repeat INTEGER, status TEXT, error TEXT, cost REAL, valid INTEGER, violations TEXT,
    late_orders INTEGER, lateness REAL, work REAL, queue REAL, sched REAL, sched_error TEXT, sched_over INTEGER,
    n_replans INTEGER, max_replan REAL, replan_failed TEXT, missed TEXT, stranded TEXT, router_errors INTEGER,
    warnings INTEGER, late_known_at_start REAL, late_arrived_later REAL, late_normal REAL, late_priority REAL,
    wall REAL, load1 REAL, created TEXT, source TEXT,
    UNIQUE(version_id, env_hash, seed, mode, rng, repeat));
CREATE TABLE IF NOT EXISTS orders (run_id INTEGER, order_id INTEGER, weight INTEGER, known_at INTEGER,
    release INTEGER, deadline INTEGER, delivered INTEGER, lateness REAL, robot INTEGER);
CREATE TABLE IF NOT EXISTS replans (run_id INTEGER, time INTEGER, kind TEXT, secs REAL, error TEXT, over INTEGER);
CREATE TABLE IF NOT EXISTS events (env_hash TEXT, seed INTEGER, mode TEXT, idx INTEGER, time INTEGER, kind TEXT,
    robot INTEGER, until_t INTEGER, orders TEXT, UNIQUE(env_hash, seed, mode, idx));
CREATE INDEX IF NOT EXISTS i_runs ON runs(version_id, mode, seed);
CREATE INDEX IF NOT EXISTS i_orders ON orders(run_id);
CREATE INDEX IF NOT EXISTS i_replans ON replans(run_id);
CREATE VIEW IF NOT EXISTS v_runs AS SELECT v.tag, v.file_hash, r.* FROM runs r JOIN versions v USING(version_id);
"""


# ------------------------------------------------------------------ helpers
def file_hash(path):
    """Hash of the file's text with line endings normalised (same hash on Windows and Linux)."""
    return hashlib.sha1(open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()[:12]


def env_hash():
    h = hashlib.sha1()
    for f in ENV_FILES:
        h.update(open(os.path.join(TEACH, f), "rb").read().replace(b"\r\n", b"\n"))
    h.update(open(ROUTER, "rb").read().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]


def git_commit():
    try:
        return subprocess.run(["git", "-C", STAGE2, "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, timeout=10).stdout.strip() or None
    except Exception:  # noqa
        return None


def db():
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    return con


def version_id(con, tag, path, notes=None, router=None):
    h = file_hash(path)
    if router and os.path.abspath(router) != os.path.abspath(ROUTER):
        h = hashlib.sha1((h + file_hash(router)).encode()).hexdigest()[:12]   # own router: part of the version
    row = con.execute("SELECT version_id FROM versions WHERE tag=? AND file_hash=?", (tag, h)).fetchone()
    if row:
        return row[0]
    old = con.execute("SELECT file_hash FROM versions WHERE tag=? ORDER BY version_id DESC LIMIT 1", (tag,)).fetchone()
    if old:
        print("NOTE: tag %r already has results for a different file content (%s); this is a new version (%s)."
              % (tag, old[0], h))
    con.execute("INSERT INTO versions(tag, file_name, file_hash, git_commit, created, notes) VALUES(?,?,?,?,?,?)",
                (tag, os.path.basename(path), h, git_commit(), datetime.datetime.now().isoformat(timespec="seconds"), notes))
    con.commit()
    return con.execute("SELECT version_id FROM versions WHERE tag=? AND file_hash=?", (tag, h)).fetchone()[0]


def _grader():
    if TEACH not in sys.path:
        sys.path.insert(0, TEACH)
    import grader_b, fleet, validate_b
    return grader_b, fleet, validate_b


# ------------------------------------------------------------------ one day (calls the grader, nothing else)
def one_day(team, seed, mode, rng, size="public", router=None):
    grader_b, fleet, validate_b = _grader()
    out = {"seed": seed, "mode": mode if size == "public" else "%s@%s" % (mode, size), "rng": rng}
    try:
        day = fleet.make_day(seed, size, mode, None)
    except fleet.DayError as ex:
        out.update(status="skipped", error=str(ex)); return out
    t0 = time.time()
    r = grader_b.run_once(team, router or ROUTER, seed, size, mode, None, rng_seed=seed * 1000 + rng, events=len(day.events))
    out.update(status=r.get("status"), error=r.get("error"), wall=round(time.time() - t0, 1),
               events=day.events, load1=(os.getloadavg()[0] if hasattr(os, "getloadavg") else None))
    if r.get("status") != "ok":
        return out
    chk = validate_b.check(day, {int(a): b for a, b in r["logs"].items()})
    robot_of = {}
    for rid, lg in r["logs"].items():
        for e in lg:
            if e[0] == "dropoff":
                robot_of[e[4]] = int(rid)
    orders, split = [], {"late_known_at_start": 0.0, "late_arrived_later": 0.0, "late_normal": 0.0, "late_priority": 0.0}
    for o in day.orders:
        t = r["delivered"].get(o.id)
        late = o.weight * max(0, t - o.deadline) if t is not None else None
        if late is not None:
            split["late_known_at_start" if o.known_at == 0 else "late_arrived_later"] += late
            split["late_priority" if o.weight == 3 else "late_normal"] += late
        orders.append((o.id, o.weight, o.known_at, o.release, o.deadline, t, late, robot_of.get(o.id)))
    rp = r.get("replans") or []
    out.update(cost=chk["cost"], valid=int(bool(chk["ok"])), violations=json.dumps(chk["violations"][:3]),
               late_orders=len(r["late"]), lateness=r["lateness"], work=r["work"], queue=r["queue_wait"],
               sched=r["schedule_secs"], sched_error=r["schedule_error"], sched_over=int(bool(r["schedule_over"])),
               n_replans=len(rp), max_replan=max([x["secs"] for x in rp] or [0]),
               replan_failed=json.dumps([[x["time"], x["kind"], (x["error"] or "over time")[-200:]] for x in rp
                                         if x["error"] or x["over"]]),
               missed=json.dumps(r["missed"]), stranded=json.dumps(r["stranded"]), router_errors=r["router"]["errors"],
               warnings=len(r["warnings"]), orders=orders,
               replans=[(x["time"], x["kind"], x["secs"], x["error"], int(bool(x["over"]))) for x in rp], **split)
    return out


RUN_COLS = ["status", "error", "cost", "valid", "violations", "late_orders", "lateness", "work", "queue", "sched",
            "sched_error", "sched_over", "n_replans", "max_replan", "replan_failed", "missed", "stranded",
            "router_errors", "warnings", "late_known_at_start", "late_arrived_later", "late_normal", "late_priority",
            "wall", "load1"]


def store(con, vid, env, x, rep, source="bench"):
    con.execute("DELETE FROM runs WHERE version_id=? AND env_hash=? AND seed=? AND mode=? AND rng=? AND repeat=?",
                (vid, env, x["seed"], x["mode"], x["rng"], rep))
    cols = ["version_id", "env_hash", "seed", "mode", "rng", "repeat", "created", "source"] + RUN_COLS
    vals = [vid, env, x["seed"], x["mode"], x["rng"], rep, datetime.datetime.now().isoformat(timespec="seconds"),
            source] + [x.get(c) for c in RUN_COLS]
    cur = con.execute("INSERT INTO runs(%s) VALUES(%s)" % (",".join(cols), ",".join("?" * len(cols))), vals)
    rid = cur.lastrowid
    con.executemany("INSERT INTO orders VALUES(%d,?,?,?,?,?,?,?,?)" % rid, x.get("orders") or [])
    con.executemany("INSERT INTO replans VALUES(%d,?,?,?,?,?)" % rid, x.get("replans") or [])
    for i, e in enumerate(x.get("events") or []):
        con.execute("INSERT OR IGNORE INTO events VALUES(?,?,?,?,?,?,?,?,?)",
                    (env, x["seed"], x["mode"], i, e["time"], e["kind"], e.get("robot"), e.get("until"),
                     json.dumps(e.get("orders")) if e.get("orders") else None))
    con.commit()


def run_version(con, path, tag, seeds, modes, rng, repeats, jobs, notes=None, size="public", router=None):
    path = os.path.abspath(path)
    router = os.path.abspath(router) if router else None
    vid, env = version_id(con, tag, path, notes, router), env_hash()
    have = {(s, m, rp) for s, m, rp in con.execute(
        "SELECT seed, mode, repeat FROM runs WHERE version_id=? AND env_hash=? AND rng=? AND status IN ('ok','skipped')",
        (vid, env, rng))}
    key = lambda m: m if size == "public" else "%s@%s" % (m, size)
    todo = [(s, m, rp) for rp in range(repeats) for s in range(seeds[0], seeds[1] + 1) for m in modes
            if (s, key(m), rp) not in have]
    print("%s [%s, file %s, env %s]: %d day-runs to do, %d already in the database"
          % (tag, os.path.basename(path), file_hash(path), env, len(todo), len(have)), flush=True)
    if not todo:
        return
    with ThreadPoolExecutor(jobs) as ex:
        futs = {ex.submit(one_day, path, s, m, rng, size, router): rp for s, m, rp in todo}
        for k, f in enumerate(as_completed(futs), 1):
            x = f.result()
            store(con, vid, env, x, futs[f])
            print("[%d/%d] %s seed %d %-7s repeat %d  cost %s %s" % (k, len(todo), tag, x["seed"], x["mode"], futs[f],
                  "%.0f" % x["cost"] if x.get("cost") is not None else "-", "" if x["status"] == "ok" else x["status"]),
                  flush=True)


def ensure_lecturer(con, seeds, modes, jobs, size="public"):
    """The lecturer's solution is deterministic: run once per environment, re-run only if a teacher file changed."""
    run_version(con, LECTURER, "lecturer", seeds, modes, 0, 1, jobs, notes="baseline_b.py (lecturer)", size=size)


# ------------------------------------------------------------------ report
def latest_vid(con, tag):
    row = con.execute("SELECT version_id, file_hash FROM versions WHERE tag=? ORDER BY version_id DESC LIMIT 1",
                      (tag,)).fetchone()
    if not row:
        raise SystemExit("no version with tag %r (see: py bench.py versions)" % tag)
    return row


ONLY_REPEAT = None


def per_day(con, vid, env, mode):
    """{seed: [costs of every ok repeat]} and the run rows."""
    q, args = "SELECT * FROM v_runs WHERE version_id=? AND env_hash=? AND mode=?", [vid, env, mode]
    if ONLY_REPEAT is not None:
        q += " AND repeat=?"; args.append(ONLY_REPEAT)
    rows = con.execute(q, args).fetchall()
    cols = [d[0] for d in con.execute("SELECT * FROM v_runs LIMIT 0").description]
    rows = [dict(zip(cols, r)) for r in rows]
    days = {}
    for r in rows:
        if r["status"] == "ok":
            days.setdefault(r["seed"], []).append(r["cost"])
    return days, rows


def repeat_totals(rows, seeds):
    by = {}
    for r in rows:
        if r["status"] == "ok" and r["seed"] in seeds:
            by.setdefault(r["repeat"], {})[r["seed"]] = r["cost"]
    return [sum(d.values()) for d in by.values() if len(d) == len(seeds)]


def wtl(a, b):
    d = (a - b) / b
    return "W" if d < -0.10 else ("L" if d > 0.10 else "T")


def show_version(name, days, rows):
    ok = [r for r in rows if r["status"] == "ok"]
    means = {s: st.mean(c) for s, c in days.items()}
    print("\n=== %s: %d days, %d runs" % (name, len(days), len(rows)))
    if not ok:
        return
    best = min(means, key=means.get); worst = max(means, key=means.get)
    print("   total %.0f | mean %.0f | median %.0f | best %.0f (%d) | worst %.0f (%d)   [per-day mean over repeats]"
          % (sum(means.values()), st.mean(means.values()), st.median(means.values()), means[best], best, means[worst], worst))
    nrep = max(len(c) for c in days.values())
    if nrep > 1:
        sw = sorted(((max(c) / min(c), s, c) for s, c in days.items() if len(c) > 1 and min(c) > 0), reverse=True)
        print("   noise between repeats: median day swing x%.2f, worst days %s" % (
            st.median(x[0] for x in sw), ", ".join("%d x%.1f (%s)" % (s, q, "/".join("%.0f" % v for v in c)) for q, s, c in sw[:3])))
    print("   late orders %.1f/run-day | queues %.0f s | schedule() max %.1f s | replan() max %.2f s" % (
        st.mean(r["late_orders"] for r in ok), sum(r["queue"] for r in ok) / max(1, nrep),
        max(r["sched"] for r in ok), max(r["max_replan"] or 0 for r in ok)))
    k = ("late_known_at_start", "late_arrived_later", "late_normal", "late_priority")
    if ok[0].get("late_normal") is not None:
        print("   weighted lateness per repeat: known at start %.0f | arrived later %.0f | normal %.0f | priority %.0f"
              % tuple(sum(r[c] or 0 for r in ok) / nrep for c in k))
    errs = []
    for r in rows:
        p = []
        if r["status"] not in ("ok", "skipped"): p.append(str(r["status"]))
        elif r["status"] == "ok":
            if not r["valid"]: p.append("rule violation %s" % r["violations"])
            if r["sched_error"]: p.append("schedule() crashed")
            if r["sched_over"]: p.append("schedule() over 30 s")
            if r["replan_failed"] not in (None, "[]"): p.append("replan() failed %s" % r["replan_failed"][:120])
            if r["missed"] not in (None, "[]"): p.append("missed %s" % r["missed"])
            if r["stranded"] not in (None, "[]"): p.append("stranded %s" % r["stranded"])
            if r["router_errors"]: p.append("router errors %d" % r["router_errors"])
            if r["warnings"]: p.append("warnings %d" % r["warnings"])
        if p: errs.append("%d repeat %d: %s" % (r["seed"], r["repeat"], "; ".join(p)))
    print("   errors: %s" % ("none" if not errs else "\n      " + "\n      ".join(errs[:20])))


def compare(name_a, A, rows_a, name_b, B, rows_b):
    seeds = sorted(set(A) & set(B))
    if not seeds:
        return
    ma = {s: st.mean(A[s]) for s in seeds}; mb = {s: st.mean(B[s]) for s in seeds}
    ta, tb = sum(ma.values()), sum(mb.values())
    res = [wtl(ma[s], mb[s]) for s in seeds]
    diffs = {s: 100 * (ma[s] - mb[s]) / mb[s] for s in seeds}
    print("\n--- %s vs %s (%d days)" % (name_a, name_b, len(seeds)))
    print("   total %.0f vs %.0f -> %+.1f%%   win %d / tie %d / loss %d   (per day: median %+.1f%%)" % (
        ta, tb, 100 * (ta - tb) / tb, res.count("W"), res.count("T"), res.count("L"), st.median(diffs.values())))
    # noise: spread of each version's total between its own repeats
    na, nb = repeat_totals(rows_a, set(seeds)), repeat_totals(rows_b, set(seeds))
    sd = [100 * st.pstdev(t) / st.mean(t) for t in (na, nb) if len(t) > 1]
    if sd:
        band = 2 * (sum(x * x for x in sd) ** 0.5)
        gain = 100 * (ta - tb) / tb
        verdict = ("REAL difference" if abs(gain) > band else "within the noise - NOT a proven difference")
        print("   noise: total moves %s between repeats -> band +-%.1f%% -> %s" % (
            " / ".join("%.1f%%" % x for x in sd), band, verdict))
    else:
        print("   noise: unknown (run with --repeat 2 or more to get a verdict)")
    losses = sorted((s for s in seeds if diffs[s] > 10), key=lambda s: -diffs[s])
    if losses:
        print("   losses (>10%%): %s" % ", ".join("%d %+.0f%%" % (s, diffs[s]) for s in losses[:15]) + (" ..." if len(losses) > 15 else ""))
    big = sorted((s for s in seeds if abs(diffs[s]) > 30), key=lambda s: diffs[s])
    if big:
        show = big if len(big) <= 10 else big[:5] + [None] + big[-5:]
        print("   anomalies (>30%%): %d" % len(big))
        for s in show:
            print("      ..." if s is None else "      %d  %s %.0f vs %s %.0f  (%+.0f%%)" % (s, name_a, ma[s], name_b, mb[s], diffs[s]))


def cmd_report(a):
    global ONLY_REPEAT
    ONLY_REPEAT = a.only_repeat
    con, env = db(), env_hash()
    modes = ["static", "dynamic"] if a.mode == "both" else [a.mode]
    vid, h = latest_vid(con, a.tag)
    mk = [m if a.size == "public" else "%s@%s" % (m, a.size) for m in modes]
    seeds = sorted({s for (s,) in con.execute("SELECT DISTINCT seed FROM runs WHERE version_id=? AND env_hash=? AND mode IN (%s)"
                                                % ",".join("?" * len(mk)), [vid, env] + mk)})
    if not seeds:
        raise SystemExit("version %r has no runs with the current teacher files/router (env %s)" % (a.tag, env))
    ensure_lecturer(con, (min(seeds), max(seeds)), modes, a.jobs, a.size)
    lvid, _ = latest_vid(con, "lecturer")
    for mode in [m if a.size == "public" else "%s@%s" % (m, a.size) for m in modes]:
        A, ra = per_day(con, vid, env, mode)
        if not A:
            continue
        print("\n################ %s   (env %s)" % (mode.upper(), env))
        show_version("%s [%s]" % (a.tag, h), A, ra)
        if a.vs:
            vvid, vh = latest_vid(con, a.vs)
            V, rv = per_day(con, vvid, env, mode)
            show_version("%s [%s]" % (a.vs, vh), V, rv)
            compare(a.tag, A, ra, a.vs, V, rv)
        L, rl = per_day(con, lvid, env, mode)
        compare(a.tag, A, ra, "lecturer", L, rl)
        if a.vs:
            compare(a.vs, V, rv, "lecturer", L, rl)


def cmd_run(a):
    con = db()
    modes = ["static", "dynamic"] if a.mode == "both" else [a.mode]
    run_version(con, a.team_file, a.tag, a.seeds, modes, a.rng, a.repeat, a.jobs, a.notes, a.size, a.router)


def cmd_sql(a):
    con = db()
    cur = con.execute(a.query)
    if cur.description:
        print(" | ".join(d[0] for d in cur.description))
        for row in cur.fetchmany(a.limit):
            print(" | ".join("%.1f" % v if isinstance(v, float) else str(v) for v in row))
    con.commit()


def cmd_versions(a):
    con = db()
    for row in con.execute("""SELECT v.version_id, v.tag, v.file_name, v.file_hash, v.git_commit, v.created,
              COUNT(r.run_id), COUNT(DISTINCT r.repeat), GROUP_CONCAT(DISTINCT r.mode), v.notes
              FROM versions v LEFT JOIN runs r USING(version_id) GROUP BY v.version_id ORDER BY v.version_id"""):
        print("#%d %-10s %-18s %s git %s %s  runs %d, repeats %d, modes %s  %s" % tuple(x if x is not None else "-" for x in row))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run a version on the test days and store the results")
    r.add_argument("team_file")
    r.add_argument("--tag", required=True)
    r.add_argument("--seeds", type=int, nargs=2, default=[8001, 8100], metavar=("FIRST", "LAST"))
    r.add_argument("--mode", choices=["static", "dynamic", "both"], default="dynamic")
    r.add_argument("--repeat", type=int, default=1, help="how many times to run each day (noise)")
    r.add_argument("--rng", type=int, default=0, help="random-seed index (the grader uses seed*1000 + this)")
    r.add_argument("--jobs", type=int, default=4)
    r.add_argument("--notes", default=None)
    r.add_argument("--size", choices=["public", "hidden"], default="public", help="hidden = like the grading days")
    r.add_argument("--router", default=None, help="part A router file to drive with (default: our_stage2/team09_router.py)")
    p = sub.add_parser("report", help="compare a version with the lecturer (and with --vs)")
    p.add_argument("tag")
    p.add_argument("--vs", default=None)
    p.add_argument("--mode", choices=["static", "dynamic", "both"], default="dynamic")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--only-repeat", type=int, default=None, help="use only this repeat (e.g. 0)")
    p.add_argument("--size", choices=["public", "hidden"], default="public")
    q = sub.add_parser("sql", help="run any SQL query on the database")
    q.add_argument("query")
    q.add_argument("--limit", type=int, default=200)
    sub.add_parser("versions", help="list the versions in the database")
    a = ap.parse_args()
    {"run": cmd_run, "report": cmd_report, "sql": cmd_sql, "versions": cmd_versions}[a.cmd](a)


if __name__ == "__main__":
    main()
