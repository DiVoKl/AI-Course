"""
team09_b.py - team 9, part B (final solution, built from proto_b.py).

What changed compared with proto_b.py (see the review for the reasons):
  1. FAST EVALUATION. try_order() is split in two:
       - _options(building, battery, order): every route / charging choice. It does NOT depend on the clock,
         so it is memoised by (building, battery, order id) -> almost no router calls after the first second.
       - _best(now, order): picks the cheapest option for the current time (only arithmetic).
     The result is the same as the template's try_order (same options, same order, same strict '<').
  2. DELTA EVALUATION. The estimated cost is a sum over robots, and each robot's part depends only on its own
     list. A move touches at most two robots, and only from the first changed position onwards, so we keep
     per-robot prefix states and re-decode just the changed tail.
  3. DETERMINISTIC SEARCH. The temperature depends on the iteration number, not on the clock, and the number of
     iterations is fixed. Same seed -> same plan on every run (as long as the time guard is not hit), so the
     prediction can be the measured value. The time guard is only a safety net for slow machines.
  4. MORE MOVES + RESTARTS. relocate, swap, 2-opt (reverse a segment), or-opt (move a block of 2-3 orders);
     several restarts; the final choice among greedy + every restart's best is made with ctx.simulate (the real
     cost, including charger queues, which the estimate ignores).
  5. REPLAN WARM START. replan() starts from the previous plan (still-pending orders kept in the same order, new
     orders inserted at their cheapest position) as well as from greedy, and keeps the better start.
  6. SAFETY. schedule() and replan() never raise: on any exception they fall back to the greedy plan (and, as a
     last resort in replan, to the robots' current task lists). The warm start stops when time runs short.
     The best estimate found by the search is logged with ctx.log.point (series "best cost").
  7. WAIT PENALTY (dynamic days only). A robot that waits at a pickup for the release is locked into that task
     (replan() cannot change a current task), so it cannot take an urgent order that arrives meanwhile. Each second
     of such waiting costs WAIT_PENALTY in the estimate and in the final choice. 13 dynamic days: total cost
     294,881 -> 203,007, and no day worse than the baseline any more (before: public 1 and hidden 3 were).
  8. CHARGER MARGIN. A robot we send to a charger must arrive able to reach another charger too, so a charger
     that disappears during the day (world_change) does not strand it. Cost-neutral on normal days.
  9. CROSS-EXCHANGE move (static days only): swap the tails of two robots' lists. Fixes a search failure found
     with the oracle (tiny day 5) and lowers the 13 static days' total by ~5%; on dynamic days it measured worse.
 10. SLOW-MACHINE SAFETY. Each restart gets a fair share of the remaining time, and its temperature follows the
     larger of iteration progress and time progress. Same results on a fast machine; on a 2x slower one every
     restart still runs and cools down (before: the last restarts were skipped and the cut one stopped "hot").
 11. FAST ROUTER + ROUTE REUSE (plan B12, adopted 15.12). team09.py keeps the campus map across requests and uses
     the exact "relaxed" A* guess (4.2x faster, same routes); _route() reuses a leg computed at a higher battery
     when it has no charging stop and fits. Same answers, more search in the same time.
 12. AVAILABILITY COST (plan B6, dynamic days only, adopted 15.12). Each robot pays AVAIL_P x 680 x
     (1 - exp(-lam x D)) for being busy D more seconds while orders can still arrive, so the search keeps robots free.
     B12 + B6 together, 240 days x 3 versions on a quiet machine: total -2.7% vs the previous solution.
 13. PARTIAL CHARGING + CHARGER QUEUES + 3 REPLAN RESTARTS (plans B5, B8, B4, adopted 16.12, all days). A charging
     stop may charge only what the order needs + the reserve; the search counts the lateness caused by waiting at a busy
     charger; replan() restarts 3 times instead of 2. 280 runs vs B12 + B6: static -5.6%, dynamic +0.5%, losses 4 -> 2.
"""
import heapq
import math

PART_A_FILE = "team09.py"
CONTRACT = {"improve": 0.5}

INF = float("inf")

