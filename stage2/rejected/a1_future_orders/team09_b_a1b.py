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
"""
import math
import os
import random as _random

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
WAIT_PENALTY = 0.1                  # tuned on 13 dynamic days x 3 seeds (measurements/step4/tune_wait_penalty*.txt)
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

# A1 (dynamic days only): the final choice also scores every candidate against a few made-up FUTURE orders, drawn
# from the day's own known orders (buildings, slack, weights) at the arrival rate seen so far. A plan that leaves
# robots free / well placed for orders that are not known yet then wins. Static days: unchanged.
FUTURE_ORDERS = True
FUTURE_SCENARIOS = 40               # upper bound only: scenarios are scored while the time allows (FIX 2b)
_F1_DEBUG = os.environ.get("F1_DEBUG")

_PREV = {"seqs": None}              # last plan's order lists, used to warm-start replan()


# ---------------------------------------------------------------------------------- helpers
def known_orders(day):
    return [o for o in day.orders if o.known_at == 0]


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
        dynamic = getattr(day, "mode", "static") == "dynamic"
        self.wait_pen = (WAIT_PENALTY if dynamic else 0.0) if wait_pen is None else wait_pen
        self.cross_p = 0.0 if dynamic else CROSS_P
        self._reserve = {}
        self._reserve2 = {}
        self._opts = {}

    def reserve(self, building):
        r = self._reserve.get(building)
        if r is None:
            if building in self.ctx.campus.chargers:
                r = 0
            else:
                best = None
                for c in self.chargers:
                    leg = self.ctx.router.route(building, c, self.cap)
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
                    leg = self.ctx.router.route(charger, c, self.cap)
                    if leg is not None and (best is None or leg.energy < best):
                        best = leg.energy
            r = best if best is not None else 0          # only one charger: nothing to fall back to
            self._reserve2[charger] = r
        return r

    def _safe_stop(self, frm, c, leg):
        """True if arriving at charger c by `leg` (from building frm) keeps the margin. Already there: safe."""
        return (not self.margin) or frm == c or leg.end_battery >= self.reserve2(c)

    def _options(self, at, bat, order):
        """All (start, way) pairs of the template's try_order, without the clock.
        Each option: (before_tasks, task, work0, leg1_time, secs, end_battery)."""
        key = (at, bat, order.id)
        opts = self._opts.get(key)
        if opts is not None:
            return opts
        route, cap, tc = self.ctx.router.route, self.cap, self.tc
        need = self.reserve(order.dropoff)
        starts = [((), at, bat, 0, True)]
        for c in self.chargers:
            to_c = route(at, c, bat)
            if to_c is not None:
                secs = to_c.time + (cap - to_c.end_battery) * tc
                starts.append(((("charge", c, cap),), c, cap, secs, self._safe_stop(at, c, to_c)))
        opts, unsafe = [], []
        for before, a, b, work0, safe0 in starts:
            leg1 = route(a, order.pickup, b)
            if leg1 is None:
                continue
            ways = []
            leg2 = route(order.pickup, order.dropoff, leg1.end_battery)
            if leg2 is not None and leg2.end_battery >= need:
                ways.append((("deliver", order.id), leg2.time, leg2.end_battery, True))
            for c in self.chargers:
                to_c = route(order.pickup, c, leg1.end_battery)
                to_d = route(c, order.dropoff, cap)
                if to_c is not None and to_d is not None and to_d.end_battery >= need:
                    secs = to_c.time + (cap - to_c.end_battery) * tc + to_d.time
                    ways.append((("deliver", order.id, c, cap), secs, to_d.end_battery,
                                 self._safe_stop(order.pickup, c, to_c)))
            for task, secs, end_battery, safe1 in ways:
                (opts if safe0 and safe1 else unsafe).append((before, task, work0, leg1.time, secs, end_battery))
        opts = tuple(opts or unsafe)                       # keep the margin when we can, never drop the order
        self._opts[key] = opts
        return opts

    def best(self, now, order):
        """Same answer as the template's try_order(ctx, day, now, order), plus the score.
        Returns (tasks, after, t_drop, work, score, wait) or None.
        On dynamic days the score also contains wait_pen * (seconds waiting at the pickup for the release)."""
        at, bat, t = now
        S, alpha, pen = self.S, self.alpha, self.wait_pen
        best = None
        for before, task, work0, leg1_time, secs, end_battery in self._options(at, bat, order):
            t0 = t + work0
            arrive = t0 + leg1_time
            wait = order.release - arrive if order.release > arrive else 0
            t_pick = arrive + wait + S
            t_drop = t_pick + secs + S
            work = work0 + leg1_time + secs + 2 * S
            score = order.weight * max(0, t_drop - order.deadline) + alpha * work + pen * wait
            if best is None or score < best[0]:
                best = (score, before, task, end_battery, t_drop, work, wait)
        if best is None:
            return None
        score, before, task, end_battery, t_drop, work, wait = best
        return list(before) + [task], (order.dropoff, end_battery, t_drop), t_drop, work, score, wait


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
    __slots__ = ("seq", "states", "cum")

    def __init__(self, seq, states, cum):
        self.seq, self.states, self.cum = seq, states, cum

    @property
    def total(self):
        return self.cum[-1]


def decode_robot(ev, orders, start_state, seq, base=None, from_idx=0):
    """Decode `seq`; reuse base's prefix up to from_idx (base must share seq[:from_idx]). INF if infeasible."""
    if base is None or from_idx == 0:
        states, cum = [start_state], [0.0]
        i = 0
    else:
        states, cum = base.states[:from_idx + 1], base.cum[:from_idx + 1]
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
    return RobotTrack(seq, states, cum)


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
    total = 0.0
    for rid, seq in seqs.items():
        total += decode_robot(ev, orders, robots_now[rid], seq).total
    return total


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
    cur = sum(t.total for t in tracks.values())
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
        new_tracks, delta = {}, 0.0
        for rid, (seq, i) in prop.items():
            nt = decode_robot(ev, orders, robots_now[rid], seq, tracks[rid], i)
            new_tracks[rid] = nt
            delta += nt.total - tracks[rid].total
        if delta == INF or delta != delta:                  # infeasible (or INF - INF)
            continue
        if delta <= 0 or rng.random() < math.exp(-delta / T):
            tracks.update(new_tracks)
            cur += delta
            if cur < best - 1e-9:
                best = cur
                best_seqs = {r: tracks[r].seq[:] for r in rids}
                if log_name:
                    ctx.log.point(log_name, log_x0 + it, best)
    # recompute exactly (cur accumulates float rounding)
    return best_seqs, estimate(ev, orders, robots_now, best_seqs), it


