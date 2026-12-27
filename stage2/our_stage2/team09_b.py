"""
team09_b.py - team 9, part B: the fleet scheduler. The robots drive with team09.py (our part A router).

schedule() plans the day at its start; replan() plans the remaining orders again after every event.

HOW IT WORKS
  What we search     for every robot an ordered list of orders. Charging stops are not searched: for each order the
                     cheapest way to charge is worked out when a list is scored (Evaluator).
  Score of a plan    an estimate of the real cost: weighted lateness + alpha * work, plus the lateness caused by robots
                     waiting for each other at chargers (queue_cost). On dynamic days also two terms that keep robots
                     free for orders that arrive later: a price for waiting at a pickup, and a price for being busy.
                     With 3 or more robots also a small price for every order that still waits (waiting_cost), so
                     that fast orders are done first and little is left open when a new order arrives.
  Search             simulated annealing (anneal) with several restarts. A move changes at most two lists, so only the
                     changed ends of those lists are scored again.
  Final choice       every list found is turned into plans with three charging styles, and ctx.simulate - the real cost,
                     with charger queues - picks the best one (search).
  replan()           starts from two plans: a new greedy one, and the previous plan with the new orders added.

CHARGING AND SAFETY
  - A robot may end at a dropoff only with enough battery to reach a charger (reserve).
  - It should arrive at a charger with enough battery to reach a second one, in case the first is gone (reserve2).
  - A stop charges to full, or only as much as the order needs.
  - schedule() and replan() never raise: on an error they return the greedy plan.

TIME: the search stops 5 s before the limit of schedule() and 2 s before the limit of replan(). The annealing cools down
with the larger of "iterations done" and "time used", so it also finishes properly on a slow computer.

Why each part is there, and what it gained: the design document and the bug-hunt report, part 2.
"""
import heapq
import math

PART_A_FILE = "team09.py"
PROMISE = 0.9                       # share of the way from the baseline to the best known cost (hidden static days)
CONTRACT = {"improve": PROMISE}

INF = float("inf")

# ---- search budget
SCHEDULE_ITERS_PER_ORDER = 6000     # annealing steps in schedule(): this * number of orders, shared by the restarts
SCHEDULE_RESTARTS = 4
SCHEDULE_MIN_LEFT = 5.0             # stop searching when fewer seconds are left (limit 30 s)
REPLAN_ITERS_PER_ORDER = 2250
REPLAN_RESTARTS = 3
REPLAN_MIN_LEFT = 2.0               # the same for replan() (limit 5 s)
WARM_START_EXTRA = 1.0              # replan's warm start gives up when fewer than REPLAN_MIN_LEFT + this seconds are left
FINAL_MIN_LEFT = 0.5                # the final choice simulates no more plans when fewer seconds are left

# ---- annealing
START_TEMP_SHARE = 0.02             # start temperature = this share of the start plan's score ...
MIN_START_TEMP = 1.0                # ... but at least this
END_TEMP = 1e-3                     # temperature at the end of a run
CLOCK_CHECK_EVERY = 64              # read the clock every this many steps (a power of 2)
# move mix (cumulative shares of a random number): relocate one order / swap two / 2-opt / the rest: or-opt
MOVE_RELOCATE_UNTIL = 0.45
MOVE_SWAP_UNTIL = 0.75
MOVE_2OPT_UNTIL = 0.87
BLOCK_SIZES = (2, 3)                # or-opt moves a block of this many orders

# ---- settings, each chosen by measuring
# Dynamic days only: cost per second a robot would wait at a pickup for the release. Waiting is free on paper,
# but a robot that waits is locked into that task (replan cannot change a robot's current task), so it cannot
# take an urgent order that arrives meanwhile. The penalty makes the search prefer plans that keep robots free.
WAIT_PENALTY = 0.05                 # tuned on 100 dynamic days
# Charger margin: when our plan sends a robot to a charger, it must ARRIVE with enough battery to reach another
# charger too. If that charger disappears (world_change), the router can still find a way out instead of the robot
# being stranded there. Options that break the margin are used only when no option keeps it (missing an order
# costs 7200 x weight; a charger disappearing is rare).
CHARGER_MARGIN = True
# Cross-exchange: share of the annealing moves that swap the ends of two robots' lists. Static days only: on dynamic days
# it made the plans worse.
CROSS_P = 0.1
# Dynamic days only: average weighted lateness of an order that arrives while no robot is free (measured on 100 days).
AVAIL_LATE = 680.0

