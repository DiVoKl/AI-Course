"""
my_oracle_b.py - team 9: exact oracle for TINY days (2 robots, 5 orders), built from oracle_b_template.py.

    py ../teachers_stage2/grader_b.py team09_b.py --tiny --seeds 1 2 3 4 5 --oracle my_oracle_b.py

What it tries: EVERY permutation of the known orders, cut at EVERY place into robot 1's list and robot 2's list
(for more robots: every way to cut the permutation into len(robots) consecutive pieces). 5 orders, 2 robots ->
5! * 6 = 720 plans. Each plan is costed with ctx.simulate(plan).cost (the real cost, incl. charger queues).

Assumption (one fixed charging rule = the template's): for every order, the tasks are chosen by try_order() below - a
plain copy of the template's try_order: either go straight, or charge to FULL first, or charge to FULL between pickup
and dropoff, whichever has the smallest weighted lateness + alpha * work FOR THAT ORDER ALONE (a greedy choice).
So the oracle is exact over assignments and orders, NOT over charging: it never tries a charging choice that is worse
for one order but better for the orders after it.
Our scheduler uses the same options, except that CHARGER_MARGIN removes charging stops that arrive with too little
battery to reach a second charger (when another option exists). That forces other charging choices, which can be
cheaper overall: on tiny day 1 our scheduler BEATS the oracle (351.80 vs 353.65) for exactly this reason
(measurements/step5/tiny_explain.txt). With CHARGER_MARGIN = False it equals the oracle on 9 of 10 tiny days.
It is deliberately written without the Evaluator/memo of team09_b.py, so a bug there does not hide here.
"""
import itertools


def reserve(ctx, building):
    if building in ctx.campus.chargers:
        return 0
    best = None
    for c in ctx.campus.chargers:
        leg = ctx.router.route(building, c, ctx.campus.capacity)
        if leg is not None and (best is None or leg.energy < best):
            best = leg.energy
    return best if best is not None else ctx.campus.capacity


def try_order(ctx, day, robot_now, order):
    """Copy of the template's try_order: (tasks, robot state after) or None."""
    S = day.service_time
    cap, tc = ctx.campus.capacity, ctx.campus.charge_time
    at, bat, t = robot_now
    need = reserve(ctx, order.dropoff)
    starts = [([], at, bat, t, 0)]
    for c in ctx.campus.chargers:
        to_c = ctx.router.route(at, c, bat)
        if to_c is not None:
            secs = to_c.time + (cap - to_c.end_battery) * tc
            starts.append(([("charge", c, cap)], c, cap, t + secs, secs))
    best = None
    for before, a, b, t0, work0 in starts:
        leg1 = ctx.router.route(a, order.pickup, b)
        if leg1 is None:
            continue
        t_pick = max(t0 + leg1.time, order.release) + S
        ways = []
        leg2 = ctx.router.route(order.pickup, order.dropoff, leg1.end_battery)
        if leg2 is not None and leg2.end_battery >= need:
            ways.append((("deliver", order.id), leg2.time, leg2.end_battery))
        for c in ctx.campus.chargers:
            to_c = ctx.router.route(order.pickup, c, leg1.end_battery)
            to_d = ctx.router.route(c, order.dropoff, cap)
            if to_c is not None and to_d is not None and to_d.end_battery >= need:
                secs = to_c.time + (cap - to_c.end_battery) * tc + to_d.time
                ways.append((("deliver", order.id, c, cap), secs, to_d.end_battery))
        for task, secs, end_battery in ways:
            t_drop = t_pick + secs + S
            work = work0 + leg1.time + secs + 2 * S
            score = order.weight * max(0, t_drop - order.deadline) + day.alpha * work
            if best is None or score < best[0]:
                best = (score, before + [task], (order.dropoff, end_battery, t_drop))
    return None if best is None else (best[1], best[2])


def plan_for(ctx, day, robots, lists):
    """Turn {robot id: [order, ...]} into task lists; an order try_order cannot place is left out (missed)."""
    plan = {}
    for r in robots:
        now, tasks = (r.start, r.battery, 0), []
        for o in lists[r.id]:
            res = try_order(ctx, day, now, o)
            if res is None:
                continue
            tasks += res[0]
            now = res[1]
        plan[r.id] = tasks
    return plan


def splits(seq, k):
    """Every way to cut seq into k consecutive (possibly empty) pieces."""
    if k == 1:
        yield [list(seq)]
        return
    for i in range(len(seq) + 1):
        for rest in splits(seq[i:], k - 1):
            yield [list(seq[:i])] + rest


def oracle(day, ctx):
    robots = list(day.robots)
    orders = [o for o in day.orders if o.known_at == 0]
    best = None
    for perm in itertools.permutations(orders):
        for pieces in splits(perm, len(robots)):
            lists = {r.id: p for r, p in zip(robots, pieces)}
            cost = ctx.simulate(plan_for(ctx, day, robots, lists)).cost
            if best is None or cost < best:
                best = cost
    return best
