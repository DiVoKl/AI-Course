"""
team08_b.py - project part B, team 08.  The robots drive with our part A router (team08.py).

schedule() on a static day:
  state   = for every robot, the ordered list of its order ids (assignment + order).
  decoder = derives the charging for a sequence (direct / charge to full before the pickup / stop at a charger
            on the way), with the router-based reserve at every dropoff; estimates the cost without queues.
  search  = simulated annealing on the fast, incremental estimate (+ approximate charger-queue penalty), then
            hill climbing on the EXACT cost (ctx.simulate). Start: our insertion plan (also the safety net).
  safety  = the returned plan is simulated (no stranded robot); every known order is always in the plan
            (a cheap rule completes it if time runs out). Hard time guards via ctx.time_left().
schedule() on a dynamic day: the same search, plus a penalty for waiting for a release INSIDE a task (a robot
            committed early to a far release cannot be taken back by replan) - WAIT_W, measured in EXPERIMENTS.md.
replan():   a cheap valid plan first (old tasks + missing orders by try_order), then repair (cheapest insertion)
            + SA + hill climbing on ctx.simulate(plan, state), with the same wait penalty. Every pending order is
            always in the returned plan; never crashes (falls back to the cheap plan).

Everything that depends on the campus or the day (capacity, charge time, chargers, robots, orders, service
time, alpha) is read from ctx / day at run time. Randomness: ctx.rng only. Stop by ctx.time_left() only.
"""
import math

PART_A_FILE = "team08.py"
CONTRACT = {"improve": 0.5}

INF = float("inf")
_CUT = [0.0]                 # seconds hidden from schedule() by TIME_SCALE (0 outside schedule())


def _left(ctx):
    """ctx.time_left(), minus the part that TIME_SCALE hides (to test what happens on a slower machine)."""
    return ctx.time_left() - _CUT[0]


MISS_RANK = 1e9              # ranking only: any complete plan beats any plan that misses a known order

# ---------------------------------------------------------------------------------- tunables (no campus numbers)
TIME_SCALE = 1.0             # TEST KNOB: < 1 gives schedule() only this share of its time (a slower machine). Keep 1.0
CHEAP_AT = 3.0               # insertion: when _left() < SAFETY_SCHEDULE + CHEAP_AT, switch to the cheap rule
HARD_STOP = 0.5              # the cheap rule may call the router until _left() is this low (completeness first)
SAFETY_SCHEDULE = 4.0        # schedule(): stop when ctx.time_left() is below this (seconds)
FINAL_CHECK = 1.5            # extra seconds kept for the final ctx.simulate checks
SIM_EVERY = 1.0              # seconds between exact checks of the search's best plan
KEEP = 1.01                  # decoder: a unit left in the battery is worth KEEP x its charging work (alpha * charge_time)
LEVELS = "full"              # charge levels the decoder tries: "min", "full" or "both" (min, next order, full).
                             # Test switch - final "full" (measured best, EXPERIMENTS.md)
VIA_K = 3                    # chargers tried "on the way" per order: the VIA_K with the shortest air detour
PRE_K = 4                    # chargers tried "before the pickup": the PRE_K with the shortest air detour
                             # (both only choose CANDIDATES; times, energies and the reserve come from the router.
                             #  The slow pass, used when nothing works, tries all chargers.)
QUEUE_W = 1.0                # weight of the approximate charger-queue penalty in the estimate (0 = ignore queues)
USE_BASELINE_GREEDY = False  # True: also run the baseline greedy first as a safety net. Measured (EXPERIMENTS.md, v4):
                             # it takes 7.5-58 s CPU on hidden days and leaves the search too little time -> off.
WAIT_W = 0.3                 # dynamic days: cost per second a robot waits for a release INSIDE a task (it cannot be
WAIT_GRACE = 120             # taken back by replan) beyond WAIT_GRACE seconds. 0 on static days.
DYN_SCHEDULE = "sa"          # schedule() on a dynamic day: "sa" (search + wait penalty, FINAL) or "greedy" (test switch:
                             # the baseline greedy, used before the wait penalty existed - off)
REPLAN_SAFETY = 1.5          # replan(): no new work when ctx.time_left() is below this (seconds)
REPLAN_POLISH = 0.4          # replan(): share of the search time for hill climbing on simulate(plan, state)
POLISH = 0.25                # share of the search time for the last phase: hill climbing on the EXACT cost (simulate)
POLISH_FILTER = 1.05         # in that phase, simulate a move only if its estimate is at most this x the current one
SLOW_CALLS = 30              # at most this many NEW router calls in one slow decoder step
NEAR_POS = 0.8               # share of insertions placed near the order's place in release-time order


# ---------------------------------------------------------------------------------- baseline helpers (kept as is)
def known_orders(day):
    """Orders known at the start of the day."""
    return [o for o in day.orders if o.known_at == 0]


def reserve(ctx, building):
    """Battery needed to get from `building` to the nearest charger (so a robot never gets stuck there)."""
    if building in ctx.campus.chargers:
        return 0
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

    starts = [([], at, bat, t, 0)]               # (tasks before, building, battery, time, work so far)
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
                best = (score, before + [task], (order.dropoff, end_battery, t_drop), t_drop, work)
    return None if best is None else best[1:]


def greedy(ctx, day, robots_now, orders):
    """The baseline greedy: orders by deadline, each to the robot that delivers it with the smallest cost."""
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


def greedy_bounded(ctx, day, robots_now, orders, stop_at):
    """Exactly the baseline greedy(), but it stops when ctx.time_left() < stop_at (checked between orders).
    Returns (plan, finished). If finished, the plan is the same as greedy() returns; if not, it holds the orders
    planned so far (better than nothing in an emergency)."""
    plan = {rid: [] for rid in robots_now}
    now = dict(robots_now)
    for o in sorted(orders, key=lambda o: o.deadline):
        if _left(ctx) < stop_at:
            return plan, False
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
    return plan, True


