#!/usr/bin/env python3
"""diag_day.py - diagnosis tool (test code, NOT part of the submission; it may use the course internals).

Rebuilds one static day exactly like grader_b.py does, runs team09_scheduler.schedule() on it and compares,
order by order, our fast estimate (Evaluator: no charger queues) with what the simulator really does.

  python tools/diag_day.py --size hidden --seed 3                    # rng seed 3000 = the grader's run 0
  python tools/diag_day.py --size hidden --seed 3 --rng 3001 3002    # other runs
  python tools/diag_day.py --size hidden --seed 3 --budget 3         # 3x the iterations, 90 s instead of 30 s
"""
import argparse, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
OURS = os.path.dirname(HERE)
TEACH = os.path.join(os.path.dirname(OURS), "teachers_stage2")
sys.path[:0] = [TEACH, OURS]
import fleet, engine, campus  # noqa: E402
import team09_router, team09_scheduler  # noqa: E402


def run(size, seed, rng_seed, budget):
    day = fleet.make_day(seed, size, "static")
    dref = [day.data]
    R = engine.Router(dref, team09_router.solve, day.router_budget)
    ctx = engine.Context(day, R, random.Random(rng_seed), engine.Log(), dref)
    team09_scheduler.SCHEDULE_ITERS_PER_ORDER = int(6000 * budget)
    ctx._deadline = time.process_time() + 30.0 * budget
    t0 = time.process_time()
    plan = team09_scheduler.schedule(ctx.day, ctx)
    secs = time.process_time() - t0
    res = ctx.simulate(plan)

    # our estimate for the same plan
    ev = team09_scheduler.Evaluator(ctx, ctx.day)
    orders = {o.id: o for o in ctx.day.orders}
    est = {}
    est_late = est_work = 0.0
    seqs = team09_scheduler._PREV["seqs"]
    for r in day.robots:
        now = (r.start, r.battery, 0)
        for oid in seqs.get(r.id, []):
            tasks, now, score = ev.best(now, orders[oid])[:3]
            t_drop = now[2]
            est[oid] = (r.id, t_drop, tasks)
            late = orders[oid].weight * max(0, t_drop - orders[oid].deadline)
            est_late += late
            est_work += score - late
    print("\n=== %s day %s, rng %s, budget x%s: schedule() %.1f s CPU" % (size, seed, rng_seed, budget, secs))
    print("estimate : cost %8.1f = lateness %7.0f + work and later charging %6.0f" % (est_late + est_work, est_late, est_work))
    print("simulated: cost %8.1f = lateness %7.0f + 0.05*work %6.0f   charger queues %d s, late %d, missed %d, stranded %d"
          % (res.cost, res.lateness, res.work, res.queue_wait, len(res.late), len(res.missed), len(res.stranded)))
    print("robot order lists:", {k: v for k, v in seqs.items()})
    # where does the work go? (re-run the simulator ourselves to see each robot's action log)
    starts = [(r.id, r.start, r.battery, 0, 0) for r in day.robots]
    sim = engine.Sim(day, R, plan, starts, data_ref=dref, alpha=day.alpha, service=day.service_time,
                     missed_penalty=day.missed_penalty)
    sim.run()
    tot = {"move": 0, "charge": 0, "pickup": 0, "dropoff": 0}
    for r in day.robots:
        rr = sim.robots[r.id]
        by = {"move": 0, "charge": 0, "pickup": 0, "dropoff": 0}
        for kind, t0, t1, a, b in rr.log:
            by[kind] += t1 - t0
        for k in tot:
            tot[k] += by[k]
        print("  robot %d: start battery %2d, end battery %2d | drive %5d s, charge %5d s (%d units), service %4d s"
              % (r.id, r.battery, rr.bat, by["move"], by["charge"], by["charge"] // ctx.campus.charge_time,
                 by["pickup"] + by["dropoff"]))
    left = sum(sim.robots[r.id].bat for r in day.robots)
    print("  ALL    : drive %d s, charge %d s, service %d s | battery left at the end: %d units = %d s of charging"
          % (tot["move"], tot["charge"], tot["pickup"] + tot["dropoff"], left, left * ctx.campus.charge_time))
    print(" order robot  w  deadline  est_drop  sim_drop  sim-est   est_late*w  sim_late*w   charging tasks")
    for oid in sorted(est, key=lambda o: (est[o][0], est[o][1])):
        rid, t_est, tasks = est[oid]
        o = orders[oid]
        t_sim = res.delivered.get(oid)
        el = o.weight * max(0, t_est - o.deadline)
        sl = o.weight * max(0, t_sim - o.deadline) if t_sim is not None else float("nan")
        ch = [t for t in tasks if t[0] == "charge" or len(t) == 4]
        flag = "  <== " if abs((t_sim or 0) - t_est) > 120 else ""
        print(" %5d %5d %2d %9d %9.0f %9s %8s %11.0f %11.0f   %s%s" % (
            oid, rid, o.weight, o.deadline, t_est, "%d" % t_sim if t_sim else "-",
            "%+d" % (t_sim - t_est) if t_sim else "-", el, sl, ch, flag))
    return res.cost


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="hidden")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--rng", type=int, nargs="+", default=None)
    ap.add_argument("--budget", type=float, default=1.0)
    a = ap.parse_args()
    for rs in (a.rng or [a.seed * 1000]):
        run(a.size, a.seed, rs, a.budget)
