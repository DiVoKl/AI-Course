"""
faulty_scheduler_fixed.py - team 09: faulty_scheduler.py with the bug in reserve() fixed (see BUG_HUNT.md).
(original text below)
faulty_scheduler.py - the baseline scheduler WITH ONE HIDDEN BUG, for the bug-hunt exercise.

On many days it works perfectly. On some days something goes badly wrong.
  1. Find a day where it fails, by TESTING (different seeds, sizes, --show to watch it).
  2. Describe the symptom exactly (what happens, to which robot, when, where).
  3. Only then find the bug in the code, explain WHY it causes the symptom, and fix it.
Run it with YOUR router:   py grader_b.py faulty_scheduler.py --router team07.py --seeds 1 2 3 --show

(The rest of this text is the same as in team_b_template.py.)

You must provide:
  PART_A_FILE           - the file name of YOUR part A solution (it must be in the same folder).
                          The robots drive with its solve(). Improving it is allowed (and often useful).
  CONTRACT              - your promise about quality on the hidden (static) days, see the document:
                          {"improve": 0.25}, {"improve": 0.5}, {"improve": 0.75} or {"improve": 0.9}
                          = how much of the way from the baseline (this file as it is) to the best known
                            cost you promise to get. The baseline itself gets 0.
  schedule(day, ctx)    - at the start of the day: which robot does which order, in which order.
  replan(state, event, ctx) - when something happens during the day: the new task lists.

A plan is a dict  {robot id: [task, task, ...]}  where a task is
  ("deliver", order_id)                 drive to the pickup, take the parcel, drive to the dropoff, leave it
  ("deliver", order_id, charger, level) the same, but on the way from pickup to dropoff stop at `charger`
                                        and charge until the battery has `level` units
  ("charge", charger_building, level)   drive to that charger and charge until the battery has `level` units
Orders you leave out are not delivered (that costs a lot). Each order may appear only once.

What you get (details in the document):
  day.robots  -> [Robot(id, start, battery)]
  day.orders  -> [Order(id, pickup, dropoff, release, deadline, weight, known_at)]
                 (in dynamic days, only orders with known_at == 0 are known at the start - see known_orders())
  ctx.router.route(a, b, battery) -> Leg(time, energy, end_battery, plan) or None   (YOUR part A solver, cached)
  ctx.simulate(plan, state=None)  -> SimResult with .cost, .late, .missed, .stranded, .delivered ...
  ctx.campus  -> nodes, pos, chargers, capacity, speed_max, charge_time, min_energy_per_meter
  ctx.rng     -> random.Random (seeded)     ctx.time_left() -> seconds left     ctx.log -> charts in the viewer
"""

import math

PART_A_FILE = None                 # run with --router your_part_a_file.py
CONTRACT = {"improve": 0.0}


# ---------------------------------------------------------------------------------- helpers
def known_orders(day):
    """Orders known at the start of the day."""
    return [o for o in day.orders if o.known_at == 0]


def reserve(ctx, building):
    """Battery needed to get from `building` to the nearest charger (so a robot never gets stuck there)."""
    if building in ctx.campus.chargers:
        return 0
    # BUG FIX (team 09): the straight-line estimate ceil(distance * min_energy_per_meter) is a LOWER bound on the
    # energy (roads are longer than the straight line, uphill costs 1.5x, each road is rounded up). A reserve must
    # never be too small, so ask the router for the real energy to the nearest charger (as the baseline does).
    best = None
    for c in ctx.campus.chargers:
        leg = ctx.router.route(building, c, ctx.campus.capacity)
        if leg is not None and (best is None or leg.energy < best):
            best = leg.energy
    return best if best is not None else ctx.campus.capacity


def try_order(ctx, day, robot_now, order):
    """If a robot that is at robot_now = (building, battery, time) takes `order` next, what is the best way?
    Tries: (charge first or not) x (go straight to the dropoff, or stop at a charger on the way).
    Returns (tasks, robot_after, delivery_time, work_seconds), or None if no way is safe."""
    S = day.service_time
    cap, tc = ctx.campus.capacity, ctx.campus.charge_time
    at, bat, t = robot_now
    need = reserve(ctx, order.dropoff)          # battery we must still have at the dropoff

    # 1. how the robot can start: as it is, or after filling up at some charger
    starts = [([], at, bat, t, 0)]               # (tasks before, building, battery, time, work so far)
    for c in ctx.campus.chargers:
        to_c = ctx.router.route(at, c, bat)
        if to_c is not None:
            secs = to_c.time + (cap - to_c.end_battery) * tc
            starts.append(([("charge", c, cap)], c, cap, t + secs, secs))

    best = None
    for before, a, b, t0, work0 in starts:
        leg1 = ctx.router.route(a, order.pickup, b)           # 2. drive to the pickup
        if leg1 is None:
            continue
        t_pick = max(t0 + leg1.time, order.release) + S
        ways = []                                             # 3. pickup -> dropoff: straight, or via a charger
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
                best = (score, before + [task], (order.dropoff, end_battery, t_drop), t_drop, work)
    return None if best is None else best[1:]


def greedy(ctx, day, robots_now, orders):
    """robots_now: {robot id: (building, battery, time when free)}. Orders by deadline; each goes to the robot
    that would deliver it with the smallest cost (weighted lateness + alpha * work)."""
    plan = {rid: [] for rid in robots_now}
    now = dict(robots_now)
    for o in sorted(orders, key=lambda o: o.deadline):
        best = None
        for rid in now:
            r = try_order(ctx, day, now[rid], o)
            if r is None:
                continue
            tasks, after, t_drop, work = r
            score = o.weight * max(0, t_drop - o.deadline) + day.alpha * work
            if best is None or score < best[0]:
                best = (score, rid, tasks, after)
        if best is not None:
            _, rid, tasks, after = best
            plan[rid] += tasks
            now[rid] = after
    return plan


# ---------------------------------------------------------------------------------- the two functions you submit
def schedule(day, ctx):
    robots_now = {r.id: (r.start, r.battery, 0) for r in day.robots}
    plan = greedy(ctx, day, robots_now, known_orders(day))
    result = ctx.simulate(plan)                       # check the plan in the simulator before returning it
    ctx.log.note("greedy plan: " + result.summary())
    return plan


def replan(state, event, ctx):
    """Called when something happens (event["kind"] is e.g. "new_orders" or "robot_down").
    The baseline simply plans all pending orders again, from where each robot will be free."""
    day = ctx.day
    robots_now = {}
    for r in state.robots:
        if r.stranded or r.free_at is None:
            continue
        robots_now[r.id] = (r.free_building, r.free_battery, r.free_at)
    pending = [state.orders[oid] for oid in state.pending]
    return greedy(ctx, day, robots_now, pending)