# ---------------------------------------------------------------------------------- the decoder
class Decoder:
    """Turns a sequence of order ids for one robot into tasks, choosing the charging, and estimates the cost
    (weighted lateness + alpha * work) WITHOUT charger queues.

    Fast path: full-battery routes route(a, b, capacity). If such a route has no charge action and its energy
    E <= b, it is also the fastest route from battery b (every plan possible from b is possible from a full
    battery, and this one is possible from b), so its time is exact and the battery at the end is b - E.
    Rare long legs that need charging even from a full battery are asked from the router with the real battery."""

    def __init__(self, ctx, day, orders, levels=None):
        self.ctx, self.router = ctx, ctx.router
        cam = ctx.campus
        self.cap, self.tc = cam.capacity, cam.charge_time
        self.chargers = sorted(cam.chargers)
        self.S, self.alpha = day.service_time, day.alpha
        self.orders = {o.id: o for o in orders}
        self.levels = LEVELS if levels is None else levels
        self.keep = self.alpha * self.tc * KEEP    # value of a unit left in the battery (x its charging work)
        self._leg, self._go, self._res, self._od = {}, {}, {}, {}
        self._va, self._pk = {}, {}
        self.wide = False          # True: fast routes, but all chargers as candidates
        self.wait_w = 0.0          # dynamic days: cost per second of waiting at a pickup beyond wait_grace
        self.wait_grace = WAIT_GRACE
        self.cam = cam             # the campus these routes belong to (it may change during the day)
        self.pos = cam.pos
        self.slow = False          # True: also let the router charge inside a leg when the battery is too low
        self.stop_at = 0.0         # no NEW router call when ctx.time_left() is below this (hard time guard)
        self.refused = 0           # how many router calls were refused (time guard / slow budget)
        self.slow_budget = 0

    def _may_call(self):
        """Hard time guard: refuse a NEW router call (a cold route costs ~3-13 ms) once _left() < stop_at.
        Cached routes are always used; a sequence that needed a refused route decodes as infeasible (INF)."""
        if _left(self.ctx) < self.stop_at:
            self.refused += 1
            return False
        return True

    # ---- routes
    def leg(self, a, b):
        """(time, energy, simple, end battery) of the full-battery route; simple = it has no charge action."""
        k = (a, b)
        v = self._leg.get(k, 0)
        if v == 0:
            if a == b:
                v = (0, 0, True, self.cap)
            else:
                if not self._may_call():
                    return None                      # not cached: may be asked again when there is time
                lg = self.router.route(a, b, self.cap)
                v = None if lg is None else (lg.time, lg.energy, not any(x[0] == "charge" for x in lg.plan),
                                             lg.end_battery)
            self._leg[k] = v
        return v

    def energy(self, a, b):
        v = self.leg(a, b)
        return v[1] if v is not None and v[2] else INF

    def go(self, a, b, bat):
        """(time, battery at b) when driving a -> b with `bat`, exactly as the simulator will, or None."""
        v = self.leg(a, b)
        if v is None:
            return None
        if v[2] and (v[1] <= bat or not self.slow):
            return (v[0], bat - v[1]) if v[1] <= bat else None
        if bat == self.cap:
            return (v[0], v[3])                      # a long leg from a full battery: the cached route itself
        if not self.slow:
            return None                              # fast pass: no new router calls with odd batteries
        k = (a, b, bat)
        r = self._go.get(k, 0)
        if r == 0:
            if self.slow_budget <= 0 or not self._may_call():
                self.refused += 1
                return None
            self.slow_budget -= 1
            lg = self.router.route(a, b, bat)
            r = None if lg is None else (lg.time, lg.end_battery)
            self._go[k] = r
        return r

    def reserve(self, b):
        """Battery to keep at b: energy of the router's route to the nearest charger (same as the baseline)."""
        v = self._res.get(b)
        if v is None:
            r0 = self.refused
            if b in self.chargers:
                v = 0
            else:
                v = self.cap
                for c in self.chargers:
                    x = self.leg(b, c)
                    if x is not None and x[1] < v:
                        v = x[1]
            if self.refused == r0:                   # a refused route can only make v larger (safe), but
                self._res[b] = v                     # then it is not stored
        return v

    def od(self, oid):
        v = self._od.get(oid)
        if v is None:
            r0 = self.refused
            o = self.orders[oid]
            p, d = o.pickup, o.dropoff
            rd = self.reserve(d)
            P = self.pos
            near = sorted((c for c in self.chargers if c != p),
                          key=lambda c: (math.dist(P[p], P[c]) + math.dist(P[c], P[d]), c))
            vias = []
            for c in near:
                if len(vias) >= VIA_K:
                    break
                if self.leg(c, d) is not None and self.energy(c, d) + rd <= self.cap and self.leg(p, c) is not None:
                    vias.append((c, self.energy(c, d) + rd))
            v = (p, d, o.release, o.deadline, o.weight, rd, vias, self.energy(p, d), near)
            if self.refused == r0:
                self._od[oid] = v
        return v

    def _vias_all(self, oid, p, d, rd, near):
        v = self._va.get(oid)
        if v is None:
            r0 = self.refused
            v = [(c, self.energy(c, d) + rd) for c in near
                 if self.leg(p, c) is not None and self.leg(c, d) is not None]
            if self.refused == r0:
                self._va[oid] = v
        return v

    def _pre(self, at, p):
        """The PRE_K chargers with the shortest air detour at -> c -> p (candidates for charging first)."""
        k = (at, p)
        v = self._pk.get(k)
        if v is None:
            P = self.pos
            v = sorted(self.chargers, key=lambda c: (math.dist(P[at], P[c]) + math.dist(P[c], P[p]), c))[:PRE_K]
            self._pk[k] = v
        return v

    def _lv(self, need, bc, extra):
        """Charge levels to try when `need` units are needed and the robot has `bc` at the charger."""
        cap = self.cap
        if need == INF or self.levels == "full":
            out = [cap]
        elif self.levels == "min":
            out = [need]
        else:
            out = [need, cap]
            if extra is not None and need + extra < cap:
                out.append(need + extra)
        return [L for L in out if bc < L <= cap]

    def _extra(self, d, nxt):
        """Energy for the next order too (go to its pickup, deliver it, keep its reserve) - a charge level option."""
        if nxt is None or self.levels != "both":
            return None
        n = self.od(nxt)
        e = self.energy(d, n[0]) + n[7] + n[5] - self.reserve(d)
        return e if e < INF else None

    def step(self, at, bat, t, oid, nxt):
        """Best way for a robot at (at, bat, t) to deliver order oid next.
        Returns (score, tasks, battery after, time after, work, weighted lateness) or None.
        If nothing works with the fast routes, tries again letting the router charge inside legs (like the
        baseline's try_order does)."""
        r = self._step(at, bat, t, oid, nxt)
        if r is None:                                    # 2nd try: still fast routes, but all chargers
            self.wide = True
            try:
                r = self._step(at, bat, t, oid, nxt)
            finally:
                self.wide = False
        if r is None:                                    # 3rd try: let the router charge inside legs
            self.slow = True
            self.slow_budget = SLOW_CALLS
            try:
                r = self._step(at, bat, t, oid, nxt)
            finally:
                self.slow = False
        return r

    def _step(self, at, bat, t, oid, nxt):
        p, d, rel, dl, w, rd, vias, epd, near = self.od(oid)
        if self.slow or self.wide:
            vias = self._vias_all(oid, p, d, rd, near)
            pre = self.chargers
        else:
            pre = self._pre(at, p)
        S, tc, go = self.S, self.tc, self.go
        extra = self._extra(d, nxt)
        opts = []    # (tasks, t_drop, end battery, work, charging sessions (charger, arrive, secs), wait at the pickup)
        r1 = go(at, p, bat)
        if r1 is not None:
            a1 = t + r1[0]
            tp = max(a1, rel) + S
            wt = rel - a1
            b1 = r1[1]
            z = go(p, d, b1)
            if z is not None and z[1] >= rd:
                opts.append(([("deliver", oid)], tp + z[0] + S, z[1], r1[0] + z[0] + 2 * S, (), wt))
            for c, need in vias:
                x = go(p, c, b1)
                if x is None:
                    continue
                for L in self._lv(need, x[1], extra):
                    y = go(c, d, L)
                    if y is None or y[1] < rd:
                        continue
                    ch = (L - x[1]) * tc
                    opts.append(([("deliver", oid, c, L)], tp + x[0] + ch + y[0] + S, y[1],
                                 r1[0] + x[0] + ch + y[0] + 2 * S, ((c, tp + x[0], ch),), wt))
        for c in pre:
            x = go(at, c, bat)
            if x is None:
                continue
            need = self.energy(c, p) + epd + rd
            if need > self.cap and need < INF:
                need = INF                               # cannot be done on one battery: only "full" is tried
            for L in self._lv(need, x[1], extra):
                y = go(c, p, L)
                if y is None:
                    continue
                z = go(p, d, y[1])
                if z is None or z[1] < rd:
                    continue
                ch = (L - x[1]) * tc
                a1 = t + x[0] + ch + y[0]
                tp = max(a1, rel) + S
                opts.append(([("charge", c, L), ("deliver", oid)], tp + z[0] + S, z[1],
                             x[0] + ch + y[0] + z[0] + 2 * S, ((c, t + x[0], ch),), rel - a1))
        if not opts:                                     # last resort: fill up at one or two chargers first,
            cap = self.cap                               # and maybe also on the way (all levels full)
            starts = []
            for c in self.chargers:
                x = go(at, c, bat)
                if x is not None:
                    ch = (cap - x[1]) * tc
                    starts.append(([("charge", c, cap)], c, t + x[0] + ch, x[0] + ch, ((c, t + x[0], ch),)))
            for tk1, c1, t1, w1, ss1 in list(starts):
                for c2 in self.chargers:
                    x = go(c1, c2, cap) if c2 != c1 else None
                    if x is not None:
                        ch = (cap - x[1]) * tc
                        starts.append((tk1 + [("charge", c2, cap)], c2, t1 + x[0] + ch, w1 + x[0] + ch,
                                       ss1 + ((c2, t1 + x[0], ch),)))
            for tk, c, t1, w1, ss in starts:
                y = go(c, p, cap)
                if y is None:
                    continue
                tp = max(t1 + y[0], rel) + S
                wt = rel - t1 - y[0]
                z = go(p, d, y[1])
                if z is not None and z[1] >= rd:
                    opts.append((tk + [("deliver", oid)], tp + z[0] + S, z[1], w1 + y[0] + z[0] + 2 * S, ss, wt))
                for c2, _need in vias:
                    x2 = go(p, c2, y[1])
                    y2 = go(c2, d, cap) if x2 is not None else None
                    if y2 is None or y2[1] < rd:
                        continue
                    ch2 = (cap - x2[1]) * tc
                    opts.append((tk + [("deliver", oid, c2, cap)], tp + x2[0] + ch2 + y2[0] + S,
                                 y2[1], w1 + y[0] + x2[0] + ch2 + y2[0] + 2 * S, ss + ((c2, tp + x2[0], ch2),),
                                 wt))
        best = None
        alpha, keep, ww, grace = self.alpha, self.keep, self.wait_w, self.wait_grace
        for tasks, td, eb, work, ss, wt in opts:
            late = w * (td - dl) if td > dl else 0
            wp = ww * (wt - grace) if ww and wt > grace else 0       # dynamic days only: long wait inside a task
            sc = late + alpha * work - keep * eb + wp
            if best is None or sc < best[0]:
                best = (sc, tasks, eb, td, work, late, ss, wp)
        return best

    def decode(self, robot, seq):
        """Returns (estimated cost, tasks, sessions, end state (building, battery, time), wait penalty) for one
        robot, or (INF, None, (), None, 0) if no safe way exists. The cost includes the wait penalty (0 on static days).
        sessions: (charger, arrival time, charging seconds, weight hurt by a delay there) - for the queue estimate.
        The weight hurt = weights of the orders from this one on that are late (a delay there makes them later)."""
        at, bat, t = robot
        tasks, cost = [], 0.0
        n = len(seq)
        od = self._od
        raw, lw = [], []
        wsum = 0.0
        for i, oid in enumerate(seq):
            r = self.step(at, bat, t, oid, seq[i + 1] if i + 1 < n else None)
            if r is None:
                return INF, None, (), None, 0.0
            _, tk, bat, t, work, late, ss, wp = r
            at = od[oid][1]
            tasks += tk
            cost += late + self.alpha * work + wp
            wsum += wp
            lw.append(od[oid][4] if late > 0 else 0)
            for x in ss:
                if x[2] > 0:
                    raw.append((x[0], x[1], x[2], i))
        if raw:
            after = [0] * (n + 1)
            for i in range(n - 1, -1, -1):
                after[i] = after[i + 1] + lw[i]
            raw = tuple((c, a, s, after[i]) for c, a, s, i in raw)
        return cost, tasks, tuple(raw), (at, bat, t), wsum