# ---- search budget (tune these on YOUR machine: aim for <= ~50% of the time limit, see the review)
SCHEDULE_ITERS_PER_ORDER = 6000     # total iterations in schedule() = this * number of orders (split over restarts)
SCHEDULE_RESTARTS = 4
SCHEDULE_MIN_LEFT = 5.0             # time guard: stop searching when fewer seconds are left
REPLAN_ITERS_PER_ORDER = 1500
REPLAN_MIN_LEFT = 2.0               # stop the replan search with 2 s of the 5 s left (slower grader machine)
VERBOSE = False                     # True -> prints iterations/estimates (turn off for the submission)
# Dynamic days only: cost per second a robot would wait at a pickup for the release. Waiting is free on paper,
# but a robot that waits is locked into that task (replan cannot change a robot's current task), so it cannot
# take an urgent order that arrives meanwhile. The penalty makes the search prefer plans that keep robots free.
WAIT_PENALTY = 0.05                 # re-tuned 14.12 on 100 dynamic days x 2 runs: -2.9% vs 0.1 (TEST_LOG B20)
_STATS = {"winners": []}            # which candidate won each search (for measurements only)
# Charger margin: when our plan sends a robot to a charger, it must ARRIVE with enough battery to reach another
# charger too. If that charger disappears (world_change), the router can still find a way out instead of the robot
# being stranded there. Options that break the margin are used only when no option keeps it (missing an order
# costs 7200 x weight; a charger disappearing is rare).
# Cross-exchange move: swap the tails of two robots' lists (both cuts at 0 = swap the whole lists). Lets the search
# move several orders between robots in one step, through no worse intermediate plan (tiny day 5, step 5).
# Static days only: 13 static days x 2 seeds -4.6% / -6.1%; 13 dynamic days x 3 seeds +7% (measurements/step5).
CROSS_P = 0.1
CHARGER_MARGIN = True               # cost-neutral on 26 normal days (measurements/step4/margin_cost_*.txt)

_PREV = {"seqs": None}              # last plan's order lists, used to warm-start replan()

# ---------------------------------------------------------------------------------- plans B4, B5, B8 (16.12)
# TEST COPY of our_stage2/team09_b.py + plan B16 (17.12), not the submitted file. With PLAN_B16 = False and
# NO_MARGIN_CHOICE = True it plans exactly like the submitted file. Plans B5 + B8 + B4 were added to B12 + B6 on 16.12 and are used on static and dynamic days
# (why, and the results: TEST_LOG_BY_THEME.md 7.4 and 7.5). Plan B15 is switched off: not tested.
# With all four switches off this file plans exactly like the version before, backups/b12_b6/team09_b.py.
PLAN_B4 = True      # re-tune: 3 restarts in replan() instead of 2, with the same number of steps per restart
PLAN_B5 = True      # partial charging: a charging stop may also charge only what the order needs + the reserve
PLAN_B8 = True      # charger queues: the search counts the lateness caused by waiting at a busy charger
PLAN_B15 = False     # responder: one robot is kept (almost) free for the orders that arrive during the day
PLAN_B16 = True       # no tight charging: avoid legs where the router adds its own charging stop (it arrives with ~0), and take
                      # the options with the fewest risky stops; if none is safe, also try two planned stops before the pickup
B16_GOAL = False      # first version of B16: after a delivery the battery should also reach a second charger (no help, 17.12)
NO_MARGIN_CHOICE = False    # A4 on dynamic days: the final choice may also pick a plan without the charger margin

REPLAN_RESTARTS = 3 if PLAN_B4 else 2
RESP_MODE = "rotating"      # B15: "rotating" = the robot that is free soonest; "fixed" = one robot for the whole day
RESP_K = 1                  # B15: how many orders known at the start the responder may hold after its current task
RESP_LIMIT = None           # B15: only short known orders: None = any, seconds (600, 900), or "third" = shortest third


# ---------------------------------------------------------------------------------- helpers
# Plan B6 (dynamic days only, adopted 15.12, TEST_LOG B30): availability cost. A robot kept busy for D more seconds while new orders can
# still arrive misses them with probability 1 - exp(-lam * D); such an order costs on average AVAIL_LATE (measured:
# weighted lateness of orders that arrived while no robot was free, 100 dynamic days). Cost per robot:
# AVAIL_P * AVAIL_LATE * (1 - exp(-lam * D)), D counted only until the last release seen (later work costs nothing).
# lam = orders known at the start / release window seen (about as many unknown orders arrive over the window).
AVAIL_P = 1.0
AVAIL_LATE = 680.0


def _set_avail(ev, known, now):
    known = list(known)
    W = max([o.release for o in known] + [now])
    n_start = sum(1 for o in known if o.known_at <= 0)
    ev.avail_on = AVAIL_P > 0 and W > now and n_start > 0
    ev.now, ev.W, ev.lam = now, W, (n_start / W if W > 0 else 0.0)


def known_orders(day):
    return [o for o in day.orders if o.known_at == 0]


_REUSE = {"campus": None, "legs": {}}