# Fast orders first (plan D17v6), dynamic days only, while new orders can still arrive: every order pays a little for the
# time until it is delivered. A late second costs 1, so urgent orders still go before fast ones. The second price keeps an
# order from being pushed back until it is late. Measured on 200 public days: -5%; with 2 robots it did harm, so it is off.
WAITING_PRICE = 0.02                # per second until the delivery and weight
SOON = 3                            # only the next orders of a robot count one by one: replan() changes the later ones
LAST_SECONDS = 600                  # from this long before its deadline an order also pays ...
LAST_PRICE = 0.1                    # ... this per second and weight
FAST_FIRST_ROBOTS = 3               # only with at least this many robots (stranded ones do not count)

# ---- memory kept between calls
_PREV = {"seqs": None}                   # the last plan's order lists: the warm start of the next replan()
_REUSE = {"campus": None, "legs": {}}    # routes without a charging stop, by (from, to): reused for a lower battery


# ----------------------------------------------------------------------------------------------------- robots and orders
def known_orders(day):
    """The orders known at the start of the day (all of them on a static day)."""
    return [o for o in day.orders if o.known_at == 0]


def _start_robots(day):
    """Every robot's state at the start of the day: (building, battery, time)."""
    return {r.id: (r.start, r.battery, 0) for r in day.robots}


def _free_robots(state):
    """Robots we can plan for, at the moment they will be free: not stranded; free_* already include down_until."""
    return {r.id: (r.free_building, r.free_battery, r.free_at)
            for r in state.robots if not r.stranded and r.free_at is not None}


# ---------------------------------------------------------------------------------------------------------------- routes
def _has_charge_stop(leg):
    """True if the router's plan for this leg charges on the way."""
    return any(x and x[0] == "charge" for x in leg.plan)


def _route(ctx, a, b, battery):
    """ctx.router.route, but a route already computed with a HIGHER battery is reused when it has
    no charging stop and its energy fits the battery: it is then also the fastest route for this battery (every route
    possible with less battery is possible with more). Exact; saves router runs. Reset when the campus changes."""
    camp = ctx.campus
    if _REUSE["campus"] is not camp:
        _REUSE["campus"] = camp
        _REUSE["legs"] = {}
    battery = int(battery)
    kept = _REUSE["legs"].get((a, b))
    if kept:
        for bat, leg in kept:
            if bat >= battery and leg.energy <= battery:
                return leg._replace(end_battery=battery - leg.energy)
    leg = ctx.router.route(a, b, battery)
    if leg is not None and not _has_charge_stop(leg):
        _REUSE["legs"].setdefault((a, b), []).append((battery, leg))
    return leg


