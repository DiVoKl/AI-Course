"""
team09_router.py - part B router (team 9). Plan B12, adopted 15.12 (TEST_LOG B30). Same exact A* over (building, battery)
as the stage 1 router (stage1/our_stage1/team09.py), with two changes that make it faster without changing the answer:
  1. The campus map is kept ACROSS route requests. Every request still reads the whole road list through
     world.edges_from (one call per building, well inside the call budget) and compares it with the stored copy,
     so a changed campus (world_change) is detected and the map is rebuilt.
  2. The A* guess is the "relaxed" heuristic of design B (exact fastest time / least energy / time+charging to the
     goal, three backward Dijkstras), computed once per (campus, goal) and kept, instead of the straight-line guess.
     It is admissible and consistent (proof in the part A design document), so the first goal popped is optimal.
"""
import heapq

CONTRACT = {"optimal": True}
INF = float("inf")
_G = {"sig": None}            # the stored campus: signature, forward roads, backward roads, per-goal tables


def _campus(world):
    """Read the road list (n calls), compare with the stored one, rebuild when it differs."""
    out = {}
    for u in world.nodes:
        first = {}
        for e in world.edges_from(u):
            first.setdefault(e.to, e)            # parallel roads u -> v: ("move", v) drives the FIRST one only
        out[u] = tuple(first.values())
    sig = (tuple(out[u] for u in world.nodes), world.chargers, world.capacity, world.charge_time)
    if sig != _G["sig"]:
        inn = {}
        for u, edges in out.items():
            for e in edges:
                inn.setdefault(e.to, []).append((u, e))
        _G.clear()
        _G.update(sig=sig, out=out, inn=inn, goals={})
    return _G


def _backward(G, goal, weight):
    dist = {goal: 0}
    pq = [(0, goal)]
    inn = G["inn"]
    while pq:
        c, v = heapq.heappop(pq)
        if c > dist[v]:
            continue
        for u, e in inn.get(v, ()):
            nc = c + weight(e)
            if nc < dist.get(u, INF):
                dist[u] = nc
                heapq.heappush(pq, (nc, u))
    return dist


def _tables(G, world, goal):
    t = G["goals"].get(goal)
    if t is None:
        tc = world.charge_time
        t = (_backward(G, goal, lambda e: e.time), _backward(G, goal, lambda e: e.energy),
             _backward(G, goal, lambda e: e.time + tc * e.energy))
        G["goals"][goal] = t
    return t


def solve(world, start, goal, battery):
    if start == goal:
        return []
    G = _campus(world)
    HT, HE, HC = _tables(G, world, goal)
    tc, cap, chargers, out = world.charge_time, world.capacity, world.chargers, G["out"]

    def h(u, b):
        if u == goal:
            return 0
        ht = HT.get(u)
        if ht is None:
            return INF
        return max(ht + tc * max(0, HE[u] - b), HC[u] - tc * b)

    h0 = h(start, battery)
    if h0 == INF:
        return None
    g = {(start, battery): 0}
    parent = {}
    closed_at = {}
    pq = [(h0, 0, -battery, start, battery)]
    while pq:
        _f, c, _nb, u, b = heapq.heappop(pq)
        if c > g[(u, b)]:
            continue
        if u == goal:
            plan = []
            s = (u, b)
            while s in parent:
                s, action = parent[s]
                plan.append(action)
            plan.reverse()
            return plan
        lst = closed_at.setdefault(u, [])
        if any(b2 >= b and c2 <= c for b2, c2 in lst):
            continue
        lst.append((b, c))
        succ = [(e.to, b - e.energy, e.time, ("move", e.to)) for e in out[u] if b >= e.energy]
        if u in chargers and b < cap:
            succ.append((u, b + 1, tc, ("charge",)))
        for v, nb, cost, action in succ:
            nc = c + cost
            if nc < g.get((v, nb), INF):
                hv = h(v, nb)
                if hv == INF:
                    continue
                g[(v, nb)] = nc
                parent[(v, nb)] = ((u, b), action)
                heapq.heappush(pq, (nc + hv, nc, -nb, v, nb))
    return None
