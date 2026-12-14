"""Ours vs lecturer baseline on given seeds, static+dynamic. 4 jobs at a time (2 seeds x 2 solutions). Appends results.jsonl."""
import sys, os, json, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, "..", "..", "teachers_stage2"))
O = os.path.abspath(os.path.join(HERE, "..", "..", "our_stage2"))
sys.path.insert(0, T); os.chdir(T)
import grader_b, fleet, validate_b
SOL = {"ours": os.path.join(O, "team09_b.py"), "lecturer": os.path.join(T, "baseline_b.py")}
ROUTER = os.path.join(O, "team09.py")

def job(sol, seed, mode):
    t0 = time.time()
    try:
        day = fleet.make_day(seed, "public", mode, None)
    except fleet.DayError as ex:
        return {"sol": sol, "seed": seed, "mode": mode, "status": "skipped", "error": str(ex)}
    r = grader_b.run_once(SOL[sol], ROUTER, seed, "public", mode, None, rng_seed=seed * 1000, events=len(day.events))
    out = {"sol": sol, "seed": seed, "mode": mode, "status": r.get("status"), "error": r.get("error"), "wall": round(time.time() - t0, 1)}
    if r.get("status") == "ok":
        chk = validate_b.check(day, {int(a): b for a, b in r["logs"].items()})
        rp = r.get("replans") or []
        out.update(cost=chk["cost"], sim_cost=r["cost"], check_ok=chk["ok"], violations=chk["violations"][:3],
                   late=len(r["late"]), missed=r["missed"], stranded=r["stranded"], queue=r["queue_wait"],
                   sched=r["schedule_secs"], sched_err=r["schedule_error"], sched_over=r["schedule_over"],
                   replans=len(rp), max_replan=max([x["secs"] for x in rp] or [0]),
                   replan_bad=[(x["time"], x["kind"], (x["error"] or "OVER")[-200:]) for x in rp if x["error"] or x["over"]],
                   router_err=r["router"]["errors"], no_route=r["router"]["no_route"], warnings=r["warnings"][:3],
                   n_warn=len(r["warnings"]), lateness=r["lateness"], work=r["work"], orders=len(day.orders), robots=len(day.robots))
    return out

seeds = [int(x) for x in sys.argv[1:]] if __name__ == "__main__" else []
for i in range(0, len(seeds), 2):
    pair = seeds[i:i + 2]
    jobs = [(s, m, sol) for s in pair for m in ("static", "dynamic") for sol in ("ours", "lecturer")]
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda a: job(a[2], a[0], a[1]), jobs))
    with open(os.path.join(HERE, "results.jsonl"), "a") as f:
        for x in res: f.write(json.dumps(x, default=str) + "\n")
    for s in pair:
        line = ["seed %d" % s]
        for m in ("static", "dynamic"):
            o = next(x for x in res if x["seed"] == s and x["mode"] == m and x["sol"] == "ours")
            b = next(x for x in res if x["seed"] == s and x["mode"] == m and x["sol"] == "lecturer")
            f = lambda x: ("%.0f" % x["cost"] + ("" if x.get("check_ok") else "!INVALID") + (" M%d" % len(x["missed"]) if x.get("missed") else "") + (" S" if x.get("stranded") else "")) if x["status"] == "ok" else x["status"]
            line.append("%s ours %s | lect %s" % (m, f(o), f(b)))
        print(" ; ".join(line), flush=True)
