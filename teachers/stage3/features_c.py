"""
features_c.py - the features of an order, computed at the moment the order becomes known.  Do NOT edit.

The same function makes the rows of the history files, the rows the grader gives your model, and the rows
ctx.features(order_id) returns inside your scheduler. So the model always sees the same kind of row.

Every feature uses only what is known at that moment: the MAP (not the real times), the orders known so far,
the weather of the day, and when/where the robots will be free. Nothing that happens later.
Times on the map are fastest-path times (battery ignored), computed here with Dijkstra.
"""
import heapq, math
import world_c

FEATURES = [
    "weight",            # 1 = normal, 3 = priority
    "rain",              # 1 if it rains today
    "known_s",           # when the order became known (seconds from the start of the day)
    "release_s",         # earliest pickup time
    "slack_s",           # deadline - release
    "dist_m",            # straight-line distance pickup -> dropoff
    "map_trip_s",        # map time pickup -> dropoff
    "pickup_zone",       # 0..5 (see world_c.zone)
    "dropoff_zone",
    "pickup_building",
    "dropoff_building",
    "n_pending",         # orders known and not yet delivered at that moment (including this one)
    "n_free_robots",     # robots that are not stranded and not broken down at that moment
    "nearest_robot_s",   # map time until the nearest robot could reach the pickup (incl. finishing its task)
    "est_slack_s",       # deadline - (earliest pickup by the nearest robot + 2 x 30 s + map_trip_s)
    "plan_delivery_s",   # delivery time if all pending orders were handed out greedily (by deadline) on the map
    "plan_slack_s",      # deadline - plan_delivery_s
]
BIG = 99999
SERVICE = 30


class MapTimes:
    """Fastest map times between buildings (battery ignored), computed on demand and remembered."""

    def __init__(self, data):
        self.d = data
        self.memo = {}

    def frm(self, s):
        if s not in self.memo:
            dist = {s: 0}; pq = [(0, s)]
            while pq:
                c, u = heapq.heappop(pq)
                if c > dist[u]:
                    continue
                for e in self.d.out[u]:
                    if c + e.time < dist.get(e.to, 1e18):
                        dist[e.to] = c + e.time; heapq.heappush(pq, (c + e.time, e.to))
            self.memo[s] = dist
        return self.memo[s]

    def t(self, a, b):
        return self.frm(a).get(b, BIG)


def compute(new_orders, pending_orders, now, data, maptimes, rain, robots_free):
    """Feature rows (dict per order id) for the orders in new_orders, at time `now`.
    pending_orders: all known orders that no robot has started yet (including the new ones).
    robots_free: list of (building, free_at) for the robots that can work (free_at = when they finish their task)."""
    M = maptimes
    # greedy hand-out of all pending orders, by deadline, to the robot that delivers each one first
    avail = [(b, max(now, t)) for (b, t) in robots_free]
    plan = {}
    for o in sorted(pending_orders, key=lambda o: (o.deadline, o.id)):
        best = None
        for i, (b, t) in enumerate(avail):
            done = max(t + M.t(b, o.pickup), o.release) + SERVICE + M.t(o.pickup, o.dropoff) + SERVICE
            if best is None or done < best[0]:
                best = (done, i)
        if best is None:
            plan[o.id] = BIG
            continue
        done, i = best
        plan[o.id] = done
        avail[i] = (o.dropoff, done)
    rows = {}
    for o in new_orders:
        trip = M.t(o.pickup, o.dropoff)
        nearest = min([max(0, t - now) + M.t(b, o.pickup) for (b, t) in robots_free] or [BIG])
        start = max(now + nearest, o.release)
        pd = plan.get(o.id, BIG)
        rows[o.id] = {
            "weight": o.weight, "rain": int(rain), "known_s": int(now), "release_s": o.release,
            "slack_s": o.deadline - o.release,
            "dist_m": int(round(math.dist(data.pos[o.pickup], data.pos[o.dropoff]))),
            "map_trip_s": int(min(trip, BIG)), "pickup_zone": world_c.zone(data.pos[o.pickup]),
            "dropoff_zone": world_c.zone(data.pos[o.dropoff]),
            "pickup_building": o.pickup, "dropoff_building": o.dropoff,
            "n_pending": len(pending_orders), "n_free_robots": len(robots_free),
            "nearest_robot_s": int(min(nearest, BIG)),
            "est_slack_s": int(max(-BIG, min(BIG, o.deadline - (start + 2 * SERVICE + trip)))),
            "plan_delivery_s": int(min(pd, BIG)), "plan_slack_s": int(max(-BIG, min(BIG, o.deadline - pd))),
        }
    return rows