# ----------------------------------------------------------------- one order: the best way to do it (route and charging)
class Evaluator:
    """Finds the best way for a robot to do one order: route and charging. Remembers the options it has worked out."""

    def __init__(self, ctx, day, margin=None):
        self.ctx, self.day = ctx, day
        self.margin = CHARGER_MARGIN if margin is None else margin
        self.cap = ctx.campus.capacity
        self.tc = ctx.campus.charge_time
        self.chargers = list(ctx.campus.chargers)
        self.S = day.service_time
        self.alpha = day.alpha
        self.dynamic = getattr(day, "mode", "static") == "dynamic"
        self.wait_pen = WAIT_PENALTY if self.dynamic else 0.0
        self.cross_p = 0.0 if self.dynamic else CROSS_P
        self.avail_on, self.now, self.W, self.lam = False, 0, 0, 0.0          # see set_avail
        self._reserve = {}
        self._reserve2 = {}
        self._blocked = {}
        self._opts = {}
        self.eager = False                                  # True = do not count the charging left for later
        self.fast_first = False                             # True = every waiting order has a price (waiting_cost)

    def set_avail(self, known, now, robots):
        """Dynamic days: the price for keeping a robot busy. While new orders can still arrive (until W, the last release
        we know), a robot that is busy for D more seconds misses one with probability 1 - exp(-lam * D). lam = orders per
        second, estimated from the orders known at the start. `robots` = how many robots we have."""
        known = list(known)
        W = max([o.release for o in known] + [now])
        n_start = sum(1 for o in known if o.known_at <= 0)
        self.avail_on = W > now and n_start > 0
        self.now, self.W, self.lam = now, W, (n_start / W if W > 0 else 0.0)
        self.fast_first = robots >= FAST_FIRST_ROBOTS

    def copy_avail_to(self, other):
        """Give another Evaluator the same price for busy robots."""
        other.avail_on, other.now, other.W, other.lam = self.avail_on, self.now, self.W, self.lam
        other.fast_first = self.fast_first

    def avail_cost(self, end_time):
        """Price for a robot that is busy until end_time (see set_avail)."""
        d = min(end_time, self.W) - self.now
        return AVAIL_LATE * (1.0 - math.exp(-self.lam * d)) if d > 0 else 0.0

    def _nearest_charger_energy(self, frm, skip=None):
        """Energy of the full-battery (fastest) routes from frm to the chargers other than `skip`: the lowest of them.
        None if no charger can be reached."""
        best = None
        for c in self.chargers:
            if c != skip:
                leg = _route(self.ctx, frm, c, self.cap)
                if leg is not None and (best is None or leg.energy < best):
                    best = leg.energy
        return best

    def _least_battery_to_charger(self, building):
        """The router returns the FASTEST route the battery allows, not the one with the least energy. So ask again with
        one unit less than the best route needs, until no charger can be reached. Full battery if none can be reached."""
        best = None
        battery = self.cap
        while battery >= 0:
            legs = [_route(self.ctx, building, c, battery) for c in self.chargers]
            used = [leg.energy for leg in legs if leg is not None and not _has_charge_stop(leg)]
            if not used:
                break
            best = min(used)
            battery = int(best) - 1
        return best if best is not None else self.cap

    def reserve(self, building):
        """Battery needed to get from `building` to the nearest charger by the fastest route."""
        r = self._reserve.get(building)
        if r is None:
            if building in self.ctx.campus.chargers:
                r = 0
            else:
                best = self._nearest_charger_energy(building)
                r = best if best is not None else self.cap
            self._reserve[building] = r
        return r

    def reserve2(self, charger):
        """Battery needed to get from `charger` to the nearest OTHER charger (the margin for CHARGER_MARGIN)."""
        r = self._reserve2.get(charger)
        if r is None:
            best = self._nearest_charger_energy(charger, skip=charger)
            r = best if best is not None else 0          # only one charger: nothing to fall back to
            self._reserve2[charger] = r
        return r

    def _safe_stop(self, frm, c, leg):
        """True if arriving at charger c by `leg` (from building frm) keeps the margin. Already there: safe."""
        return (not self.margin) or frm == c or leg.end_battery >= self.reserve2(c)

    def _enough(self, route, stops, need):
        """For a partial charge: the battery needed at stops[0] to drive to the other stops in turn and arrive at the last
        one with `need`. None if even a full battery needs another charging stop on the way."""
        bat, used = self.cap, 0
        for a, b in zip(stops, stops[1:]):
            leg = route(a, b, bat)
            if leg is None or _has_charge_stop(leg):
                return None
            used += leg.energy
            bat = leg.end_battery
        return int(used + need)

    def _options(self, at, bat, order):
        """Every way to do `order` from building `at` with battery `bat`: with or without a charging stop before the
        pickup and between pickup and dropoff. Does not depend on the clock, so it is worked out only once."""
        key = (at, bat, order.id)
        opts = self._opts.get(key)
        if opts is None:
            opts = self._options_with(at, bat, order, self.reserve(order.dropoff))
            if not opts and self._blocked_by_reserve(order):
                opts = self._options_with(at, bat, order, self._least_battery_to_charger(order.dropoff))
            self._opts[key] = opts
        return opts

    def _blocked_by_reserve(self, order):
        """True if no robot could ever do `order` with the normal reserve, not even fully charged at any charger. Only then
        is the least reserve used: it lets robots arrive emptier, which made ordinary days more expensive."""
        blocked = self._blocked.get(order.id)
        if blocked is None:
            need = self.reserve(order.dropoff)
            blocked = not any(self._options_with(c, self.cap, order, need) for c in self.chargers)
            self._blocked[order.id] = blocked
        return blocked

    def _options_with(self, at, bat, order, need):
        """The options of _options that arrive at the dropoff with at least `need` battery."""
        route, cap, tc = (lambda a, b, bat: _route(self.ctx, a, b, bat)), self.cap, self.tc
        # option = (before_tasks, task, work0, leg1_time, secs, end_battery, debt, q0, q1)
        #   debt   = charging seconds a partial charge leaves for later (0 for a full charge)
        #   q0, q1 = (charger, seconds until the robot gets there, charging seconds) before / after the pickup, or None
        starts = [((), at, bat, 0, True, 0, None)]
        partial = []
        for c in self.chargers:
            to_c = route(at, c, bat)
            if to_c is not None:
                dur = (cap - to_c.end_battery) * tc
                safe = self._safe_stop(at, c, to_c)
                starts.append(((("charge", c, cap),), c, cap, to_c.time + dur, safe, 0, (c, to_c.time, dur)))
                lvl = self._enough(route, (c, order.pickup, order.dropoff), need)
                if lvl is not None and to_c.end_battery < lvl < cap:
                    dur = (lvl - to_c.end_battery) * tc
                    partial.append(((("charge", c, lvl),), c, lvl, to_c.time + dur, safe, (cap - lvl) * tc,
                                    (c, to_c.time, dur)))
        opts, unsafe = [], []
        for k, (before, a, b, work0, safe0, debt0, q0) in enumerate(starts + partial):
            leg1 = route(a, order.pickup, b)
            if leg1 is None:
                continue
            ways = []
            leg2 = route(order.pickup, order.dropoff, leg1.end_battery)
            if leg2 is not None and leg2.end_battery >= need:
                ways.append((("deliver", order.id), leg2.time, leg2.end_battery, True, 0, None))
            for c in (self.chargers if k < len(starts) else ()):   # a partial charge first: only straight on
                to_c = route(order.pickup, c, leg1.end_battery)
                to_d = route(c, order.dropoff, cap)
                if to_c is not None and to_d is not None and to_d.end_battery >= need:
                    dur = (cap - to_c.end_battery) * tc
                    safe = self._safe_stop(order.pickup, c, to_c)
                    ways.append((("deliver", order.id, c, cap), to_c.time + dur + to_d.time, to_d.end_battery, safe, 0,
                                 (c, to_c.time, dur)))
                    lvl = self._enough(route, (c, order.dropoff), need)
                    if lvl is not None and to_c.end_battery < lvl < cap:
                        to_d = route(c, order.dropoff, lvl)
                        if to_d is not None and to_d.end_battery >= need:
                            dur = (lvl - to_c.end_battery) * tc
                            ways.append((("deliver", order.id, c, lvl), to_c.time + dur + to_d.time,
                                         to_d.end_battery, safe, (cap - lvl) * tc, (c, to_c.time, dur)))
            for task, secs, end_battery, safe1, debt1, q1 in ways:
                (opts if safe0 and safe1 else unsafe).append((before, task, work0, leg1.time, secs, end_battery,
                                                              debt0 + debt1, q0, q1))
        return tuple(opts or unsafe)                       # keep the margin when we can, never drop the order

    def best(self, now, order):
        """The cheapest option for `order` for a robot that is free at now = (building, battery, time).
        Returns (tasks, robot state after, score, seconds waiting at the pickup, item for queue_cost) or None.
        item = (charger before pickup, arrival there, charging s, wait at pickup, charger after pickup, arrival there,
                charging s, delivery time, deadline, weight); charger -1 = no stop."""
        at, bat, t = now
        S, alpha, pen = self.S, self.alpha, self.wait_pen
        later = 0.0 if self.eager else alpha                # battery not charged now must be charged later
        best = None
        for before, task, work0, leg1_time, secs, end_battery, debt, q0, q1 in self._options(at, bat, order):
            t0 = t + work0
            arrive = t0 + leg1_time
            wait = order.release - arrive if order.release > arrive else 0
            t_pick = arrive + wait + S
            t_drop = t_pick + secs + S
            work = work0 + leg1_time + secs + 2 * S
            score = order.weight * max(0, t_drop - order.deadline) + alpha * work + pen * wait
            if debt:
                score += later * debt
            if best is None or score < best[0]:
                best = (score, before, task, end_battery, t_drop, wait, t_pick, q0, q1)
        if best is None:
            return None
        score, before, task, end_battery, t_drop, wait, t_pick, q0, q1 = best
        c0, t0, d0 = (q0[0], t + q0[1], q0[2]) if q0 and q0[2] > 0 else (-1, 0, 0)
        c1, t1, d1 = (q1[0], t_pick + q1[1], q1[2]) if q1 and q1[2] > 0 else (-1, 0, 0)
        item = (c0, t0, d0, wait, c1, t1, d1, t_drop, order.deadline, order.weight)
        return list(before) + [task], (order.dropoff, end_battery, t_drop), score, wait, item