def _route(ctx, a, b, battery):
    """Plan B12 (part 2): ctx.router.route, but a route already computed with a HIGHER battery is reused when it has
    no charging stop and its energy fits the battery: it is then also the fastest route for this battery (every route
    possible with less battery is possible with more). Exact; saves router runs. Reset when the campus changes."""
    camp = ctx.campus
    if _REUSE["campus"] is not camp:
        _REUSE["campus"] = camp
        _REUSE["legs"] = {}
    battery = int(battery)
    lst = _REUSE["legs"].get((a, b))
    if lst:
        for bat, leg in lst:
            if bat >= battery and leg.energy <= battery:
                return leg._replace(end_battery=battery - leg.energy)
    leg = ctx.router.route(a, b, battery)
    if leg is not None and not any(x and x[0] == "charge" for x in leg.plan):
        _REUSE["legs"].setdefault((a, b), []).append((battery, leg))
    return leg


class Evaluator:
    """Memoised version of the template's reserve() + try_order()."""

    def __init__(self, ctx, day, margin=None, wait_pen=None):
        self.ctx, self.day = ctx, day
        self.margin = CHARGER_MARGIN if margin is None else margin
        self.cap = ctx.campus.capacity
        self.tc = ctx.campus.charge_time
        self.chargers = list(ctx.campus.chargers)
        self.S = day.service_time
        self.alpha = day.alpha
        dynamic = self.dynamic = getattr(day, "mode", "static") == "dynamic"
        self.wait_pen = (WAIT_PENALTY if dynamic else 0.0) if wait_pen is None else wait_pen
        self.cross_p = 0.0 if dynamic else CROSS_P
        self._reserve = {}
        self.avail_on, self.now, self.W, self.lam = False, 0, 0, 0.0
        self._reserve2 = {}
        self._opts = {}
        self._safe_res = {}                                 # plan B16
        self.eager = False                                  # plan B5: True = ignore the charging left for later
        self.resp, self.resp_old, self.resp_bad = None, set(), set()        # plan B15

    def avail_cost(self, end_time):
        d = min(end_time, self.W) - self.now
        return AVAIL_P * AVAIL_LATE * (1.0 - math.exp(-self.lam * d)) if d > 0 else 0.0

    def reserve(self, building):
        r = self._reserve.get(building)
        if r is None:
            if building in self.ctx.campus.chargers:
                r = 0
            else:
                best = None
                for c in self.chargers:
                    leg = _route(self.ctx, building, c, self.cap)
                    if leg is not None and (best is None or leg.energy < best):
                        best = leg.energy
                r = best if best is not None else self.cap
            self._reserve[building] = r
        return r

    def reserve2(self, charger):
        """Battery needed to get from `charger` to the nearest OTHER charger (the margin for CHARGER_MARGIN)."""
        r = self._reserve2.get(charger)
        if r is None:
            best = None
            for c in self.chargers:
                if c != charger:
                    leg = _route(self.ctx, charger, c, self.cap)
                    if leg is not None and (best is None or leg.energy < best):
                        best = leg.energy
            r = best if best is not None else 0          # only one charger: nothing to fall back to
            self._reserve2[charger] = r
        return r

    def safe_reserve(self, building):
        """Plan B16: battery needed at `building` to reach a charger and, if that one is gone, go on to another one."""
        r = self._safe_res.get(building)
        if r is None:
            if building in self.ctx.campus.chargers:
                r = self.reserve2(building)
            else:
                best = None
                for c in self.chargers:
                    leg = _route(self.ctx, building, c, self.cap)
                    if leg is not None:
                        e = leg.energy + self.reserve2(c)
                        if best is None or e < best:
                            best = e
                r = best if best is not None else self.cap
            self._safe_res[building] = r = max(r, self.reserve(building))
        return r

    def _safe_stop(self, frm, c, leg):
        """True if arriving at charger c by `leg` (from building frm) keeps the margin. Already there: safe."""
        return (not self.margin) or frm == c or leg.end_battery >= self.reserve2(c)

    def _enough(self, route, stops, need):
        """Plan B5: the battery needed at stops[0] to drive to the other stops in turn and arrive at the last one with
        `need`. None if even a full battery needs another charging stop on the way."""
        bat, used = self.cap, 0
        for a, b in zip(stops, stops[1:]):
            leg = route(a, b, bat)
            if leg is None or any(x and x[0] == "charge" for x in leg.plan):
                return None
            used += leg.energy
            bat = leg.end_battery
        return int(used + need)

    def resp_viol(self, seq):
        """Plan B15: by how many orders this list breaks the responder's limit (0 = allowed)."""
        old = sum(1 for o in seq if o in self.resp_old)
        return max(0, old - RESP_K) + sum(1 for o in seq if o in self.resp_bad)

    def _options(self, at, bat, order):
        """All (start, way) pairs of the template's try_order, without the clock.
        """
        key = (at, bat, order.id)
        opts = self._opts.get(key)
        if opts is not None:
            return opts
        route, cap, tc = (lambda a, b, bat: _route(self.ctx, a, b, bat)), self.cap, self.tc
        need = self.reserve(order.dropoff)
        b16 = PLAN_B16 and self.margin and self.dynamic             # static days plan as before
        goal = self.safe_reserve(order.dropoff) if b16 and B16_GOAL else need    # plan B16: wanted at the dropoff; `need` is the must
        # option = (before_tasks, task, work0, leg1_time, secs, end_battery, debt, q0, q1)
        #   debt   = charging seconds a partial charge leaves for later (plan B5; 0 for a full charge)
        #   q0, q1 = (charger, seconds until the robot gets there, charging seconds) before / after the pickup, or None
        starts = [((), at, bat, 0, True, 0, None)]
        partial = []
        for c in self.chargers:
            to_c = route(at, c, bat)
            if to_c is not None:
                dur = (cap - to_c.end_battery) * tc
                safe = self._safe_stop(at, c, to_c)
                starts.append(((("charge", c, cap),), c, cap, to_c.time + dur, safe, 0, (c, to_c.time, dur)))
                if PLAN_B5:
                    lvl = self._enough(route, (c, order.pickup, order.dropoff), goal)
                    if lvl is not None and to_c.end_battery < lvl < cap:
                        dur = (lvl - to_c.end_battery) * tc
                        partial.append(((("charge", c, lvl),), c, lvl, to_c.time + dur, safe, (cap - lvl) * tc,
                                        (c, to_c.time, dur)))
        def inner(leg):                                     # the router added its own charging stop on this leg
            return any(x and x[0] == "charge" for x in leg.plan)

        def expand(starts, partial):
            """All ways for these starts, as (risk, option). risk = (risky stops and legs, 1 if less than `goal` is left)."""
            out = []
            for k, (before, a, b, work0, safe0, debt0, q0) in enumerate(starts + partial):
                leg1 = route(a, order.pickup, b)
                if leg1 is None:
                    continue
                risk1 = (0 if safe0 else 1) + (b16 and inner(leg1))
                ways = []
                leg2 = route(order.pickup, order.dropoff, leg1.end_battery)
                if leg2 is not None and leg2.end_battery >= need:
                    ways.append((("deliver", order.id), leg2.time, leg2.end_battery, b16 and inner(leg2), 0, None))
                for c in (self.chargers if k < len(starts) else ()):   # a partial charge first: only straight on
                    to_c = route(order.pickup, c, leg1.end_battery)
                    to_d = route(c, order.dropoff, cap)
                    if to_c is not None and to_d is not None and to_d.end_battery >= need:
                        dur = (cap - to_c.end_battery) * tc
                        bad = 0 if self._safe_stop(order.pickup, c, to_c) else 1
                        ways.append((("deliver", order.id, c, cap), to_c.time + dur + to_d.time, to_d.end_battery,
                                     bad + (b16 and inner(to_d)), 0, (c, to_c.time, dur)))
                        if PLAN_B5:
                            lvl = self._enough(route, (c, order.dropoff), goal)
                            if lvl is not None and to_c.end_battery < lvl < cap:
                                to_d = route(c, order.dropoff, lvl)
                                if to_d is not None and to_d.end_battery >= need:
                                    dur = (lvl - to_c.end_battery) * tc
                                    ways.append((("deliver", order.id, c, lvl), to_c.time + dur + to_d.time,
                                                 to_d.end_battery, bad, (cap - lvl) * tc, (c, to_c.time, dur)))
                for task, secs, end_battery, risk2, debt1, q1 in ways:
                    risk = (int(risk1 + risk2), int(end_battery < goal))
                    if not b16:
                        risk = (int(risk[0] > 0), 0)
                    out.append((risk, (before, task, work0, leg1.time, secs, end_battery, debt0 + debt1, q0, q1)))
            return out

        found = expand(starts, partial)
        if b16 and found and min(f[0][0] for f in found) > 0:   # nothing safe: two planned full charges before the pickup
            two = []
            for before, c1, _, work1, safe1, _, _ in starts[1:]:
                for c2 in (self.chargers if safe1 else ()):
                    leg = route(c1, c2, cap) if c2 != c1 else None
                    if leg is not None and not inner(leg) and self._safe_stop(c1, c2, leg):
                        dur = (cap - leg.end_battery) * tc
                        two.append((before + (("charge", c2, cap),), c2, cap, work1 + leg.time + dur, True, 0,
                                    (c2, work1 + leg.time, dur)))
            found += expand(two, [])
        low = min((f[0] for f in found), default=None)
        opts = tuple(o for risk, o in found if risk == low)     # keep the margin when we can, never drop the order
        self._opts[key] = opts
        return opts

    def best(self, now, order):
        """Same answer as the template's try_order(ctx, day, now, order), plus the score.
        Returns (tasks, after, t_drop, work, score, wait) or None.
        On dynamic days the score also contains wait_pen * (seconds waiting at the pickup for the release)."""
        at, bat, t = now
        S, alpha, pen = self.S, self.alpha, self.wait_pen
        later = 0.0 if self.eager else alpha                # plan B5: energy not charged now must be charged later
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
                best = (score, before, task, end_battery, t_drop, work, wait, t_pick, q0, q1)
        if best is None:
            return None
        score, before, task, end_battery, t_drop, work, wait, t_pick, q0, q1 = best
        item = None
        if PLAN_B8:                                         # what queue_cost() needs; charger -1 = no stop
            c0, t0, d0 = (q0[0], t + q0[1], q0[2]) if q0 and q0[2] > 0 else (-1, 0, 0)
            c1, t1, d1 = (q1[0], t_pick + q1[1], q1[2]) if q1 and q1[2] > 0 else (-1, 0, 0)
            item = (c0, t0, d0, wait, c1, t1, d1, t_drop, order.deadline, order.weight)
        return list(before) + [task], (order.dropoff, end_battery, t_drop), t_drop, work, score, wait, item