# ---------------------------------------------------------------------------------- the search
class Search:
    """The search over plans. A plan = one sequence of order ids per robot; the Decoder turns each sequence into
    tasks. estimate() = sum of the decoders' costs + approximate charger-queue penalty (fast, cached per
    sequence); exact() = ctx.simulate (charger queues, the true cost). Used by schedule() and by replan()."""

    def __init__(self, ctx, day, orders, starts, dec=None, state=None, wait_w=0.0):
        """orders: the orders to plan; starts: [(robot id, (building, battery, time when free))].
        dec: a decoder to reuse (its route caches); state: the replan state for ctx.simulate (None = start of day)."""
        self.ctx, self.day, self.state = ctx, day, state
        if dec is None:
            dec = Decoder(ctx, day, orders)
        else:
            dec.orders.update((o.id, o) for o in orders)
        dec.wait_w = wait_w
        self.dec = dec
        self.rel = {o.id: o.release for o in orders}
        self.rids = [rid for rid, _ in starts]
        self.starts = [s for _, s in starts]
        self.known = set(o.id for o in orders)
        self.cache = {}

    def rcost(self, i, seq):
        key = (i, tuple(seq))
        v = self.cache.get(key)
        if v is None:
            if len(self.cache) > 200000:
                self.cache.clear()
            r0 = self.dec.refused
            v = self.dec.decode(self.starts[i], seq)
            if self.dec.refused == r0:               # a result made while routes were refused is not stored
                self.cache[key] = v
        return v

    def estimate(self, seqs):
        vs = [self.rcost(i, s) for i, s in enumerate(seqs)]
        return sum(v[0] for v in vs) + queue_penalty([v[2] for v in vs])

    def plan_of(self, seqs):
        plan = {}
        for i, s in enumerate(seqs):
            tasks = self.rcost(i, s)[1]
            if tasks is None and s:                  # made under a stricter time guard: decode it again
                keep = self.dec.stop_at
                self.dec.stop_at = min(keep, HARD_STOP)
                try:
                    tasks = self.rcost(i, s)[1]
                finally:
                    self.dec.stop_at = keep
            plan[self.rids[i]] = list(tasks) if tasks is not None else None
        return plan

    def exact_seqs(self, seqs):
        """Exact cost of the plan of these sequences, plus the decoder's wait penalty (0 on static days)."""
        c, res = self.exact(self.plan_of(seqs))
        if c < INF and self.dec.wait_w:
            c += sum(self.rcost(i, s)[4] for i, s in enumerate(seqs))
        return c, res

    def exact(self, plan):
        """ctx.simulate cost. INF if a robot is stranded. A missed known order adds MISS_RANK, so a plan that
        misses an order is chosen only if no complete plan exists at all."""
        if any(v is None for v in plan.values()):
            return INF, None
        res = self.ctx.simulate(plan, self.state)
        if res.stranded:
            return INF, res
        return res.cost + MISS_RANK * sum(1 for oid in res.missed if oid in self.known), res

    def insertion(self):
        """Greedy with the decoder: orders by deadline, each appended to the robot where it adds least.
        Completeness first: when time is short it switches to a cheap rule (append to the robot that is free
        first, router-based reserve as always) and may then use the router until HARD_STOP.
        Returns (sequences, orders that no robot could take even so)."""
        dec = self.dec
        seqs = [[] for _ in self.starts]
        costs = [0.0] * len(seqs)
        ends = [s[2] for s in self.starts]
        unplaced = []
        todo = sorted(self.known, key=lambda k: dec.orders[k].deadline)
        t_begin = _left(self.ctx)
        for n_done, oid in enumerate(todo):
            left = _left(self.ctx)
            if n_done >= 3:        # adaptive: cheap only if the full rule cannot finish the rest in time
                per = (t_begin - left) / n_done
                cheap = left - SAFETY_SCHEDULE < 1.2 * per * (len(todo) - n_done)
            else:
                cheap = left < SAFETY_SCHEDULE + CHEAP_AT
            best = None
            if not cheap:
                for i in range(len(seqs)):
                    v = self.rcost(i, seqs[i] + [oid])
                    if v[0] < INF and (best is None or v[0] - costs[i] < best[0]):
                        best = (v[0] - costs[i], i, v)
            if best is None:                                  # cheap rule (or nothing worked): the robot free first
                keep = dec.stop_at
                dec.stop_at = HARD_STOP
                try:
                    for i in sorted(range(len(seqs)), key=lambda k: (ends[k], k)):
                        v = self.rcost(i, seqs[i] + [oid])
                        if v[0] < INF:
                            best = (0, i, v)
                            break
                finally:
                    dec.stop_at = keep
            if best is None:
                unplaced.append(oid)
                continue
            _, i, v = best
            seqs[i].append(oid)
            costs[i] = v[0]
            ends[i] = v[3][2]
        return seqs, unplaced

    def where(self, seq, oid):
        """Insertion position for oid in seq: mostly near its place in release-time order, sometimes anywhere."""
        rng = self.ctx.rng
        if rng.random() >= NEAR_POS or not seq:
            return rng.randrange(len(seq) + 1)
        r = self.rel[oid]
        k = sum(1 for x in seq if self.rel[x] < r)
        return max(0, min(len(seq), k + rng.randint(-2, 2)))

    def neighbour(self, seqs):
        """A random move. Returns {robot index: new sequence} or None."""
        rng = self.ctx.rng
        n = len(seqs)
        nonempty = [i for i in range(n) if seqs[i]]
        if not nonempty:
            return None
        u = rng.random()
        if u < 0.40:                                           # relocate one order
            i = rng.choice(nonempty)
            a = seqs[i][:]
            oid = a.pop(rng.randrange(len(a)))
            j = rng.randrange(n)
            if j == i:
                a.insert(self.where(a, oid), oid)
                return {i: a}
            b = seqs[j][:]
            b.insert(self.where(b, oid), oid)
            return {i: a, j: b}
        if u < 0.70:                                           # swap two orders
            i, j = rng.choice(nonempty), rng.choice(nonempty)
            a = seqs[i][:]
            x = rng.randrange(len(a))
            if i == j:
                if len(a) < 2:
                    return None
                y = rng.randrange(len(a))
                a[x], a[y] = a[y], a[x]
                return {i: a}
            b = seqs[j][:]
            y = rng.randrange(len(b))
            a[x], b[y] = b[y], a[x]
            return {i: a, j: b}
        if u < 0.85:                                           # 2-opt: reverse a segment
            i = rng.choice(nonempty)
            a = seqs[i][:]
            if len(a) < 3:
                return None
            x, y = sorted(rng.sample(range(len(a)), 2))
            a[x:y + 1] = a[x:y + 1][::-1]
            return {i: a}
        i = rng.choice(nonempty)                               # or-opt: move a block of 2-3 orders
        a = seqs[i][:]
        if len(a) < 3:
            return None
        k = rng.randint(2, min(3, len(a) - 1))
        x = rng.randrange(len(a) - k + 1)
        blk = a[x:x + k]
        del a[x:x + k]
        j = rng.randrange(n)
        if j == i:
            y = rng.randrange(len(a) + 1)
            a[y:y] = blk
            return {i: a}
        b = seqs[j][:]
        y = rng.randrange(len(b) + 1)
        b[y:y] = blk
        return {i: a, j: b}

    def anneal(self, seqs, stop_at):
        """SA on the estimate. Checks the best plan with ctx.simulate every SIM_EVERY seconds.
        Returns (best exact cost, best exact sequences, stats)."""
        ctx, rng = self.ctx, self.ctx.rng
        cur = [list(s) for s in seqs]
        cv = [self.rcost(i, s) for i, s in enumerate(cur)]
        cc = [v[0] for v in cv]
        cs = [v[2] for v in cv]
        qp = queue_penalty(cs)
        total = sum(cc) + qp
        best_est, best_seqs = total, [list(s) for s in cur]
        # starting temperature: from the typical size of a worsening move
        ups = []
        for _ in range(60):
            mv = self.neighbour(cur)
            if mv is None:
                continue
            d = sum(self.rcost(i, s)[0] - cc[i] for i, s in mv.items())
            if 0 < d < INF:
                ss = list(cs)
                for i, s in mv.items():
                    ss[i] = self.rcost(i, s)[2]
                d += queue_penalty(ss) - qp
            if 0 < d < INF:
                ups.append(d)
        T0 = 0.3 * (sum(ups) / len(ups)) if ups else 10.0
        T1 = T0 * 1e-3
        t_start = _left(ctx)
        span = max(1e-6, t_start - stop_at)
        it, acc, n_sims = 0, 0, 0
        ex_cost, ex_seqs = INF, None
        checked_est = None
        next_check = t_start - SIM_EVERY
        T = T0
        while True:
            it += 1
            if it % 10 == 0:
                left = _left(ctx)
                if left < stop_at:
                    break
                frac = min(1.0, (t_start - left) / span)
                T = T0 * (T1 / T0) ** frac
                if left < next_check and checked_est != best_est:
                    c, _ = self.exact_seqs(best_seqs)
                    n_sims += 1
                    checked_est = best_est
                    ctx.log.point("estimate of best", it, best_est)
                    if c < ex_cost:
                        ex_cost, ex_seqs = c, [list(s) for s in best_seqs]
                        ctx.log.point("best cost", it, ex_cost)
                    next_check = left - SIM_EVERY
            mv = self.neighbour(cur)
            if mv is None:
                continue
            new = {i: self.rcost(i, s) for i, s in mv.items()}
            d = sum(new[i][0] - cc[i] for i in mv)
            if d == INF or d != d:
                continue
            ss = list(cs)
            for i in mv:
                ss[i] = new[i][2]
            nq = queue_penalty(ss)
            d += nq - qp
            if d <= 0 or rng.random() < math.exp(-d / T):
                acc += 1
                for i, s in mv.items():
                    cur[i] = s
                    cc[i] = new[i][0]
                cs = ss
                qp = nq
                total += d
                if total < best_est - 1e-9:
                    best_est = total
                    best_seqs = [list(s) for s in cur]
        if checked_est != best_est:
            c, _ = self.exact_seqs(best_seqs)
            n_sims += 1
            if c < ex_cost:
                ex_cost, ex_seqs = c, [list(s) for s in best_seqs]
        return ex_cost, ex_seqs, {"iters": it, "accepted": acc, "sims": n_sims, "best_est": best_est, "T0": T0}