class _Future:
    """A made-up future order (same fields as a real one)."""
    __slots__ = ("id", "pickup", "dropoff", "release", "deadline", "weight", "known_at")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


def future_scenarios(known, now, k, rng):
    """k lists of made-up orders that may still arrive after `now`.
    Everything comes from the day itself: arrival rate = orders that arrived during the day so far plus the orders
    known at the start, spread over (time so far + release window seen so far); buildings, slack (deadline - release)
    and weights are sampled from the known orders."""
    known = [o for o in known if o.pickup != o.dropoff]
    if len(known) < 2:
        return []
    window = max(max(o.release for o in known), now)
    if window <= now:
        return []
    n_start = sum(1 for o in known if o.known_at <= 0)
    n_arrived = len(known) - n_start
    rate = (n_start + n_arrived) / (window + now) if window + now > 0 else 0.0
    expected = rate * (window - now)
    pairs = [(o.pickup, o.dropoff) for o in known]          # FIX 3a: only routes real orders used
    out = []
    for s in range(k):
        n = int(expected) + (1 if rng.random() < expected - int(expected) else 0)
        ph = []
        for i in range(n):
            a, b = rng.choice(pairs)
            like = rng.choice(known)
            rel = int(rng.uniform(now, window))
            ph.append(_Future(id=-(1 + s * 1000 + i), pickup=a, dropoff=b, release=rel,
                              deadline=rel + (like.deadline - like.release), weight=like.weight, known_at=rel))
        out.append(ph)
    return out


def _insert_cheapest(ev, orders, robots_now, seqs, o):
    best = None
    for rid in robots_now:
        base = decode_robot(ev, orders, robots_now[rid], seqs[rid]).total
        for j in range(len(seqs[rid]) + 1):
            trial = seqs[rid][:j] + [o.id] + seqs[rid][j:]
            d = decode_robot(ev, orders, robots_now[rid], trial).total - base
            if best is None or d < best[0]:
                best = (d, rid, j)
    if best is not None and best[0] < INF:
        seqs[best[1]].insert(best[2], o.id)
        return best[0]
    return None


class _OutOfTime(Exception):
    pass


def future_cost(ctx, ev, orders, robots_now, seqs, phantoms, stop_at):
    """Extra estimated cost of serving one scenario's made-up orders on top of `seqs` (cheapest insertion).
    Returns (extra, fits): fits=False if some made-up order could not be placed (FIX 3b: then the scenario says
    nothing reliable). Raises _OutOfTime when fewer than `stop_at` seconds are left (FIX 1: hard stop)."""
    s2 = {r: list(q) for r, q in seqs.items()}
    allo = dict(orders)
    for p in phantoms:
        allo[p.id] = p
    extra = 0.0
    for p in sorted(phantoms, key=lambda p: p.deadline):
        if ctx.time_left() < stop_at:
            raise _OutOfTime()
        d = _insert_cheapest(ev, allo, robots_now, s2, p)
        if d is None:
            return extra, False
        extra += d
    return extra, True