def greedy_seqs(ev, robots_now, orders):
    """The template's greedy, returning order lists instead of task lists."""
    seqs = {rid: [] for rid in robots_now}
    now = dict(robots_now)
    for o in sorted(orders, key=lambda o: o.deadline):
        best = None
        for rid in now:
            r = ev.best(now[rid], o)
            if r is None:
                continue
            if best is None or r[4] < best[0]:
                best = (r[4], rid, r[1])
        if best is not None:
            _, rid, after = best
            seqs[rid].append(o.id)
            now[rid] = after
    return seqs


# ---------------------------------------------------------------------------------- per-robot decoding
class RobotTrack:
    """Prefix states of one robot: states[i] = robot state before its i-th order, cum[i] = score of orders < i."""
    __slots__ = ("items", "seq", "states", "cum", "extra")

    def __init__(self, seq, states, cum):
        self.seq, self.states, self.cum = seq, states, cum
        self.items = ()                                     # plan B8: charging stops and deliveries, per order
        self.extra = 0.0                                    # plan B6: availability cost of this robot's plan

    @property
    def total(self):
        return self.cum[-1] + self.extra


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
        now = r[1]
        acc += r[4]
        states.append(now)
        cum.append(acc)
        items.append(r[6])
    tr = RobotTrack(seq, states, cum)
    tr.items = items
    if ev.avail_on:
        tr.extra = ev.avail_cost(states[-1][2])
    return tr