# --------------------------------------------------------------------------------------- order lists -> plans and scores
class RobotTrack:
    """One robot's decoded list: states[i] = robot state before its i-th order, cum[i] = score of the orders before i,
    items = its charging stops and deliveries (for queue_cost), extra = price for keeping it busy."""
    __slots__ = ("items", "seq", "states", "cum", "extra")

    def __init__(self, seq, states, cum, items=()):
        self.seq, self.states, self.cum, self.items = seq, states, cum, items
        self.extra = 0.0

    @property
    def total(self):
        return self.cum[-1] + self.extra


def waiting_cost(ev, items):
    """The price of the orders of one robot that still wait (see WAITING_PRICE); items as in Evaluator.best.
    Orders after the SOON-th pay as if they were delivered with it, so pushing an order back does not make it free."""
    waiting = close = seconds = 0.0
    for i, item in enumerate(items):
        t_drop, deadline, weight = item[7:10]
        if i < SOON:
            seconds = t_drop - ev.now
        waiting += weight * seconds
        close += weight * max(0, min(LAST_SECONDS, t_drop + LAST_SECONDS - deadline))
    return WAITING_PRICE * waiting + LAST_PRICE * close


def decode_robot(ev, orders, start_state, seq, base=None, from_idx=0):
    """Decode `seq`; reuse base's prefix up to from_idx (base must share seq[:from_idx]). INF if infeasible."""
    if base is None or from_idx == 0:
        states, cum, items = [start_state], [0.0], []
        i = 0
    else:
        states, cum = base.states[:from_idx + 1], base.cum[:from_idx + 1]
        items = list(base.items[:from_idx])
        i = from_idx
    now, acc = states[-1], cum[-1]
    for oid in seq[i:]:
        r = ev.best(now, orders[oid])
        if r is None:
            return RobotTrack(seq, states, cum + [INF])
        _tasks, now, score, _wait, item = r
        acc += score
        states.append(now)
        cum.append(acc)
        items.append(item)
    track = RobotTrack(seq, states, cum, items)
    if ev.avail_on:
        track.extra = ev.avail_cost(states[-1][2])
        if ev.fast_first:
            track.extra += waiting_cost(ev, items)
    return track


