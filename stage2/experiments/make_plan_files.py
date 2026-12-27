#!/usr/bin/env python3
"""
make_plan_files.py - writes the plan files that are still needed (docs/CURRENT_PLAN.md). It runs no days.

Every plan (B4, B5, B8, B15) is written once, here, behind an on/off switch, and added to backups/b12_b6/team09_b.py:
    backups/b12_b6/team09_b_b5_b8_static.py     backup: B5 + B8 on static days, plain B12 + B6 on dynamic days
Plan B15 was tested and rejected on 27.12 (docs: TEST_LOG_BY_THEME.md 5.7), so its test file is no longer written. Its switch
stays here, off, because the backup file contains it.
The main solution, our_stage2/team09_b.py, is this file's B5 + B8 + B4 version; this script never writes to it.
Until 16.12 it wrote 8 files in each of base/, b12/ and b12_b6/. To get one back, add it to VARIANTS and FOLDERS.
"""
import ast, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUPS = os.path.join(os.path.dirname(HERE), "backups")
FOLDERS = ["b12_b6"]
VARIANTS = []                                    # was B5 + B8 + B4 + B15, rejected 27.12
STATIC_ONLY = ("b12_b6", ("B5", "B8"))           # one more file: these plans on static days only

SETTINGS = '''

# ---------------------------------------------------------------------------------- plans under test (16.12)
# TEST COPY, not the submitted file. Made by experiments/make_plan_files.py: change the plans there, not here.
# With all four switches off this file plans exactly like backups/b12_b6/team09_b.py.
PLAN_B4 = %(B4)s      # re-tune: 3 restarts in replan() instead of 2, with the same number of steps per restart
PLAN_B5 = %(B5)s      # partial charging: a charging stop may also charge only what the order needs + the reserve
PLAN_B8 = %(B8)s      # charger queues: the search counts the lateness caused by waiting at a busy charger
PLAN_B15 = %(B15)s     # responder: one robot is kept (almost) free for the orders that arrive during the day

REPLAN_RESTARTS = 3 if PLAN_B4 else 2
RESP_MODE = "rotating"      # B15: "rotating" = the robot that is free soonest; "fixed" = one robot for the whole day
RESP_K = 1                  # B15: how many orders known at the start the responder may hold after its current task
RESP_LIMIT = None           # B15: only short known orders: None = any, seconds (600, 900), or "third" = shortest third
'''

OPTIONS = '''        # option = (before_tasks, task, work0, leg1_time, secs, end_battery, debt, q0, q1)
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
                    if PLAN_B5:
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
'''

ENOUGH = '''    def _enough(self, route, stops, need):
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

'''

PLAN_CODE = '''# ---------------------------------------------------------------------------------- plans B8 and B15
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


'''