def plan_from_seqs(ev, orders, robots_now, seqs):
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
            total += r[5]
    return total


def estimate(ev, orders, robots_now, seqs):
    tracks = [decode_robot(ev, orders, robots_now[rid], seq) for rid, seq in seqs.items()]
    total = 0.0
    for t in tracks:
        total += t.total
    return total + queue_cost(tracks) if PLAN_B8 and total < INF else total


# ---------------------------------------------------------------------------------- plans B8 and B15
def queue_cost(tracks):
    """Plan B8: extra weighted lateness because robots wait for each other at chargers (first come, first served).
    Every robot is decoded as if chargers were always free; here the charging stops of all robots are put on one
    timetable per charger. A wait delays the robot's later stops and deliveries; waiting for a release absorbs delay.
    Not seen: charging inside a router leg, and robots still charging in their current task at a replan()."""
    stops = []
    for r, t in enumerate(tracks):
        for it in t.items:
            if it[0] >= 0:
                stops.append((it[1], r, it[0], it[2]))
            if it[4] >= 0:
                stops.append((it[5], r, it[4], it[6]))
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
        it = tracks[r].items[i]
        c, dur = (it[0], it[2]) if ph == 0 else (it[4], it[6])
        start = max(t, free.get(c, t))
        free[c] = start + dur
        cost, i, ph, d, t = walk(r, i, ph + 1, d + start - t)
        total += cost
        if i >= 0:
            heapq.heappush(heap, (t, r, i, ph, d))
    return total


