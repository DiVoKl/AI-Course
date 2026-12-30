"""
team09.py - team 9, part B: the router the robots drive with (our part A solution, made faster).

solve() finds the best route for one robot, as an exact A* search over states (building, battery). On most maps that is the
fastest route, as in part A. Where a small battery or close chargers make it pay off, it is the route with the least
time + ENERGY_SHARE * (time to charge the used battery again): a little slower, but the robot charges less later
(router2, 27.12). LOW_ENERGY_ROUTES = False gives the fastest route on every map again. Two things make the search faster:
  1. The campus map is kept between calls. Every call still reads all roads (one world.edges_from per building, well
     inside the call budget) and compares them with the kept copy, so a changed campus (world_change) is noticed and
     the map is rebuilt.
  2. The A* guess ("relaxed" heuristic of our part A design) is exact on the relaxed problem: three backward Dijkstra
     searches from the goal give the fastest time, the least energy and the least time + charging to the goal. They are
     computed once per (campus, goal) and kept. The guess never overestimates and is consistent, so the first time the
     goal leaves the queue its route is the fastest.
"""
import heapq

CONTRACT = {"optimal": True}           # part A only; with low-energy routes the answer is not always the fastest route
INF = float("inf")

# ---------------------------------------------------------------------------------------- low-energy routes (router2, 27.12)
LOW_ENERGY_ROUTES = True            # False = always the fastest route (router1)
ENERGY_SHARE = 0.5                  # one unit of battery costs this share of the time to charge it again ...
SMALL_BATTERY = 50                  # ... on maps with less capacity than this
NEAR_CHARGERS = 0.172               # ... or where the average building needs at most this share of the battery to a charger

# ---------------------------------------------------------------------------------------- the campus, kept between calls
# The kept campus: "signature" (to notice changes), roads out of and into every building, and the guess tables per goal.
_CAMPUS = {"signature": None}


def _read_campus(world):
    """Read every road (one call per building); rebuild the kept campus when anything differs."""
    roads_out = {}
    for u in world.nodes:
        first = {}
        for e in world.edges_from(u):
            first.setdefault(e.to, e)            # parallel roads u -> v: ("move", v) drives the FIRST one only
        roads_out[u] = tuple(first.values())
    signature = (tuple(roads_out[u] for u in world.nodes), world.chargers, world.capacity, world.charge_time)
    if signature != _CAMPUS["signature"]:
        roads_in = {}
        for u, edges in roads_out.items():
            for e in edges:
                roads_in.setdefault(e.to, []).append((u, e))
        _CAMPUS.clear()
        _CAMPUS.update(signature=signature, roads_out=roads_out, roads_in=roads_in, guess_tables={})
        _CAMPUS["share"] = _energy_share(_CAMPUS, world)
    return _CAMPUS


def _energy_share(campus, world):
    """ENERGY_SHARE on maps where low-energy routes pay off, else 0 (the fastest route)."""
    if not LOW_ENERGY_ROUTES:
        return 0
    if world.capacity < SMALL_BATTERY:
        return ENERGY_SHARE
    need = {c: 0 for c in world.chargers}                    # least energy from every building to its nearest charger
    queue = [(0, c) for c in sorted(need)]
    while queue:
        d, v = heapq.heappop(queue)
        if d > need[v]:
            continue
        for u, e in campus["roads_in"].get(v, ()):
            if d + e.energy < need.get(u, INF):
                need[u] = d + e.energy
                heapq.heappush(queue, (need[u], u))
    return ENERGY_SHARE if sum(need.values()) <= NEAR_CHARGERS * world.capacity * len(need) else 0


# ----------------------------------------------------------------------------- the A* guess: exact distances to the goal
def _distance_to(campus, goal, weight):
    """Backward Dijkstra: the least total weight(road) from every building to the goal."""
    dist = {goal: 0}
    queue = [(0, goal)]
    roads_in = campus["roads_in"]
    while queue:
        d, v = heapq.heappop(queue)
        if d > dist[v]:
            continue
        for u, e in roads_in.get(v, ()):
            nd = d + weight(e)
            if nd < dist.get(u, INF):
                dist[u] = nd
                heapq.heappush(queue, (nd, u))
    return dist


def _guess_tables(campus, world, goal):
    """Fastest time, least energy and least time + charging to the goal, from every building (kept per goal)."""
    tables = campus["guess_tables"].get(goal)
    if tables is None:
        tc, share = world.charge_time, campus["share"]
        tables = (_distance_to(campus, goal, lambda e: e.time + share * tc * e.energy),
                  _distance_to(campus, goal, lambda e: e.energy),
                  _distance_to(campus, goal, lambda e: e.time + tc * e.energy))
        campus["guess_tables"][goal] = tables
    return tables


# --------------------------------------------------------------------------------------------------------- the A* search
def _plan_to(state, parent):
    """Follow the parent links back from the goal state and return the actions in driving order."""
    plan = []
    while state in parent:
        state, action = parent[state]
        plan.append(action)
    plan.reverse()
    return plan


def solve(world, start, goal, battery):
    """Best plan (least time, or time + battery, see above) from start to goal with this battery: a list of ("move", v) / ("charge",); None = no route."""
    if start == goal:
        return []
    campus = _read_campus(world)
    time_to, energy_to, cost_to = _guess_tables(campus, world, goal)
    share = campus["share"]
    tc, cap, chargers, roads_out = world.charge_time, world.capacity, world.chargers, campus["roads_out"]

    def guess(u, b):
        """Least time still needed from building u with battery b (driving + the charging the battery forces)."""
        if u == goal:
            return 0
        t = time_to.get(u)
        if t is None:
            return INF                           # the goal cannot be reached from u
        return max(t + (1 - share) * tc * max(0, energy_to[u] - b), cost_to[u] - (1 - share) * tc * b)

    first_guess = guess(start, battery)
    if first_guess == INF:
        return None
    best_time = {(start, battery): 0}            # best known time to each (building, battery)
    parent = {}                                  # (building, battery) -> (previous state, action)
    expanded = {}                                # building -> [(battery, time)] of states already expanded there
    # queue order: guessed total time, then time so far, then MORE battery first (-battery)
    queue = [(first_guess, 0, -battery, start, battery)]
    while queue:
        _total, t, _neg_b, u, b = heapq.heappop(queue)
        if t > best_time[(u, b)]:
            continue                             # an older, slower entry for this state
        if u == goal:
            return _plan_to((u, b), parent)
        done = expanded.setdefault(u, [])
        if any(b2 >= b and t2 <= t for b2, t2 in done):
            continue                             # already here earlier with at least this battery: nothing new
        done.append((b, t))
        steps = [(e.to, b - e.energy, e.time + share * tc * e.energy, ("move", e.to)) for e in roads_out[u] if b >= e.energy]
        if u in chargers and b < cap:
            steps.append((u, b + 1, (1 - share) * tc, ("charge",)))
        for v, nb, dt, action in steps:
            nt = t + dt
            if nt < best_time.get((v, nb), INF):
                g = guess(v, nb)
                if g == INF:
                    continue
                best_time[(v, nb)] = nt
                parent[(v, nb)] = ((u, b), action)
                heapq.heappush(queue, (nt + g, nt, -nb, v, nb))
    return None