def plan_from_seqs(ev, orders, robots_now, seqs):
    """Order lists -> the plan in the form the simulator wants (robot id -> tasks)."""
    plan = {}
    for rid, seq in seqs.items():
        now, tasks = robots_now[rid], []
        for oid in seq:
            r = ev.best(now, orders[oid])
            if r is None:
                break                          # cannot happen for a finite-estimate plan
            tasks += r[0]
            now = r[1]
        plan[rid] = tasks
    return plan


def plan_wait(ev, orders, robots_now, seqs):
    """Total seconds the robots would wait at pickups for releases (our estimate)."""
    total = 0.0
    for rid, seq in seqs.items():
        now = robots_now[rid]
        for oid in seq:
            r = ev.best(now, orders[oid])
            if r is None:
                break
            now = r[1]
            total += r[3]
    return total


def estimate(ev, orders, robots_now, seqs):
    """Our fast estimate of the cost of a plan."""
    tracks = [decode_robot(ev, orders, robots_now[rid], seq) for rid, seq in seqs.items()]
    total = sum(t.total for t in tracks)
    return total + queue_cost(tracks) if total < INF else total


def queue_cost(tracks):
    """Extra weighted lateness because robots wait for each other at chargers (first come, first served).
    Every robot is decoded as if chargers were always free; here the charging stops of all robots are put on one
    timetable per charger. A wait delays the robot's later stops and deliveries; waiting for a release absorbs delay.
    Not seen: charging inside a router leg, and robots still charging in their current task at a replan()."""
    stops = []
    for r, t in enumerate(tracks):
        for c0, t0, d0, _wait, c1, t1, d1, _drop, _deadline, _weight in t.items:
            if c0 >= 0:
                stops.append((t0, r, c0, d0))
            if c1 >= 0:
                stops.append((t1, r, c1, d1))
    if len(stops) < 2:
        return 0.0
    stops.sort()
    free = {}
    for t, r, c, dur in stops:                              # quick exit: usually nobody meets at a charger
        if free.get(c, t) > t:
            break
        free[c] = t + dur
    else:
        return 0.0

    def walk(r, i, ph, d):
        """Robot r with delay d goes on to its next charging stop. ph: 0 = order i not started, 1 = after a charge
        before the pickup, 2 = after a charge between pickup and dropoff. Returns (cost, i, ph, d, arrival)."""
        items, cost = tracks[r].items, 0.0
        while i < len(items):
            c0, t0, _, wait, c1, t1, _, t_drop, deadline, weight = items[i]
            if ph == 0:
                if c0 >= 0:
                    return cost, i, 0, d, t0 + d
                ph = 1
            if ph == 1:
                d = max(0, d - wait)
                if c1 >= 0:
                    return cost, i, 1, d, t1 + d
            if d:
                cost += weight * (max(0, t_drop + d - deadline) - max(0, t_drop - deadline))
            i, ph = i + 1, 0
        return cost, -1, 0, d, 0

    total, heap, free = 0.0, [], {}
    for r in range(len(tracks)):
        cost, i, ph, d, t = walk(r, 0, 0, 0)
        if i >= 0:
            heapq.heappush(heap, (t, r, i, ph, d))
    while heap:
        t, r, i, ph, d = heapq.heappop(heap)
        c0, _, d0, _, c1, _, d1, _, _, _ = tracks[r].items[i]
        c, dur = (c0, d0) if ph == 0 else (c1, d1)
        start = max(t, free.get(c, t))
        free[c] = start + dur
        cost, i, ph, d, t = walk(r, i, ph + 1, d + start - t)
        total += cost
        if i >= 0:
            heapq.heappush(heap, (t, r, i, ph, d))
    return total