def _polish(S, seqs, cost, stop_at):
    """Hill climbing with ctx.simulate as the evaluation (exact on static days, includes charger queues).
    A move is simulated only if the fast estimate says it is not much worse (POLISH_FILTER)."""
    ctx = S.ctx
    cur = [list(x) for x in seqs]
    cur_est = S.estimate(cur)
    tried = acc = 0
    while _left(ctx) >= stop_at:
        mv = S.neighbour(cur)
        if mv is None:
            continue
        new = list(cur)
        for i, x in mv.items():
            new[i] = x
        est = S.estimate(new)
        if est == INF or est > cur_est * POLISH_FILTER:
            continue
        c, _ = S.exact_seqs(new)
        tried += 1
        if c < cost:
            acc += 1
            cur, cost, cur_est = new, c, est
            ctx.log.point("best cost", 10 ** 6 + tried, cost)
    return cost, cur, tried, acc


def queue_penalty(sessions_per_robot):
    """Approximate charger queues: per charger, first come first served over all robots' charging sessions.
    Penalty = sum of (waiting seconds * weight of the late orders that the wait pushes later)."""
    by_c = {}
    for ss in sessions_per_robot:
        for c, arr, secs, w in ss:
            by_c.setdefault(c, []).append((arr, secs, w))
    pen = 0.0
    for lst in by_c.values():
        if len(lst) < 2:
            continue
        lst.sort()
        free = -INF
        for arr, secs, w in lst:
            if free > arr:
                pen += (free - arr) * w
                free += secs
            else:
                free = arr + secs
    return pen * QUEUE_W