def _set_responder(ev, known, robots_now, now, orders):
    """Plan B15: choose the responder and what it may hold. Dynamic days only, and only while orders can still arrive
    (until the last release seen). Orders that arrived during the day may go to any robot without a limit."""
    ev.resp = None
    if not PLAN_B15 or getattr(ev.day, "mode", "static") != "dynamic" or len(robots_now) < 2:
        return
    if max([o.release for o in known] + [0]) <= now:
        return
    pos = ev.ctx.campus.pos
    cx, cy = (sum(p[k] for p in pos.values()) / len(pos) for k in (0, 1))

    def key(rid):                                           # free soonest; at the start of the day: nearest the centre
        x, y = pos[robots_now[rid][0]]
        return robots_now[rid][2], math.hypot(x - cx, y - cy), rid

    resp = min(robots_now, key=key)
    if RESP_MODE == "fixed":
        if now <= 0:
            _PREV["resp"] = resp
        if _PREV.get("resp") in robots_now:
            resp = _PREV["resp"]
    ev.resp = resp
    ev.resp_old = {oid for oid, o in orders.items() if o.known_at <= 0}
    ev.resp_bad = set()
    if RESP_LIMIT is not None:                              # work score = how long the order keeps the responder busy
        score = {}
        for oid in ev.resp_old:
            r = ev.best(robots_now[resp], orders[oid])
            score[oid] = INF if r is None else r[2] - robots_now[resp][2]
        if RESP_LIMIT == "third":
            short = set(sorted(score, key=lambda o: (score[o], o))[:math.ceil(len(score) / 3)])
        else:
            short = {o for o in score if score[o] <= RESP_LIMIT}
        ev.resp_bad = ev.resp_old - short


def _resp_fix(ev, orders, robots_now, seqs):
    """Plan B15: make a starting plan keep the responder's limit: move the orders it may not hold to the cheapest place
    of another robot. An order that fits nowhere else stays with the responder."""
    if ev.resp is None or not ev.resp_viol(seqs.get(ev.resp, [])):
        return seqs
    out = {rid: list(seqs.get(rid, [])) for rid in robots_now}
    keep, move, old = [], [], 0
    for o in out[ev.resp]:
        if o in ev.resp_bad or (o in ev.resp_old and old >= RESP_K):
            move.append(o)
        else:
            keep.append(o)
            old += o in ev.resp_old
    out[ev.resp] = keep
    for o in move:
        best = None
        if ev.ctx.time_left() > 1.0:
            for rid in robots_now:
                if rid == ev.resp:
                    continue
                base = decode_robot(ev, orders, robots_now[rid], out[rid])
                for j in range(len(out[rid]) + 1):
                    d = decode_robot(ev, orders, robots_now[rid], out[rid][:j] + [o] + out[rid][j:], base, j).total
                    d -= base.total
                    if d < INF and (best is None or d < best[0]):
                        best = (d, rid, j)
        if best is None:
            out[ev.resp].append(o)
        else:
            out[best[1]].insert(best[2], o)
    return out


# ---------------------------------------------------------------------------------- annealing
def _propose(rng, seqs, rids, cross_p=0.0):
    """Returns {rid: (new_seq, first_changed_index)} or None."""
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
    if k < 0.45:                                            # relocate one order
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
    if k < 0.75:                                            # swap two orders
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
    if k < 0.87:                                            # 2-opt: reverse a segment of one robot
        a = rng.choice(nonempty)
        n = len(seqs[a])
        if n < 2:
            return None
        i, j = sorted(rng.sample(range(n), 2))
        s = seqs[a][:]
        s[i:j + 1] = reversed(s[i:j + 1])
        return {a: (s, i)}
    a = rng.choice(nonempty)                                # or-opt: move a block of 2-3 orders
    n = len(seqs[a])
    L = rng.choice((2, 3))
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