# ----------------------------------------------------------------------------------------------------------- start plans
def greedy_seqs(ev, robots_now, orders):
    """Greedy start: orders by deadline, each to the robot for which it is cheapest."""
    seqs = {rid: [] for rid in robots_now}
    now = dict(robots_now)
    for o in sorted(orders, key=lambda o: o.deadline):
        best = None
        for rid in now:
            r = ev.best(now[rid], o)
            if r is None:
                continue
            _tasks, after, score, _wait, _item = r
            if best is None or score < best[0]:
                best = (score, rid, after)
        if best is not None:
            _, rid, after = best
            seqs[rid].append(o.id)
            now[rid] = after
    return seqs


def _warm_start(ctx, ev, orders, robots_now, min_left):
    """Previous lists (only still-pending orders, only robots still available) + new orders at cheapest place.
    Returns None (no warm start) if time gets short: greedy is always a start anyway."""
    prev = _PREV.get("seqs")
    if not prev:
        return None
    seqs = {rid: [o for o in prev.get(rid, []) if o in orders] for rid in robots_now}
    placed = {o for s in seqs.values() for o in s}
    for o in sorted((o for oid, o in orders.items() if oid not in placed), key=lambda o: o.deadline):
        if ctx.time_left() < min_left:
            return None
        best = None
        for rid in robots_now:
            base = decode_robot(ev, orders, robots_now[rid], seqs[rid]).total
            for j in range(len(seqs[rid]) + 1):
                trial = seqs[rid][:j] + [o.id] + seqs[rid][j:]
                d = decode_robot(ev, orders, robots_now[rid], trial).total - base
                if best is None or d < best[0]:
                    best = (d, rid, j)
        if best is not None and best[0] < INF:
            _, rid, j = best
            seqs[rid].insert(j, o.id)
    return seqs


def _greedy_plan(ctx, day, robots_now, order_list):
    """The greedy plan, if anything goes wrong. Also remembers its lists for the next replan's warm start."""
    ev = Evaluator(ctx, day)
    orders = {o.id: o for o in order_list}
    seqs = greedy_seqs(ev, robots_now, order_list)
    _PREV["seqs"] = seqs
    return plan_from_seqs(ev, orders, robots_now, seqs)


# ------------------------------------------------------------------------------------------- search: simulated annealing
def _propose(rng, seqs, rids, cross_p=0.0):
    """A random neighbour: {rid: (new list, first changed position)} for the one or two robots it changes, or None."""
    k = rng.random()
    nonempty = [r for r in rids if seqs[r]]
    if not nonempty:
        return None
    if cross_p > 0:
        if k < cross_p and len(rids) >= 2:                  # cross-exchange: swap the tails of two robots' lists
            a = rng.choice(nonempty)
            b = rng.choice([r for r in rids if r != a])
            i, j = rng.randrange(len(seqs[a]) + 1), rng.randrange(len(seqs[b]) + 1)
            if i == len(seqs[a]) and j == len(seqs[b]):
                return None                                 # both tails empty: nothing changes
            sa = seqs[a][:i] + seqs[b][j:]
            sb = seqs[b][:j] + seqs[a][i:]
            return {a: (sa, i), b: (sb, j)}
        k = (k - cross_p) / (1 - cross_p) if k >= cross_p else k / cross_p   # keep the old moves' proportions
    if k < MOVE_RELOCATE_UNTIL:                             # relocate one order
        a = rng.choice(nonempty)
        i = rng.randrange(len(seqs[a]))
        b = rng.choice(rids)
        sa = seqs[a][:]
        o = sa.pop(i)
        if a == b:
            j = rng.randrange(len(sa) + 1)
            if j == i:
                return None
            sa.insert(j, o)
            return {a: (sa, min(i, j))}
        sb = seqs[b][:]
        j = rng.randrange(len(sb) + 1)
        sb.insert(j, o)
        return {a: (sa, i), b: (sb, j)}
    if k < MOVE_SWAP_UNTIL:                                 # swap two orders
        a, b = rng.choice(nonempty), rng.choice(nonempty)
        i, j = rng.randrange(len(seqs[a])), rng.randrange(len(seqs[b]))
        if a == b:
            if i == j:
                return None
            s = seqs[a][:]
            s[i], s[j] = s[j], s[i]
            return {a: (s, min(i, j))}
        sa, sb = seqs[a][:], seqs[b][:]
        sa[i], sb[j] = sb[j], sa[i]
        return {a: (sa, i), b: (sb, j)}
    if k < MOVE_2OPT_UNTIL:                                 # 2-opt: reverse a segment of one robot
        a = rng.choice(nonempty)
        n = len(seqs[a])
        if n < 2:
            return None
        i, j = sorted(rng.sample(range(n), 2))
        s = seqs[a][:]
        s[i:j + 1] = reversed(s[i:j + 1])
        return {a: (s, i)}
    a = rng.choice(nonempty)                                # or-opt: move a block of orders
    n = len(seqs[a])
    L = rng.choice(BLOCK_SIZES)
    if n < L:
        return None
    i = rng.randrange(n - L + 1)
    sa = seqs[a][:]
    block = sa[i:i + L]
    del sa[i:i + L]
    b = rng.choice(rids)
    if a == b:
        j = rng.randrange(len(sa) + 1)
        if j == i:
            return None
        sa[j:j] = block
        return {a: (sa, min(i, j))}
    sb = seqs[b][:]
    j = rng.randrange(len(sb) + 1)
    sb[j:j] = block
    return {a: (sa, i), b: (sb, j)}


