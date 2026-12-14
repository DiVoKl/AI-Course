"""One-time import of the results produced before bench.py had a database (14.12)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench
H = bench.HERE; S2 = bench.STAGE2
con, env = bench.db(), bench.env_hash()

def from_bench(x):  # bench.jsonl format (first bench version)
    y = dict(x)
    for k in ("violations", "missed", "stranded", "replan_failed"):
        y[k] = json.dumps(x.get(k)) if not isinstance(x.get(k), str) else x.get(k)
    y["n_replans"] = x.get("replans"); y["replans"] = None; y["valid"] = int(bool(x.get("valid")))
    y["sched_over"] = int(bool(x.get("sched_over")))
    return y

def from_pair(x):  # compare_8001_8100 / upgrade format
    return {"seed": x["seed"], "mode": x["mode"], "rng": 0, "status": x["status"], "error": x.get("error"),
            "cost": x.get("cost"), "valid": int(bool(x.get("check_ok"))), "violations": json.dumps(x.get("violations")),
            "late_orders": x.get("late"), "lateness": x.get("lateness"), "work": x.get("work"), "queue": x.get("queue"),
            "sched": x.get("sched"), "sched_error": x.get("sched_err"), "sched_over": int(bool(x.get("sched_over"))),
            "n_replans": x.get("replans"), "max_replan": x.get("max_replan"), "replan_failed": json.dumps(x.get("replan_bad") or []),
            "missed": json.dumps(x.get("missed") or []), "stranded": json.dumps(x.get("stranded") or []),
            "router_errors": x.get("router_err"), "warnings": x.get("n_warn"), "wall": x.get("wall")}

def imp(path, tag, code, conv, sol=None, notes=None):
    vid = bench.version_id(con, tag, code, notes)
    n = 0
    for l in open(path):
        x = json.loads(l)
        if sol and x.get("sol") != sol:
            continue
        bench.store(con, vid, env, conv(x), 0, source="import:" + os.path.basename(path)); n += 1
    print("imported %3d runs as %-8s from %s" % (n, tag, os.path.relpath(path, S2)))

imp(os.path.join(H, "runs", "lecturer.jsonl"), "lecturer", bench.LECTURER, from_bench, notes="baseline_b.py (lecturer)")
imp(os.path.join(S2, "check", "compare_8001_8100", "results.jsonl"), "lecturer", bench.LECTURER, from_pair, sol="lecturer",
    notes="baseline_b.py (lecturer)")
imp(os.path.join(S2, "check", "compare_8001_8100", "results.jsonl"), "old", os.path.join(H, "team09_b_before_static_upgrade.py"),
    from_pair, sol="ours", notes="team09_b.py before the static upgrade (commit 00fde7e)")
imp(os.path.join(S2, "check", "upgrade", "results_v3b_100.jsonl"), "v3b", os.path.join(S2, "check", "upgrade", "team09_b_v3b.py"),
    from_pair, notes="test copy: no-margin variant on both modes")
imp(os.path.join(H, "runs", "current_a.jsonl"), "current", os.path.join(S2, "our_stage2", "team09_b.py"), from_bench,
    notes="team09_b.py with the static upgrade")