def seqs_from_plan(plan, rids):
    return [[t[1] for t in plan.get(rid, []) if t[0] == "deliver"] for rid in rids]


# ---------------------------------------------------------------------------------- the two functions you submit
def _end_state(ctx, day, start, tasks, orders):
    """Where/when a robot that starts at start = (building, battery, time) is free after `tasks`, replayed with
    the router exactly like the simulator drives (no queues). None if a leg fails."""
    at, bat, t = start
    cap, tc, S = ctx.campus.capacity, ctx.campus.charge_time, day.service_time
    for task in tasks:
        if task[0] == "deliver":
            o = orders[task[1]]
            lg = ctx.router.route(at, o.pickup, bat)
            if lg is None:
                return None
            at, bat, t = o.pickup, lg.end_battery, max(t + lg.time, o.release) + S
            if len(task) == 4:
                lg = ctx.router.route(at, task[2], bat)
                if lg is None:
                    return None
                lvl = min(task[3], cap)
                at, t = task[2], t + lg.time + max(0, lvl - lg.end_battery) * tc
                bat = max(lg.end_battery, lvl)
            lg = ctx.router.route(at, o.dropoff, bat)
            if lg is None:
                return None
            at, bat, t = o.dropoff, lg.end_battery, t + lg.time + S
        else:
            lg = ctx.router.route(at, task[1], bat)
            if lg is None:
                return None
            lvl = min(task[2], cap)
            at, t = task[1], t + lg.time + max(0, lvl - lg.end_battery) * tc
            bat = max(lg.end_battery, lvl)
    return at, bat, t