def anneal(ctx, ev, orders, robots_now, start_seqs, iters, min_left, rng, log_name=None, time_budget=INF):
    """Simulated annealing over the robots' order lists, at most `iters` iterations and `time_budget` CPU seconds.
    Progress = the larger of (iterations done / iters) and (time used / time_budget); the temperature falls with the
    progress and the run ends at 100%. On a fast machine the iterations finish first, so progress = it / iters
    exactly (deterministic for a given seed). On a slow machine the clock leads, and the run still cools down fully
    instead of being cut off while still hot."""
    rids = list(robots_now)
    tracks = {rid: decode_robot(ev, orders, robots_now[rid], start_seqs.get(rid, [])) for rid in rids}
    cur, cur_q = sum(t.total for t in tracks.values()), 0.0
    if cur < INF:
        cur_q = queue_cost(list(tracks.values()))
        cur += cur_q
    best, best_seqs = cur, {r: tracks[r].seq[:] for r in rids}
    if cur == INF or iters <= 0:
        return best_seqs
    if log_name:
        ctx.log.point(log_name, 0, best)
    T0 = max(MIN_START_TEMP, cur * START_TEMP_SHARE)
    left0 = ctx.time_left()
    timed = time_budget < INF and left0 < INF
    tfrac = 0.0                                             # share of the time budget used (updated with the clock)
    for it in range(1, iters + 1):
        if (it & (CLOCK_CHECK_EVERY - 1)) == 0:
            left = ctx.time_left()
            if left < min_left:
                break                                       # hard safety net
            if timed:
                tfrac = (left0 - left) / time_budget
                if tfrac >= 1.0:
                    break                                   # this restart's time is up (it has cooled down by now)
        progress = it / iters
        if tfrac > progress:
            progress = tfrac
        T = T0 * (1 - progress) + END_TEMP
        prop = _propose(rng, {r: tracks[r].seq for r in rids}, rids, ev.cross_p)
        if prop is None:
            continue
        new_tracks, delta = {}, 0.0
        for rid, (seq, i) in prop.items():
            nt = decode_robot(ev, orders, robots_now[rid], seq, tracks[rid], i)
            new_tracks[rid] = nt
            delta += nt.total - tracks[rid].total
        if delta == INF or delta != delta:                  # infeasible (or INF - INF)
            continue
        # the usual annealing rule "accept if random < exp(-delta / T)", with the random number drawn first: a hopeless
        # move is dropped before the charger queues are worked out
        limit = -T * math.log(1.0 - rng.random())
        if delta - cur_q > limit:
            continue
        new_q = queue_cost([new_tracks.get(r) or tracks[r] for r in rids])
        delta += new_q - cur_q
        if delta <= limit:
            cur_q = new_q
            tracks.update(new_tracks)
            cur += delta
            if cur < best - 1e-9:
                best = cur
                best_seqs = {r: tracks[r].seq[:] for r in rids}
                if log_name:
                    ctx.log.point(log_name, it, best)
    return best_seqs


# ----------------------------------------------------------------------------------- final choice: the real cost decides
def _variants(ctx, ev):
    """The three charging styles for the final choice: as in the search; without the charger margin; and always charging
    only what is needed now (the search looks at one order at a time, so it cannot see that this can help the next)."""
    out = [ev]
    if ev.margin:
        out.append(Evaluator(ctx, ev.day, margin=False))
    eager = Evaluator(ctx, ev.day, margin=ev.margin)
    eager._reserve, eager._reserve2, eager._opts = ev._reserve, ev._reserve2, ev._opts   # the same options, another choice
    eager.eager = True
    out.append(eager)
    for v in out[1:]:
        ev.copy_avail_to(v)
    return out


def _simulated_cost(ctx, plan, state):
    """The real cost of a plan: ctx.simulate from the start of the day, or from `state` in replan()."""
    return (ctx.simulate(plan, state) if state is not None else ctx.simulate(plan)).cost