def anneal(ctx, ev, orders, robots_now, start_seqs, iters, min_left, rng, log_name=None, log_x0=0, time_budget=INF):
    """Simulated annealing over the robots' order lists, at most `iters` iterations and `time_budget` CPU seconds.
    Progress = the larger of (iterations done / iters) and (time used / time_budget); the temperature falls with the
    progress and the run ends at 100%. On a fast machine the iterations finish first, so progress = it / iters
    exactly (deterministic for a given seed). On a slow machine the clock leads, and the run still cools down fully
    instead of being cut off while still hot."""
    rids = list(robots_now)
    tracks = {rid: decode_robot(ev, orders, robots_now[rid], start_seqs.get(rid, [])) for rid in rids}
    cur, cur_q = sum(t.total for t in tracks.values()), 0.0
    if PLAN_B8 and cur < INF:
        cur_q = queue_cost(list(tracks.values()))
        cur += cur_q
    best, best_seqs = cur, {r: tracks[r].seq[:] for r in rids}
    if cur == INF or iters <= 0:
        return best_seqs, best, 0
    if log_name:
        ctx.log.point(log_name, log_x0, best)
    T0 = max(1.0, cur * 0.02)
    left0 = ctx.time_left()
    timed = time_budget < INF and left0 < INF
    tfrac = 0.0                                             # share of the time budget used (updated every 64 its)
    it = 0
    for it in range(1, iters + 1):
        if (it & 63) == 0:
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
        T = T0 * (1 - progress) + 1e-3
        prop = _propose(rng, {r: tracks[r].seq for r in rids}, rids, ev.cross_p)
        if prop is None:
            continue
        if ev.resp in prop and ev.resp_viol(prop[ev.resp][0]) > ev.resp_viol(tracks[ev.resp].seq):
            continue                                        # plan B15: the move breaks the responder's limit
        new_tracks, delta = {}, 0.0
        for rid, (seq, i) in prop.items():
            nt = decode_robot(ev, orders, robots_now[rid], seq, tracks[rid], i)
            new_tracks[rid] = nt
            delta += nt.total - tracks[rid].total
        if delta == INF or delta != delta:                  # infeasible (or INF - INF)
            continue
        if PLAN_B8:                                         # same rule, with the random number drawn first, so a
            limit = -T * math.log(1.0 - rng.random())       # hopeless move is dropped before the timetable
            accept = delta - cur_q <= limit
            if accept:
                new_q = queue_cost([new_tracks.get(r) or tracks[r] for r in rids])
                delta += new_q - cur_q
                accept = delta <= limit
        else:
            accept = delta <= 0 or rng.random() < math.exp(-delta / T)
        if accept:
            if PLAN_B8:
                cur_q = new_q
            tracks.update(new_tracks)
            cur += delta
            if cur < best - 1e-9:
                best = cur
                best_seqs = {r: tracks[r].seq[:] for r in rids}
                if log_name:
                    ctx.log.point(log_name, log_x0 + it, best)
    # recompute exactly (cur accumulates float rounding)
    return best_seqs, estimate(ev, orders, robots_now, best_seqs), it


def _variants(ctx, ev):
    """Evaluator variants for the final choice (V3 + A4: with and without the charger margin; ctx.simulate picks)."""
    out = []
    if ev.margin and (NO_MARGIN_CHOICE or not ev.dynamic):   # static + dynamic (A4). 100 seeds: static 0 losses to baseline; dynamic total -6.7%, losses 8 -> 4
        v = Evaluator(ctx, ev.day, margin=False, wait_pen=ev.wait_pen)
        v.avail_on, v.now, v.W, v.lam = ev.avail_on, ev.now, ev.W, ev.lam
        out.append((" [no margin]", v))
    if PLAN_B5:     # also try "always charge only what is needed": the search sees one order at a time, so it cannot
        v = Evaluator(ctx, ev.day, margin=ev.margin, wait_pen=ev.wait_pen)   # see that a short stop helps the next
        v._reserve, v._reserve2, v._opts = ev._reserve, ev._reserve2, ev._opts     # same options, other choice
        v.eager = True
        for a in ("avail_on", "now", "W", "lam"):
            if hasattr(ev, a):
                setattr(v, a, getattr(ev, a))
        out.append((" [partial charging]", v))
    return out