def _complete(ctx, day, plan, orders, robots_now):
    """Never leave a known order out: each order missing from `plan` is appended to the robot that is free first
    and can take it safely - the baseline's try_order (router-based reserve at the dropoff)."""
    planned = set(t[1] for ts in plan.values() for t in ts if t[0] == "deliver")
    missing = [o for o in sorted(orders, key=lambda o: o.deadline) if o.id not in planned]
    if not missing:
        return plan, 0
    plan = {rid: list(ts) for rid, ts in plan.items()}
    omap = {o.id: o for o in day.orders}
    omap.update((o.id, o) for o in orders)
    ends = {}
    for rid, st in robots_now.items():
        e = _end_state(ctx, day, st, plan.get(rid, []), omap)
        if e is not None:
            ends[rid] = e
    added = 0
    for o in missing:
        for rid in sorted(ends, key=lambda r: (ends[r][2], r)):
            r = try_order(ctx, day, ends[rid], o)
            if r is not None:
                tasks, after, _, _ = r
                plan.setdefault(rid, []).extend(tasks)
                ends[rid] = after
                added += 1
                break
    return plan, added


def schedule(day, ctx):
    """Start of the day: plan every known order. The plan comes from _schedule() (insertion -> SA -> exact
    polish); _complete() then guarantees that every known order is in it, whatever happened (slow machine,
    search failure)."""
    _CUT[0] = (1.0 - TIME_SCALE) * ctx.time_left() if TIME_SCALE < 1.0 else 0.0
    try:
        orders = known_orders(day)
        if day.mode != "static" and DYN_SCHEDULE == "greedy":
            # TEST SWITCH (off: DYN_SCHEDULE = "sa"). Before the wait penalty, the SA plan on a dynamic day often
            # started a robot with an order released much later; the robot then waited at the pickup inside its
            # CURRENT task, which replan() cannot take back (measured: public 1 dynamic 29369 vs baseline 13206).
            # This branch used the baseline greedy instead; WAIT_W in the search fixed the cause, so it is kept
            # only for comparison runs.
            plan, done = greedy_bounded(ctx, day, {r.id: (r.start, r.battery, 0) for r in day.robots}, orders,
                                        SAFETY_SCHEDULE)
            ctx.log.note("dynamic day: baseline greedy plan (%s)" % ("complete" if done else "stopped by time"))
        else:
            plan = _schedule(day, ctx)
        robots_now = {r.id: (r.start, r.battery, 0) for r in day.robots}
        plan, added = _complete(ctx, day, plan, orders, robots_now)     # every known order is in the plan
        if added:
            ctx.log.note("completed the plan with %d orders (cheap rule)" % added)
        return plan
    finally:
        _CUT[0] = 0.0