def _variants(ctx, ev):
    """Evaluator variants for the final choice (V3, static days only: dynamic days keep the old final choice)."""
    out = []
    if ev.margin and getattr(ev.day, "mode", "static") == "static":   # static days only (100 seeds: 0 losses)
        out.append((" [no margin]", Evaluator(ctx, ev.day, margin=False, wait_pen=ev.wait_pen)))
    return out


def search(ctx, ev, orders, robots_now, start_seqs_list, total_iters, restarts, min_left, state=None,
           log_name=None, labels=None):
    """Anneal from every start (restarts spread over them), then choose with ctx.simulate."""
    rng = ctx.rng
    labels = labels or ["start%d" % i for i in range(len(start_seqs_list))]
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
        cands.append(("greedy" + vn, greedy_seqs(vev, robots_now, list(orders.values()))))
    seen, best, scored_all = set(), None, []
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
          if VERBOSE:
              print("V2 candidate %s: simulated %.0f, rank %.0f" % (name, cost, rank))
          scored_all.append((cost, plan, seqs, rank, name + vn))
    best = min(scored_all, key=lambda x: x[3]) if scored_all else None
    dynamic = getattr(ev.day, "mode", "static") == "dynamic"
    if FUTURE_ORDERS and dynamic and len(scored_all) > 1:
        best = _future_choice(ctx, ev, orders, robots_now, scored_all, state, best)
    if len(_STATS["winners"]) < 1000:
        _STATS["winners"].append(best[4])
    return best[:3]


def _future_choice(ctx, ev, orders, robots_now, scored_all, state, fallback):
    """A1 (fixed): keep the usual choice unless another candidate is CLEARLY better once made-up future orders are
    added. Per scenario s: diff_c(s) = (rank_c + future_c(s)) - (rank_pick + future_pick(s)); switch to the candidate
    with the lowest mean diff only if  mean < -2 * standard error  over the scenarios (FIX 2: no switching on noise).
    Same scenarios for every candidate; a scenario in which a made-up order does not fit some plan is dropped for
    everyone (FIX 3b); scenarios are scored only while there is clearly time for one more (FIX 1)."""
    now = state.time if state is not None else 0
    known = list(state.orders.values()) if state is not None else list(orders.values())
    rng = _random.Random(ctx.rng.random())
    scen = future_scenarios(known, now, FUTURE_SCENARIOS, rng)
    if not scen:
        return fallback
    guard = 1.0 if state is not None else 2.5             # seconds that must stay unused (as before)
    per_scen, used, dropped = 0.0, [], 0                  # FIX 1: measured seconds per scenario
    for ph in scen:
        if ctx.time_left() < guard + per_scen:
            break
        t0 = ctx.time_left()
        try:
            res = [future_cost(ctx, ev, orders, robots_now, c[2], ph, guard * 0.5) for c in scored_all]
        except _OutOfTime:
            break
        per_scen = max(per_scen, t0 - ctx.time_left())
        if all(fits for _, fits in res):
            used.append([x for x, _ in res])
        else:
            dropped += 1
    if len(used) < 2:                                       # one scenario cannot show what is noise
        return fallback
    k = next(i for i, c in enumerate(scored_all) if c is fallback)
    best_i, best_mean = k, 0.0
    for i, c in enumerate(scored_all):
        if i == k:
            continue
        diffs = [(c[3] + u[i]) - (fallback[3] + u[k]) for u in used]
        m = sum(diffs) / len(diffs)
        sd = (sum((x - m) ** 2 for x in diffs) / (len(diffs) - 1)) ** 0.5
        if m < -2 * sd / len(diffs) ** 0.5 and m < best_mean:
            best_i, best_mean = i, m
    pick = scored_all[best_i]
    if _F1_DEBUG:
        print("A1b t=%s scenarios used %d, dropped %d, of %d; candidates %d -> %s (mean gain %.0f), %.3fs/scenario, left %.2fs"
              % (now, len(used), dropped, len(scen), len(scored_all),
                 "KEEP" if best_i == k else "SWITCH", -best_mean, per_scen, ctx.time_left()))
    return pick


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
    starts, labels = [greedy_seqs(ev, robots_now, pending)], ["rebuild (greedy)"]
    w = _warm_start(ctx, ev, orders, robots_now, REPLAN_MIN_LEFT + 1.0)
    if w is not None:
        starts.append(w)
        labels.append("repair (old plan)")
    cost, plan, seqs = search(ctx, ev, orders, robots_now, starts,
                              REPLAN_ITERS_PER_ORDER * max(1, len(pending)), 2, REPLAN_MIN_LEFT, state,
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