def patch(src, plans):
    def sub(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise SystemExit("expected exactly once, found %d times:\n%s" % (src.count(old), old))
        src = src.replace(old, new)

    sub("import math\n", "import heapq\nimport math\n")
    m = re.search(r'^_PREV = \{"seqs": None\}.*$', src, re.M)
    sub(m.group(0), m.group(0) + SETTINGS.rstrip("\n") % {p: p in plans for p in ("B4", "B5", "B8", "B15")})

    # ---- Evaluator
    sub("        self._opts = {}\n", "        self._opts = {}\n"
        "        self.eager = False                                  # plan B5: True = ignore the charging left for later\n"
        "        self.resp, self.resp_old, self.resp_bad = None, set(), set()        # plan B15\n")
    sub("    def _options(self, at, bat, order):\n", ENOUGH + "    def _options(self, at, bat, order):\n")
    sub("        Each option: (before_tasks, task, work0, leg1_time, secs, end_battery).\"\"\"\n", "        \"\"\"\n")
    i = src.index("        starts = [((), at, bat, 0, True)]\n")
    j = src.index("        opts = tuple(opts or unsafe)")
    src = src[:i] + OPTIONS + src[j:]
    sub("        best = None\n        for before, task, work0, leg1_time, secs, end_battery in self._options(at, bat, order):\n",
        "        later = 0.0 if self.eager else alpha                # plan B5: energy not charged now must be charged later\n"
        "        best = None\n"
        "        for before, task, work0, leg1_time, secs, end_battery, debt, q0, q1 in self._options(at, bat, order):\n")
    sub("+ alpha * work + pen * wait\n            if best is None or score < best[0]:\n"
        "                best = (score, before, task, end_battery, t_drop, work, wait)\n",
        "+ alpha * work + pen * wait\n            if debt:\n                score += later * debt\n"
        "            if best is None or score < best[0]:\n"
        "                best = (score, before, task, end_battery, t_drop, work, wait, t_pick, q0, q1)\n")
    sub("        score, before, task, end_battery, t_drop, work, wait = best\n"
        "        return list(before) + [task], (order.dropoff, end_battery, t_drop), t_drop, work, score, wait\n",
        "        score, before, task, end_battery, t_drop, work, wait, t_pick, q0, q1 = best\n"
        "        item = None\n"
        "        if PLAN_B8:                                         # what queue_cost() needs; charger -1 = no stop\n"
        "            c0, t0, d0 = (q0[0], t + q0[1], q0[2]) if q0 and q0[2] > 0 else (-1, 0, 0)\n"
        "            c1, t1, d1 = (q1[0], t_pick + q1[1], q1[2]) if q1 and q1[2] > 0 else (-1, 0, 0)\n"
        "            item = (c0, t0, d0, wait, c1, t1, d1, t_drop, order.deadline, order.weight)\n"
        "        return list(before) + [task], (order.dropoff, end_battery, t_drop), t_drop, work, score, wait, item\n")

    # ---- per-robot decoding
    sub('    __slots__ = ("seq", "states", "cum"', '    __slots__ = ("items", "seq", "states", "cum"')
    sub("        self.seq, self.states, self.cum = seq, states, cum\n",
        "        self.seq, self.states, self.cum = seq, states, cum\n"
        "        self.items = ()                                     # plan B8: charging stops and deliveries, per order\n")
    sub("        states, cum = [start_state], [0.0]\n", "        states, cum, items = [start_state], [0.0], []\n")
    sub("        states, cum = base.states[:from_idx + 1], base.cum[:from_idx + 1]\n",
        "        states, cum = base.states[:from_idx + 1], base.cum[:from_idx + 1]\n"
        "        items = list(base.items[:from_idx])\n")
    sub("        cum.append(acc)\n", "        cum.append(acc)\n        items.append(r[6])\n")
    if "    tr = RobotTrack(seq, states, cum)\n" in src:
        sub("    tr = RobotTrack(seq, states, cum)\n", "    tr = RobotTrack(seq, states, cum)\n    tr.items = items\n")
    else:
        sub("    return RobotTrack(seq, states, cum)\n",
            "    tr = RobotTrack(seq, states, cum)\n    tr.items = items\n    return tr\n")
    sub("    total = 0.0\n    for rid, seq in seqs.items():\n"
        "        total += decode_robot(ev, orders, robots_now[rid], seq).total\n    return total\n",
        "    tracks = [decode_robot(ev, orders, robots_now[rid], seq) for rid, seq in seqs.items()]\n"
        "    total = 0.0\n    for t in tracks:\n        total += t.total\n"
        "    return total + queue_cost(tracks) if PLAN_B8 and total < INF else total\n")

    # ---- annealing
    head = "# ---------------------------------------------------------------------------------- annealing\n"
    sub(head, PLAN_CODE + head)
    sub("    cur = sum(t.total for t in tracks.values())\n",
        "    cur, cur_q = sum(t.total for t in tracks.values()), 0.0\n"
        "    if PLAN_B8 and cur < INF:\n        cur_q = queue_cost(list(tracks.values()))\n        cur += cur_q\n")
    sub("        if prop is None:\n            continue\n",
        "        if prop is None:\n            continue\n"
        "        if ev.resp in prop and ev.resp_viol(prop[ev.resp][0]) > ev.resp_viol(tracks[ev.resp].seq):\n"
        "            continue                                        # plan B15: the move breaks the responder's limit\n")
    sub("        if delta <= 0 or rng.random() < math.exp(-delta / T):\n            tracks.update(new_tracks)\n",
        "        if PLAN_B8:                                         # same rule, with the random number drawn first, so a\n"
        "            limit = -T * math.log(1.0 - rng.random())       # hopeless move is dropped before the timetable\n"
        "            accept = delta - cur_q <= limit\n"
        "            if accept:\n"
        "                new_q = queue_cost([new_tracks.get(r) or tracks[r] for r in rids])\n"
        "                delta += new_q - cur_q\n"
        "                accept = delta <= limit\n"
        "        else:\n"
        "            accept = delta <= 0 or rng.random() < math.exp(-delta / T)\n"
        "        if accept:\n"
        "            if PLAN_B8:\n                cur_q = new_q\n"
        "            tracks.update(new_tracks)\n")

    # ---- final choice
    k = src.index("def _variants(ctx, ev):")
    e = src.index("    return out\n", k)
    src = src[:e] + ('    if PLAN_B5:     # also try "always charge only what is needed": the search sees one order at a time, so it cannot\n'
                     "        v = Evaluator(ctx, ev.day, margin=ev.margin, wait_pen=ev.wait_pen)   # see that a short stop helps the next\n"
                     "        v._reserve, v._reserve2, v._opts = ev._reserve, ev._reserve2, ev._opts     # same options, other choice\n"
                     "        v.eager = True\n"
                     '        for a in ("avail_on", "now", "W", "lam"):\n'
                     "            if hasattr(ev, a):\n                setattr(v, a, getattr(ev, a))\n"
                     '        out.append((" [partial charging]", v))\n') + src[e:]
    lab = '    labels = labels or ["start%d" % i for i in range(len(start_seqs_list))]\n'
    sub(lab, lab + "    start_seqs_list = [_resp_fix(ev, orders, robots_now, s) for s in start_seqs_list]       # plan B15\n")
    sub('cands.append(("greedy" + vn, greedy_seqs(vev, robots_now, list(orders.values()))))',
        'cands.append(("greedy" + vn, _resp_fix(ev, orders, robots_now,\n'
        "                                               greedy_seqs(vev, robots_now, list(orders.values())))))")

    # ---- schedule() and replan()
    sub("    orders = {o.id: o for o in ks}\n",
        "    orders = {o.id: o for o in ks}\n    _set_responder(ev, ks, robots_now, 0, orders)\n")
    sub("    orders = {o.id: o for o in pending}\n",
        "    orders = {o.id: o for o in pending}\n"
        "    _set_responder(ev, list(state.orders.values()), robots_now, state.time, orders)\n")
    sub("REPLAN_ITERS_PER_ORDER * max(1, len(pending)), 2, REPLAN_MIN_LEFT, state,",
        "REPLAN_ITERS_PER_ORDER * max(1, len(pending)) * REPLAN_RESTARTS // 2, REPLAN_RESTARTS,\n"
        "                              REPLAN_MIN_LEFT, state,")
    ast.parse(src)
    return src


def static_only(src):
    """The plans work on static days only; on dynamic days the file plans like the folder's team09_b.py."""
    a = "\n\ndef _schedule(day, ctx):\n"
    assert src.count(a) == 1
    src = src.replace(a, """

def _plans_for(day):
    \"\"\"B5 and B8 are used on static days only (docs/CURRENT_PLAN.md, 16.12): there they gave a clear gain.\"\"\"
    global PLAN_B5, PLAN_B8
    PLAN_B5 = PLAN_B8 = getattr(day, "mode", "static") != "dynamic"
""" + a)
    for a, b in (("def _schedule(day, ctx):\n", "    _plans_for(day)\n"),
                 ("def _replan(state, event, ctx):\n    day = ctx.day\n", "    _plans_for(day)\n")):
        assert src.count(a) == 1
        src = src.replace(a, a + b)
    ast.parse(src)
    return src


def main():
    for folder in FOLDERS:
        raw = open(os.path.join(BACKUPS, folder, "team09_b.py"), "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in raw else "\n"
        for plans in VARIANTS:
            name = "team09_b_%s.py" % "_".join(p.lower() for p in plans)
            out = patch(raw.replace("\r\n", "\n"), plans)
            with open(os.path.join(HERE, "b15", name), "wb") as f:
                f.write(out.replace("\n", nl).encode("utf-8"))
            print("%-7s %-26s %s" % ("b15", name, " + ".join(plans)))
        if folder == STATIC_ONLY[0]:
            name = "team09_b_%s_static.py" % "_".join(p.lower() for p in STATIC_ONLY[1])
            out = static_only(patch(raw.replace("\r\n", "\n"), STATIC_ONLY[1]))
            with open(os.path.join(BACKUPS, folder, name), "wb") as f:
                f.write(out.replace("\n", nl).encode("utf-8"))
            print("%-7s %-26s %s, static days only" % (folder, name, " + ".join(STATIC_ONLY[1])))


if __name__ == "__main__":
    main()