def _schedule(day, ctx):
    """1. insertion plan with the decoder (the start of the search AND the safety plan);
    2. simulated annealing on the estimate until SA ends (time-based), with exact checks every SIM_EVERY s;
    3. hill climbing on the exact cost (ctx.simulate) for the last POLISH share of the time;
    4. return the best plan only if its exact cost beats the safety plan's. Any exception -> the safety plan.
    Time guards: the decoder makes no new router call after SAFETY_SCHEDULE + FINAL_CHECK seconds are left."""
    robots_now = {r.id: (r.start, r.battery, 0) for r in day.robots}
    orders = known_orders(day)
    known = set(o.id for o in orders)

    def ok_cost(res):
        return INF if res.stranded else res.cost + MISS_RANK * sum(1 for oid in res.missed if oid in known)

    # 1. optional: the baseline greedy plan as a safety net (off, see USE_BASELINE_GREEDY)
    safe_plan, safe_cost = None, INF
    if USE_BASELINE_GREEDY:
        g_plan, done = greedy_bounded(ctx, day, robots_now, orders, 0.5 * _left(ctx))
        if done:
            g_res = ctx.simulate(g_plan)
            safe_plan, safe_cost = g_plan, ok_cost(g_res)
            ctx.log.note("greedy plan: " + g_res.summary())

    try:
        S = Search(ctx, day, orders, [(r.id, robots_now[r.id]) for r in day.robots],
                   wait_w=(WAIT_W if day.mode != "static" else 0.0))
        S.dec.stop_at = SAFETY_SCHEDULE                   # building the first plan may use the time up to the margin
        cands = []
        if safe_plan is not None:
            s0 = seqs_from_plan(safe_plan, S.rids)
            if sorted(x for s in s0 for x in s) == sorted(known):
                cands.append(s0)
        s1, unplaced = S.insertion()
        S.dec.stop_at = SAFETY_SCHEDULE + FINAL_CHECK     # hard guard for the search: no new router calls after this
        if unplaced:
            ctx.log.note("insertion could not place %d orders - no search, the plan is completed" % len(unplaced))
            return S.plan_of(s1)
        cands.append(s1)
        best_exact, best_seqs = INF, None
        start = None
        for s in cands:
            plan = S.plan_of(s)
            if _left(ctx) < SAFETY_SCHEDULE:
                return plan                                # no time even to simulate: the insertion plan as it is
            c, _ = S.exact_seqs(s)
            est = S.estimate(s)
            ctx.log.note("start candidate: exact %.1f, estimate %.1f" % (c, est))
            if c < best_exact:
                best_exact, best_seqs = c, s
            if c < safe_cost:
                safe_plan, safe_cost = plan, c
            if est < INF and (start is None or est < start[0]):
                start = (est, s)
        if start is not None and _left(ctx) > SAFETY_SCHEDULE + 2 * FINAL_CHECK:
            end = SAFETY_SCHEDULE + FINAL_CHECK
            sa_end = end + POLISH * max(0.0, _left(ctx) - end)
            c, sq, st = S.anneal(start[1], sa_end)
            ctx.log.note("SA: %d iterations, %d accepted, %d exact checks, best estimate %.1f, best exact %.1f, T0 %.1f"
                         % (st["iters"], st["accepted"], st["sims"], st["best_est"], c, st["T0"]))
            if c < best_exact:
                best_exact, best_seqs = c, sq
            if best_seqs is not None and best_exact < INF and POLISH > 0:
                c, sq, tried, acc = _polish(S, best_seqs, best_exact, end)
                ctx.log.note("polish (exact): %d simulations, %d improvements, %.1f -> %.1f" % (tried, acc, best_exact, c))
                if c < best_exact:
                    best_exact, best_seqs = c, sq
        if best_seqs is not None:
            plan = S.plan_of(best_seqs)
            c, res = S.exact_seqs(best_seqs)            # final check of exactly what we return
            if c < safe_cost and c < INF:
                ctx.log.note("returning SA plan: " + res.summary())
                return plan
    except Exception as ex:  # noqa - never lose the day because of the search
        ctx.log.note("search failed: %s: %s" % (type(ex).__name__, ex))
    if safe_plan is None:                               # nothing valid at all: the baseline greedy, time-bounded
        safe_plan, done = greedy_bounded(ctx, day, robots_now, orders, SAFETY_SCHEDULE)
        ctx.log.note("emergency: baseline greedy (%s)" % ("complete" if done else "stopped by the time limit"))
    ctx.log.note("returning the safety plan")
    return safe_plan


_DYN = {"ctx": None, "dec": None}      # the decoder (and its route caches) kept between replan() calls of one day


def _decoder_for(ctx, event):
    """The decoder of this day, reused between replan() calls; a new one if the campus changed."""
    dec = _DYN["dec"]
    if (_DYN["ctx"] is not ctx or dec is None or dec.cam is not ctx.campus
            or event.get("kind") not in ("new_orders", "robot_down", "robot_stranded")):
        dec = Decoder(ctx, ctx.day, [])         # unknown event kinds (e.g. world_change): start clean, it is safe
        _DYN["ctx"], _DYN["dec"] = ctx, dec
    return dec


