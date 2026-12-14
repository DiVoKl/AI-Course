"""proto_b.py - quick prototype used only to ground the predictions (NOT the final solution).

State: for every robot, an ordered list of order ids. Charging is not part of the state: it is derived by
try_order() from the template while decoding the list (charge first / charge on the way / no charge).
Neighbours: relocate one order (to any robot, any position) or swap two orders.
Evaluation: fast estimate = sum of weighted lateness + alpha * work from the decoded legs (ignores charger queues);
the final plan is checked with ctx.simulate and compared with the greedy plan, and the better one is returned.
Search: simulated annealing until ctx.time_left() is low. replan(): same search, 3.5 s budget.
"""
import math
from team09_b import try_order, greedy, known_orders, PART_A_FILE, CONTRACT  # noqa: F401

PART_A_FILE = "team09.py"
CONTRACT = {"improve": 0.25}
INF = float("inf")


def decode(ctx, day, robots_now, seqs, orders):
    plan, score = {}, 0.0
    for rid, seq in seqs.items():
        now, tasks = robots_now[rid], []
        for oid in seq:
            o = orders[oid]
            r = try_order(ctx, day, now, o)
            if r is None:
                return None, INF
            t, after, t_drop, work = r
            tasks += t
            score += o.weight * max(0, t_drop - o.deadline) + day.alpha * work
            now = after
        plan[rid] = tasks
    return plan, score


def seqs_from_plan(plan):
    return {rid: [t[1] for t in tasks if t[0] == "deliver"] for rid, tasks in plan.items()}


def anneal(ctx, day, robots_now, orders, start_plan, stop_at_left, log_name=None):
    rng = ctx.rng
    seqs = seqs_from_plan(start_plan)
    for rid in robots_now:
        seqs.setdefault(rid, [])
    _, cur = decode(ctx, day, robots_now, seqs, orders)
    best_seqs, best = {k: v[:] for k, v in seqs.items()}, cur
    rids = list(robots_now)
    T0 = max(1.0, cur * 0.02)
    it = 0
    t_start = ctx.time_left()
    while ctx.time_left() > stop_at_left:
        it += 1
        frac = 1 - (ctx.time_left() - stop_at_left) / max(1e-9, t_start - stop_at_left)
        T = T0 * (1 - frac) + 1e-3
        new = {k: v[:] for k, v in seqs.items()}
        if rng.random() < 0.6:
            src = rng.choice([r for r in rids if new[r]] or rids)
            if not new[src]:
                continue
            o = new[src].pop(rng.randrange(len(new[src])))
            dst = rng.choice(rids)
            new[dst].insert(rng.randrange(len(new[dst]) + 1), o)
        else:
            a, b = rng.choice(rids), rng.choice(rids)
            if not new[a] or not new[b]:
                continue
            i, j = rng.randrange(len(new[a])), rng.randrange(len(new[b]))
            new[a][i], new[b][j] = new[b][j], new[a][i]
        _, sc = decode(ctx, day, robots_now, new, orders)
        if sc < cur or rng.random() < math.exp(-(sc - cur) / T):
            seqs, cur = new, sc
            if cur < best:
                best_seqs, best = {k: v[:] for k, v in seqs.items()}, cur
                if log_name:
                    ctx.log.point(log_name, it, best)
    plan, _ = decode(ctx, day, robots_now, best_seqs, orders)
    return plan, it


def schedule(day, ctx):
    robots_now = {r.id: (r.start, r.battery, 0) for r in day.robots}
    ks = known_orders(day)
    orders = {o.id: o for o in ks}
    g = greedy(ctx, day, robots_now, ks)
    plan, it = anneal(ctx, day, robots_now, orders, g, stop_at_left=6.0, log_name="best estimate")
    a, b = ctx.simulate(g), ctx.simulate(plan)
    print("PROTO it=%d greedy=%.0f search=%.0f" % (it, a.cost, b.cost))
    return plan if b.cost < a.cost else g


def replan(state, event, ctx):
    day = ctx.day
    robots_now = {r.id: (r.free_building, r.free_battery, r.free_at)
                  for r in state.robots if not r.stranded and r.free_at is not None}
    pending = [state.orders[oid] for oid in state.pending]
    orders = {o.id: o for o in pending}
    g = greedy(ctx, day, robots_now, pending)
    plan, _ = anneal(ctx, day, robots_now, orders, g, stop_at_left=1.2)
    try:
        a, b = ctx.simulate(g, state), ctx.simulate(plan, state)
        return plan if b.cost < a.cost else g
    except Exception:
        return plan
