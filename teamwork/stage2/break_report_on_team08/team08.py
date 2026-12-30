"""team08.py - delivery-robot route planner (project part A). Team 08.

A* over states (building, battery) with a ZERO-API-CALL heuristic (the "charger-chain" bound, see below).

State  = (building, battery)   battery is part of the state because it decides which roads are usable.
Actions:
  move   along a road u -> v   if battery >= energy      cost = road time,     battery -= energy
  charge at a charger           if battery < capacity     cost = charge_time,   battery += 1
Every number (capacity, charge_time, speed_max, ...) is read from `world` at run time; nothing is hard-coded.
"""
import heapq
import itertools
import math

CONTRACT = {"optimal": True}

# Guard against floating-point noise in the comparisons and the rounding below. Example: if D*m - b is mathematically
# the integer k but is computed as k + 1e-15, ceil gives k + 1, i.e. one charge too many (an OVERestimate).
# Every place eps is used, it makes h smaller (never larger), so it can never break admissibility.
_EPS = 1e-9

# ---------------------------------------------------------------------------------------------------------------------
# THE HEURISTIC
#
# Notation: d(x, y) = straight-line distance, s = world.speed_max, m = world.min_energy_per_meter,
#           tc = world.charge_time, cap = world.capacity. Declared guarantees used below, for every road:
#           length >= d(ends),   time >= length / s,   energy >= length * m.
#
# Basic bound (Phase 3):  any plan from (u, b) drives a road path of total length >= d(u, goal) (triangle inequality),
#   so travel time >= d/s; it uses energy E >= d*m, the battery never goes below 0 and each charge adds exactly 1 unit,
#   so the number of charges c >= E - b, and c is an integer: c >= ceil(d*m - b).
#
# Charger-chain bound (Phase 4, used here): the basic bound pretends the robot can charge anywhere. In reality, a plan
# that charges must drive to chargers, and between two charging stops it carries at most its battery. Split a plan at
# the buildings where it charges ("legs"):
#   first leg (from u):  energy <= b    -> straight-line length of the leg <= b / m
#   every later leg:     energy <= cap  -> straight-line length of the leg <= cap / m
# D(u, b) = length of the shortest STRAIGHT-LINE chain u -> c1 -> ... -> ck -> goal over chargers (k >= 0) that obeys
#           these two leg limits; D = infinity if there is none. Computed as
#   R(c)    = shortest legal chain from charger c to the goal (tiny Dijkstra over the chargers, once per goal),
#   D(u, b) = min( d(u, goal)        if d(u, goal)*m <= b                  (drive straight, no charging)
#                  d(u, c) + R(c)    for every charger c with d(u, c)*m <= b ).
# h(u, b) = D/s + max(0, ceil(D*m - b)) * tc        (the basic bound with d replaced by D >= d).
#
# ADMISSIBLE: the charging stops of any legal plan form one of the chains above, so the plan's total road length is
#   >= that chain's straight-line length >= D. As in the basic bound: travel >= D/s, charges >= ceil(D*m - b).
#   f(D) = D/s + max(0, ceil(D*m - b))*tc grows with D, so h = f(min over chains) <= the cost of every plan.
#   If no chain exists, no plan exists, so h = infinity is a correct bound (and A* prunes the state).
#
# CONSISTENT (h(x) <= cost(x, y) + h(y) for every action):
#  * move u -> v (length L, time t, energy e), battery b -> b - e. Every option of v is an option of u with one more
#    hop of length d(u, v) <= L:  if d(v, goal)*m <= b - e then d(u, goal)*m <= (L + d(v, goal))*m <= e + (b - e) = b;
#    if d(v, c)*m <= b - e then d(u, c)*m <= b likewise. So D(u, b) <= L + D(v, b - e). Then
#        D(u)/s <= L/s + D(v)/s <= t + D(v)/s,      D(u)*m - b <= e + D(v)*m - b = D(v)*m - (b - e),
#    and ceil, max(0, .) are non-decreasing, so h(u, b) <= t + h(v, b - e).
#  * charge at charger u, b -> b + 1 (only allowed when b + 1 <= cap). Option c = u gives D(u, b) <= R(u); every other
#    option has its first hop <= b/m <= cap/m, so it is also a legal chain from u and is >= R(u). Hence
#    D(u, b) = D(u, b + 1) = R(u), the time part is unchanged and the number of charges drops by at most 1:
#    h(u, b) <= tc + h(u, b + 1).
#  With a consistent h, a state's g is optimal the first time A* pops it, so a closed set without reopening is
#  correct (same as UCS). At the goal D = 0, so h = 0.
#  Dominance: D >= d(u, goal), so this h is never smaller than the basic bound -> A* expands no more states.
# ---------------------------------------------------------------------------------------------------------------------


def _dist(world, a, b):
    return math.dist(world.pos[a], world.pos[b])


def _charger_chains(world, goal):
    """R[c] for every charger c that has a legal chain to the goal (every hop's straight-line energy <= capacity).

    A Dijkstra over the chargers only, from the goal outwards, using straight-line distances: NO API calls.
    """
    m, cap = world.min_energy_per_meter, world.capacity
    chargers = list(world.chargers)

    def hop_ok(a, b):
        return _dist(world, a, b) * m <= cap + _EPS      # a full battery could, in principle, cover this hop

    R = {}
    pq = [(_dist(world, c, goal), c) for c in chargers if hop_ok(c, goal)]
    heapq.heapify(pq)
    while pq:
        r, c = heapq.heappop(pq)
        if c in R:
            continue
        R[c] = r
        for c2 in chargers:
            if c2 not in R and hop_ok(c2, c):
                heapq.heappush(pq, (r + _dist(world, c2, c), c2))
    return R