def replan(state, event, ctx):
    """Called when something happens. Returns a plan with EVERY pending order.
    1. a cheap valid plan, built first: each robot keeps its remaining tasks (only pending orders), and every
       pending order that no robot has is appended to the robot free first (try_order, router-based reserve);
    2. a search from there (repair + SA on the estimate + hill climbing on ctx.simulate(plan, state));
       it is returned only if its exact cost (+ wait penalty) is lower than the cheap plan's.
    Returns None only when no robot can work at all (all stranded): then any plan is empty anyway."""
    t0 = ctx.time_left()
    cheap, robots_now, porders = None, {}, []
    try:
        avail = [r for r in state.robots if not r.stranded and r.free_at is not None]
        if not avail:
            ctx.log.note("replan t=%s: no robot can work - keep the old plan" % state.time)
            return None
        robots_now = {r.id: (r.free_building, r.free_battery, r.free_at) for r in avail}
        pend = set(state.pending)
        porders = [state.orders[oid] for oid in state.pending]
        old = {r.id: [tuple(t) for t in r.tasks if t[0] != "deliver" or t[1] in pend] for r in avail}
        cheap, added = _complete(ctx, ctx.day, old, porders, robots_now)
    except Exception as ex:  # noqa
        ctx.log.note("replan: cheap plan failed: %s: %s" % (type(ex).__name__, ex))
        cheap = None
    if cheap is None:                                   # last resort: the baseline replan
        try:
            return greedy(ctx, ctx.day, robots_now, porders) if robots_now else None
        except Exception:  # noqa
            return None
    try:
        plan, info = _replan_search(state, event, ctx, robots_now, porders, cheap)
        ctx.log.note("replan t=%s %s: %s, %.2f s" % (state.time, event.get("kind"), info, t0 - ctx.time_left()))
        if plan is not None:
            return plan
    except Exception as ex:  # noqa - never crash: the cheap plan is valid
        ctx.log.note("replan search failed: %s: %s" % (type(ex).__name__, ex))
    return cheap


def _replan_search(state, event, ctx, robots_now, porders, cheap):
    """The search part of replan(): candidates = the cheap plan and (old sequences + cheapest insertion of the
    new orders); SA + exact polish on ctx.simulate(plan, state) with the wait penalty. Returns (plan, info);
    plan is None unless it beats the cheap plan AND contains every pending order."""
    dec = _decoder_for(ctx, event)
    dec.stop_at = REPLAN_SAFETY + 0.3                  # hard guard: no new router calls after this
    rids = sorted(robots_now)
    S = Search(ctx, ctx.day, porders, [(rid, robots_now[rid]) for rid in rids], dec=dec, state=state, wait_w=WAIT_W)
    pend = set(o.id for o in porders)
    rel = {o.id: o.release for o in porders}

    # candidate A: the cheap plan's sequences.  B: the old sequences + cheapest insertion of the others
    seq_a = seqs_from_plan(cheap, rids)
    c_cheap, _ = S.exact(cheap)
    if c_cheap < INF and WAIT_W:
        wa = [S.rcost(i, x) for i, x in enumerate(seq_a)]
        if all(v[0] < INF for v in wa):
            c_cheap += sum(v[4] for v in wa)
    byrid = {r.id: r for r in state.robots}
    seq_b = [[t[1] for t in byrid[rid].tasks if t[0] == "deliver" and t[1] in pend] for rid in rids]
    have = set(x for q in seq_b for x in q)
    ok_b = True
    for o in sorted((o for o in porders if o.id not in have), key=lambda o: o.deadline):
        best = None
        for i in range(len(rids)):
            base = S.rcost(i, seq_b[i])[0]
            for k in range(len(seq_b[i]) + 1):
                v = S.rcost(i, seq_b[i][:k] + [o.id] + seq_b[i][k:])[0]
                if v < INF and (best is None or v - base < best[0]):
                    best = (v - base, i, k)
        if best is None:
            ok_b = False
            break
        seq_b[best[1]].insert(best[2], o.id)
    cands = [seq_a] + ([seq_b] if ok_b else [])
    best_c, best_s, start = INF, None, None
    for q in cands:
        if _left(ctx) < REPLAN_SAFETY:
            break
        c, _ = S.exact_seqs(q)
        est = S.estimate(q)
        if c < best_c:
            best_c, best_s = c, q
        if est < INF and (start is None or est < start[0]):
            start = (est, q)
    info = "cheap %.0f" % c_cheap
    if start is not None and _left(ctx) > REPLAN_SAFETY + 0.5:
        end = REPLAN_SAFETY + 0.1
        sa_end = end + REPLAN_POLISH * max(0.0, _left(ctx) - end)
        c, sq, st = S.anneal(start[1], sa_end)
        if c < best_c:
            best_c, best_s = c, sq
        info += ", SA %d it -> %.0f" % (st["iters"], c)
        if best_s is not None and best_c < INF:
            c, sq, tried, acc = _polish(S, best_s, best_c, end)
            info += ", polish %d sims -> %.0f" % (tried, c)
            if c < best_c:
                best_c, best_s = c, sq
    if best_s is None or not best_c < c_cheap:
        return None, info + " -> cheap plan"
    plan = S.plan_of(best_s)
    if any(v is None for v in plan.values()):
        return None, info + " -> cheap plan (decode failed)"
    planned = set(t[1] for ts in plan.values() for t in ts if t[0] == "deliver")
    if not pend <= planned:
        return None, info + " -> cheap plan (incomplete)"
    return plan, info + " -> search plan %.0f" % best_c
