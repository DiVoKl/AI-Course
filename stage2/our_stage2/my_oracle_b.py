"""
my_oracle_b.py - team 9: oracle for TINY days (2 robots, 5 orders), built from oracle_b_template.py.

    py ../teachers_stage2/grader_b.py team09_scheduler.py --tiny --seeds 1 2 3 4 5 --oracle my_oracle_b.py

What it tries
  - EVERY permutation of the orders, cut at EVERY place into the robots' lists (5! x 6 = 720 splits for 2 robots).
  - For every order, EVERY charging choice: before the pickup no stop / a stop at any charger, and between pickup and
    dropoff no stop / a stop at any charger; every stop charges either TO FULL or JUST ENOUGH (the battery needed to
    finish this order and still reach a charger from the dropoff). These are the same choices our scheduler can make.
  - For each robot list it keeps every choice sequence that is not beaten on all of (battery left, time, cost so far),
    so no choice that is worse for one order but better for the next is lost.
  - The cheapest few plans per split are scored with ctx.simulate(plan).cost (the real cost, with charger queues).

What it assumes
  1. Charging levels: only "full" or "just enough" (no other levels in between).
  2. Inside one robot list the cost is added up order by order without charger queues; queues between the two robots
     are counted only by ctx.simulate on the KEEP cheapest plans of each split.
  3. Every plan must keep the reserve: after a dropoff the robot can always reach a charger (as in the baseline).
It does NOT use the charger margin of our scheduler (an extra safety rule that can only make plans dearer).
It is written without the Evaluator/memo of team09_scheduler.py, so a bug there does not hide here.
"""
import itertools

KEEP = 3                     # cheapest plans per robot list that are combined and simulated


def reserve(ctx, building):
    """Least energy from `building` to a charger (0 at a charger)."""
    if building in ctx.campus.chargers:
        return 0
    best = None
    for c in ctx.campus.chargers:
        leg = ctx.router.route(building, c, ctx.campus.capacity)
        if leg is not None and (best is None or leg.energy < best):
            best = leg.energy
    return best if best is not None else ctx.campus.capacity


def _no_stop_energy(ctx, a, b):
    """Energy from a to b on a full battery if the route needs no charging stop, else None."""
    leg = ctx.router.route(a, b, ctx.campus.capacity)
    if leg is None or any(x and x[0] == "charge" for x in leg.plan):
        return None
    return leg.energy


def _levels(ctx, arrive_battery, need):
    """Charging levels to try at a stop: full, and just enough (when it is between the arrival battery and full)."""
    cap = ctx.campus.capacity
    out = [cap]
    if need is not None and arrive_battery < need < cap:
        out.append(need)
    return out


def choices(ctx, day, now, order):
    """Every way to do `order` from now = (building, battery, time): list of (tasks, state after, score)."""
    S, tc, alpha = day.service_time, ctx.campus.charge_time, day.alpha
    at, bat, t = now
    need = reserve(ctx, order.dropoff)
    # where the robot is before the pickup: (tasks, building, battery, time, work)
    starts = [([], at, bat, t, 0)]
    for c in ctx.campus.chargers:
        to_c = ctx.router.route(at, c, bat)
        if to_c is None:
            continue
        e1, e2 = _no_stop_energy(ctx, c, order.pickup), _no_stop_energy(ctx, order.pickup, order.dropoff)
        enough = None if e1 is None or e2 is None else e1 + e2 + need
        for lvl in _levels(ctx, to_c.end_battery, enough):
            secs = to_c.time + (lvl - to_c.end_battery) * tc
            starts.append(([("charge", c, lvl)], c, lvl, t + secs, secs))
    out = []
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
            if to_c is None:
                continue
            e3 = _no_stop_energy(ctx, c, order.dropoff)
            for lvl in _levels(ctx, to_c.end_battery, None if e3 is None else e3 + need):
                to_d = ctx.router.route(c, order.dropoff, lvl)
                if to_d is not None and to_d.end_battery >= need:
                    secs = to_c.time + (lvl - to_c.end_battery) * tc + to_d.time
                    ways.append((("deliver", order.id, c, lvl), secs, to_d.end_battery))
        for task, secs, end_battery in ways:
            t_drop = t_pick + secs + S
            work = work0 + leg1.time + secs + 2 * S
            score = order.weight * max(0, t_drop - order.deadline) + alpha * work
            out.append((before + [task], (order.dropoff, end_battery, t_drop), score))
    return out


def robot_plans(ctx, day, start, orders):
    """Cheapest KEEP task lists for one robot doing `orders` in this order; [] if impossible.
    A partial plan is dropped only if another one has at least the battery, at most the time and at most the cost."""
    front = [((), start, 0.0)]                       # (tasks, state, cost)
    for o in orders:
        nxt = []
        for tasks, now, cost in front:
            for t2, after, score in choices(ctx, day, now, o):
                nxt.append((tasks + tuple(t2), after, cost + score))
        nxt.sort(key=lambda x: (x[2], x[1][2], -x[1][1]))
        front = []
        for cand in nxt:
            _, (_, b, t), c = cand
            if not any(f[1][1] >= b and f[1][2] <= t and f[2] <= c for f in front):
                front.append(cand)
        if not front:
            return []
    front.sort(key=lambda x: x[2])
    return [list(f[0]) for f in front[:KEEP]]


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
    memo = {}
    best = None
    for perm in itertools.permutations(orders):
        for pieces in splits(perm, len(robots)):
            per_robot = []
            for r, piece in zip(robots, pieces):
                key = (r.id, tuple(o.id for o in piece))
                if key not in memo:
                    memo[key] = robot_plans(ctx, day, (r.start, r.battery, 0), piece) if piece else [[]]
                per_robot.append(memo[key])
            if any(not p for p in per_robot):
                continue                              # some list cannot be done at all
            for combo in itertools.product(*per_robot):
                cost = ctx.simulate({r.id: tasks for r, tasks in zip(robots, combo)}).cost
                if best is None or cost < best:
                    best = cost
    return best