def _chain_bound(world, R, u, b, goal):
    """h(u, b) for the goal whose chains R were computed by _charger_chains (see the proofs above)."""
    m = world.min_energy_per_meter
    D = math.inf
    d_goal = _dist(world, u, goal)
    if d_goal * m <= b + _EPS:
        D = d_goal                                       # option: drive straight there, no charging
    for c, r in R.items():
        d_c = _dist(world, u, c)
        if d_c * m <= b + _EPS:
            D = min(D, d_c + r)                          # option: first charge at c, then a legal chain
    if D == math.inf:
        return math.inf                                  # no legal chain: the goal is provably unreachable
    charges = max(0, math.ceil(D * m - b - _EPS))        # round the COUNT of charges up, never the time
    return D / world.speed_max + charges * world.charge_time


def heuristic(world, building, battery, goal):
    """Admissible and consistent lower bound on the remaining time. Uses NO API calls.

    Recomputes R every time instead of caching it: R depends only on public world attributes and costs about
    #chargers^2 distance computations, and without a cache it can never be reused for a different world.
    solve() computes R once and uses exactly the same _chain_bound.
    """
    return _chain_bound(world, _charger_chains(world, goal), building, battery, goal)


# ---------------------------------------------------------------------------------------------------------------------
# THE SEARCH
# ---------------------------------------------------------------------------------------------------------------------

def solve(world, start, goal, battery):
    """Return a minimal-time plan (list of actions), [] if start == goal, or None if unreachable."""
    R = _charger_chains(world, goal)                     # once per query, local to this call
    return _astar(world, start, goal, battery, lambda u, b: _chain_bound(world, R, u, b, goal))


def _usable_roads(world, building, cache):
    """Roads out of `building`, fetched from the API at most ONCE per building per solve() call.

    Why the cache matters for the budget: the search visits up to (capacity + 1) states per building
    (same building, different battery). Without the cache every such state would call edges_from again,
    i.e. up to ~51-61 calls per building and thousands per query - far over the budget. With the cache
    the number of calls equals the number of DISTINCT buildings expanded (at most n).

    Only the FIRST road to each neighbour is kept, because the grader always uses the first matching road
    for ("move", v); a later parallel road could never be executed as planned.
    """
    if building not in cache:
        roads = []
        seen = set()
        for e in world.edges_from(building):
            if e.to not in seen:
                seen.add(e.to)
                roads.append(e)
        cache[building] = roads
    return cache[building]


def _successors(world, state, cache):
    """Legal (action, next_state, step_cost) triples from `state`."""
    u, b = state
    result = []
    for e in _usable_roads(world, u, cache):
        if b >= e.energy:
            result.append((("move", e.to), (e.to, b - e.energy), e.time))
    if u in world.chargers and b < world.capacity:      # grader: charging when battery >= capacity is illegal
        result.append((("charge",), (u, b + 1), world.charge_time))
    return result


def _rebuild_plan(parent, state):
    """Follow parent pointers back to the start and return the actions in forward order."""
    plan = []
    while state in parent:
        state, action = parent[state]
        plan.append(action)
    plan.reverse()
    return plan


def _astar(world, start, goal, battery, h):
    """A* over (building, battery). h(u, b) must be a CONSISTENT lower bound on the remaining time.

    h may return infinity: that is a proof that the goal cannot be reached from that state, so the state is
    not even put in the frontier (it could never be part of a plan, and expanding it would waste API calls).
    """
    cache = {}                                   # building -> usable roads; local, so never shared between worlds
    start_state = (start, battery)
    h_start = h(start, battery)
    if h_start == math.inf:
        return None                              # a lower bound of infinity: no plan exists
    g = {start_state: 0}                         # best known cost to each state
    parent = {}                                  # state -> (previous state, action that led here)
    closed = set()
    tie = itertools.count()                      # last tie-break; also keeps the heap from comparing states
    # Heap entries: (f, -g, counter, state). Among equal f we pop the LARGER g first: it is closer to the goal,
    # so a goal state with f == C* tends to be popped before other f == C* states are expanded (fewer calls).
    # This only changes the order among equal f, so optimality is unaffected.
    frontier = [(h_start, 0, next(tie), start_state)]
    while frontier:
        _, _, _, state = heapq.heappop(frontier)
        if state in closed:
            continue                             # stale heap entry (a cheaper copy was already expanded)
        closed.add(state)
        # Goal test when POPPED, not when generated: a state may first be generated through an expensive path
        # and later through a cheaper one. Only when it is popped is its cost known to be minimal (h is
        # consistent, see above). Bonus: we return before calling edges_from(goal), so the goal costs no call.
        if state[0] == goal:
            return _rebuild_plan(parent, state)
        for action, nxt, step in _successors(world, state, cache):
            new_g = g[state] + step
            if nxt not in closed and new_g < g.get(nxt, math.inf):
                h_next = h(nxt[0], nxt[1])
                if h_next == math.inf:
                    continue                     # dead end (proven by h): never worth expanding
                g[nxt] = new_g
                parent[nxt] = (state, action)
                heapq.heappush(frontier, (new_g + h_next, -new_g, next(tie), nxt))
    return None                                  # no plan exists