def search(ctx, ev, orders, robots_now, starts, total_iters, restarts, min_left, state=None, log_name=None):
    """Anneal from the start plans (the best start first), then let ctx.simulate choose. Returns (cost, plan, lists)."""
    cands = list(starts)
    per = max(1, total_iters // restarts)
    scored = sorted(((estimate(ev, orders, robots_now, s), k) for k, s in enumerate(starts)), key=lambda x: x[0])
    good = [starts[k] for e, k in scored if e < INF] or [starts[0]]
    for k in range(restarts):
        left = ctx.time_left()
        if left < min_left:
            break
        budget = (left - min_left) / (restarts - k)         # a fair share of the remaining time, so all restarts run
        cands.append(anneal(ctx, ev, orders, robots_now, good[k % len(good)], per, min_left, ctx.rng,
                            log_name=log_name and "%s (restart %d)" % (log_name, k), time_budget=budget))
    variants = _variants(ctx, ev)
    for v in variants[1:]:
        cands.append(greedy_seqs(v, robots_now, list(orders.values())))
    best = None
    for v in variants:
        if ctx.time_left() < FINAL_MIN_LEFT:
            break
        seen = set()
        for seqs in cands:
            key = tuple((r, tuple(seqs.get(r, []))) for r in sorted(robots_now))
            if key in seen:
                continue
            seen.add(key)
            plan = plan_from_seqs(v, orders, robots_now, seqs)
            try:
                cost = _simulated_cost(ctx, plan, state)
            except Exception:
                cost = estimate(ev, orders, robots_now, seqs)
            rank = cost                                     # on dynamic days: also the two prices for busy robots
            if ev.wait_pen:
                rank += ev.wait_pen * plan_wait(ev, orders, robots_now, seqs)
            if ev.avail_on:
                rank += sum(decode_robot(ev, orders, robots_now[r], seqs.get(r, [])).extra for r in robots_now)
            if best is None or rank < best[3]:
                best = (cost, plan, seqs, rank)
    return best[:3]


# ------------------------------------------------------------------------------------------ schedule(): start of the day
def _schedule(day, ctx):
    """Plan the day: greedy start, annealing, final choice by ctx.simulate."""
    ev = Evaluator(ctx, day)
    robots_now = _start_robots(day)
    known = known_orders(day)
    orders = {o.id: o for o in known}
    if ev.dynamic:
        ev.set_avail(known, 0, len(robots_now))
    greedy = greedy_seqs(ev, robots_now, known)
    cost, plan, seqs = search(ctx, ev, orders, robots_now, [greedy],
                              SCHEDULE_ITERS_PER_ORDER * max(1, len(known)), SCHEDULE_RESTARTS, SCHEDULE_MIN_LEFT,
                              log_name="best cost")
    _PREV["seqs"] = seqs
    ctx.log.note("schedule: simulated cost %.1f" % cost)
    return plan


def schedule(day, ctx):
    """Called once at the start of the day. Never raises: on an error it returns the greedy plan."""
    try:
        return _schedule(day, ctx)
    except Exception as ex:
        ctx.log.note("schedule failed (%s: %s) - greedy plan" % (type(ex).__name__, ex))
        return _greedy_plan(ctx, day, _start_robots(day), known_orders(day))


# ------------------------------------------------------------------------------------------- replan(): after every event
def _replan(state, event, ctx):
    """Plan all pending orders again: greedy and warm starts, annealing, final choice by ctx.simulate(plan, state)."""
    ev = Evaluator(ctx, ctx.day)
    robots_now = _free_robots(state)
    pending = [state.orders[oid] for oid in state.pending]
    orders = {o.id: o for o in pending}
    if ev.dynamic:
        ev.set_avail(state.orders.values(), state.time, len(robots_now))
    starts = [greedy_seqs(ev, robots_now, pending)]
    warm = _warm_start(ctx, ev, orders, robots_now, REPLAN_MIN_LEFT + WARM_START_EXTRA)
    if warm is not None:
        starts.append(warm)
    cost, plan, seqs = search(ctx, ev, orders, robots_now, starts, REPLAN_ITERS_PER_ORDER * max(1, len(pending)),
                              REPLAN_RESTARTS, REPLAN_MIN_LEFT, state)
    _PREV["seqs"] = seqs
    return plan


def replan(state, event, ctx):
    """Same for every event kind (new_orders, robot_down, robot_stranded, or anything else): re-plan all pending
    orders from where each usable robot will be free. Never raises."""
    try:
        return _replan(state, event, ctx)
    except Exception as ex:
        kind = event.get("kind") if isinstance(event, dict) else event
        ctx.log.note("replan(%s) failed (%s: %s) - greedy plan" % (kind, type(ex).__name__, ex))
    try:
        return _greedy_plan(ctx, ctx.day, _free_robots(state), [state.orders[oid] for oid in state.pending])
    except Exception:
        # last resort: keep what every usable robot is already doing
        return {r.id: list(r.tasks) for r in state.robots if not r.stranded}