def search(ctx, ev, orders, robots_now, start_seqs_list, total_iters, restarts, min_left, state=None,
           log_name=None, labels=None):
    """Anneal from every start (restarts spread over them), then choose with ctx.simulate."""
    rng = ctx.rng
    labels = labels or ["start%d" % i for i in range(len(start_seqs_list))]
    start_seqs_list = [_resp_fix(ev, orders, robots_now, s) for s in start_seqs_list]       # plan B15
    cands = []
    for lab, s in zip(labels, start_seqs_list):
        cands.append((lab, s))
    per = max(1, total_iters // max(1, restarts))
    scored = [(estimate(ev, orders, robots_now, s), lab, s) for lab, s in zip(labels, start_seqs_list)]
    starts_sorted = [(lab, s) for e, lab, s in sorted(scored, key=lambda x: x[0]) if e < INF] \
        or [(labels[0], start_seqs_list[0])]
    for k in range(restarts):
        left = ctx.time_left()
        if left < min_left:
            break
        budget = (left - min_left) / (restarts - k)         # fair share of the remaining time: all restarts run
        lab0, s0 = starts_sorted[k % len(starts_sorted)]
        seqs, est, it = anneal(ctx, ev, orders, robots_now, s0, per, min_left, rng,
                               log_name=log_name and "%s (restart %d)" % (log_name, k), log_x0=0,
                               time_budget=budget)
        if VERBOSE:
            print("V2 restart %d: it=%d estimate=%.0f" % (k, it, est))
        cands.append(("search from %s" % lab0, seqs))
    # V3 portfolio: same lists, decoded by other evaluators (margin off = the lecturer's charging rule),
    # plus each variant's own greedy. Nothing is tuned per day: ctx.simulate picks.
    variants = [("", ev)] + [(n, v) for n, v in _variants(ctx, ev)]
    for vn, vev in variants[1:]:
        cands.append(("greedy" + vn, _resp_fix(ev, orders, robots_now,
                                               greedy_seqs(vev, robots_now, list(orders.values())))))
    seen, best = set(), None
    for (vn, vev) in variants:
      if ctx.time_left() < 0.5: break
      for name, seqs in cands:
          key = (vn,) + tuple((r, tuple(seqs.get(r, []))) for r in sorted(robots_now))
          if key in seen:
              continue
          seen.add(key)
          plan = plan_from_seqs(vev, orders, robots_now, seqs)
          try:
              cost = ctx.simulate(plan, state).cost if state is not None else ctx.simulate(plan).cost
          except Exception:
              cost = estimate(ev, orders, robots_now, seqs)
          rank = cost + ev.wait_pen * plan_wait(ev, orders, robots_now, seqs) if ev.wait_pen else cost
          if ev.avail_on:                                  # plan B6: the same availability cost in the final choice
              rank += sum(decode_robot(ev, orders, robots_now[r], seqs.get(r, [])).extra for r in robots_now)
          if VERBOSE:
              print("V2 candidate %s: simulated %.0f, rank %.0f" % (name, cost, rank))
          if best is None or rank < best[3]:
              best = (cost, plan, seqs, rank, name + vn)
    if len(_STATS["winners"]) < 1000:
        _STATS["winners"].append(best[4])
    return best[:3]


# ---------------------------------------------------------------------------------- the two functions you submit
def _greedy_plan(ctx, day, robots_now, order_list):
    """The template's greedy plan (fallback). Also remembers its lists for the next replan's warm start."""
    ev = Evaluator(ctx, day)
    orders = {o.id: o for o in order_list}
    seqs = greedy_seqs(ev, robots_now, order_list)
    _PREV["seqs"] = seqs
    return plan_from_seqs(ev, orders, robots_now, seqs)


def _schedule(day, ctx):
    ev = Evaluator(ctx, day)
    robots_now = {r.id: (r.start, r.battery, 0) for r in day.robots}
    ks = known_orders(day)
    orders = {o.id: o for o in ks}
    _set_responder(ev, ks, robots_now, 0, orders)
    if getattr(day, "mode", "static") == "dynamic":
        _set_avail(ev, ks, 0)
    g = greedy_seqs(ev, robots_now, ks)
    cost, plan, seqs = search(ctx, ev, orders, robots_now, [g],
                              SCHEDULE_ITERS_PER_ORDER * max(1, len(ks)), SCHEDULE_RESTARTS, SCHEDULE_MIN_LEFT,
                              log_name="best cost")
    _PREV["seqs"] = seqs
    ctx.log.note("schedule: simulated cost %.1f" % cost)
    return plan


def schedule(day, ctx):
    try:
        return _schedule(day, ctx)
    except Exception as ex:                                  # never crash: fall back to the greedy plan
        ctx.log.note("schedule failed (%s: %s) - greedy plan" % (type(ex).__name__, ex))
        robots_now = {r.id: (r.start, r.battery, 0) for r in day.robots}
        return _greedy_plan(ctx, day, robots_now, known_orders(day))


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


def _robots_now(state):
    """Robots we can plan for: not stranded, free_* already include down_until (the engine folds it in)."""
    return {r.id: (r.free_building, r.free_battery, r.free_at)
            for r in state.robots if not r.stranded and r.free_at is not None}


def _replan(state, event, ctx):
    day = ctx.day
    ev = Evaluator(ctx, day)
    robots_now = _robots_now(state)
    pending = [state.orders[oid] for oid in state.pending]
    orders = {o.id: o for o in pending}
    _set_responder(ev, list(state.orders.values()), robots_now, state.time, orders)
    if getattr(day, "mode", "static") == "dynamic":
        _set_avail(ev, state.orders.values(), state.time)
    starts, labels = [greedy_seqs(ev, robots_now, pending)], ["rebuild (greedy)"]
    w = _warm_start(ctx, ev, orders, robots_now, REPLAN_MIN_LEFT + 1.0)
    if w is not None:
        starts.append(w)
        labels.append("repair (old plan)")
    cost, plan, seqs = search(ctx, ev, orders, robots_now, starts,
                              REPLAN_ITERS_PER_ORDER * max(1, len(pending)) * REPLAN_RESTARTS // 2, REPLAN_RESTARTS,
                              REPLAN_MIN_LEFT, state,
                              labels=labels)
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
        return _greedy_plan(ctx, ctx.day, _robots_now(state), [state.orders[oid] for oid in state.pending])
    except Exception:
        # last resort: keep what every usable robot is already doing
        return {r.id: list(r.tasks) for r in state.robots if not r.stranded}
