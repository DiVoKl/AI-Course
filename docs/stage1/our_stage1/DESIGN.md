# Stage 1 (`team09.py`): algorithm and design

This note describes the implementation in `team09.py`. The solver plans for a
delivery robot on a directed road graph. A road has a destination, length,
travel time, and energy cost. At a building with a charger, the robot may
restore one battery unit for `world.charge_time` seconds.

## Objective and search state

The objective is to minimize **total elapsed time**: road travel time plus
charging time. The search state is `(building, battery)`, not just the
building. Reaching the same building with different battery levels can lead
to different costs and available routes, so those are distinct states.

`solve` runs A*:

- `g[(u, b)]` is the least elapsed time found so far to reach building `u`
  with battery `b`.
- `heuristic(world, u, b, goal)` estimates a lower bound on the remaining
  time.
- The priority queue is ordered by `f = g + h`. Ties prefer smaller `g`, then
  more remaining battery.
- A road transition is available only when the current battery covers its
  energy cost. A charge transition is available only at a charger and below
  capacity. Their exact times are added to `g`.

The most important correctness requirement is that `h` never overestimates
the least possible remaining time. `CONTRACT = {"optimal": True}` promises
that the returned plan is optimal; the grader checks the heuristic against
that promise. The selected heuristic is also consistent, so when a goal state
is removed from the queue it has optimal cost.

## Heuristic modes

`HEURISTIC_MODE` selects the implementation. It is currently set to
`"geometric"`.

### Geometric (default)

`_h_geometric` uses the straight-line distance `d` from the current building
to the goal:

```text
drive lower bound = d / speed_max
minimum energy     = ceil(d * min_energy_per_meter)
h                  = drive lower bound
                     + charge_time * max(0, minimum energy - current battery)
```

`EPS` avoids rounding a value just above an integer up by an extra unit due
to floating-point error. At the goal the estimate is zero.

This is a lower bound because roads cannot be shorter than the straight-line
distance, cannot be driven faster than `speed_max`, and cannot consume less
than `min_energy_per_meter` per meter. Any energy deficit must be replenished
one unit at a time, at the stated charging time. The travel-time and
charge-time parts measure separate unavoidable costs, so they can be added.

This mode is the default because it needs no road queries to calculate the
heuristic. The search still queries outgoing roads to expand states, but each
building's outgoing list is fetched at most once.

### Relaxed-graph alternative

Setting `HEURISTIC_MODE = "relaxed"` selects `_h_relaxed`. `_prepare` runs
three reverse Dijkstra searches from the goal on the real road graph, using:

- road travel time (`HT`);
- road energy (`HE`);
- `road time + charge_time * road energy` (`HC`).

It combines these independent lower bounds:

```text
h = max(
    HT[u] + charge_time * max(0, HE[u] - battery),
    HC[u] - charge_time * battery
)
```

The graph relaxation ignores battery capacity and can consider roads that
the action format cannot distinguish between parallel roads. Those relaxations
can make the estimate optimistic, but not too large. For the actual search,
parallel roads are reduced to the first road to each destination because a
`("move", destination)` action makes the simulator take that first road.

This mode can use more accurate road time and energy information than the
geometric mode, which can guide A* more strongly. Its setup queries incoming
edges with `edges_to`; each destination's incoming list is cached, so it
makes at most one such call per queried building for a world. The search also
uses the forward graph reconstructed during setup. It costs more preprocessing
and memory than the geometric mode, and its heuristic setup consumes the
world's edge-query budget. The default is therefore the simpler, zero-query
heuristic.

Both modes return infinity when they can establish that the goal is
unreachable (the geometric mode generally cannot establish graph
unreachability by itself). `solve` then returns an empty plan.

## Caching and edge-query budget

The module-level `_MEMO` avoids repeating counted calls to `world.edges_from`
and `world.edges_to`:

- `_ensure_world` detects a different world by **object identity** and clears
  all cached data. It does not use `id(world)`, which could be reused after an
  object is freed.
- `_edges_from` fetches a building's outgoing edges once and stores them in
  `_MEMO["out"]`. It keeps only the first edge to each destination because
  that is the edge the grader executes for a move action.
- `_edges_to` similarly fetches and stores incoming edges in
  `_MEMO["inn"]`.
- In relaxed mode, `_prepare` caches its distances and reconstructed outgoing
  graph for the current goal. Changing goals reruns the reverse searches, but
  already-fetched incoming lists are reused.

The world is expected to remain unchanged while these cached results are in
use. The grader runs queries in fresh processes, and the implementation also
handles multiple distinct world objects used in one process by clearing the
memo when the object changes.

## How a plan is traced back

Whenever `solve` finds a cheaper route to a successor state, it records:

```text
parent[successor_state] = (previous_state, action)
```

The state includes both building and battery, so the record preserves exactly
which transition was taken. Once A* pops a goal state,
`_reconstruct(parent, goal_state)` follows these links backward to the initial
state, collects each action, and reverses the list. This produces the forward
plan expected by the simulator. The start-equals-goal case returns an empty
plan immediately; exhausted search or a proven unreachable goal also returns
an empty plan.

## Function guide

| Function | Responsibility |
| --- | --- |
| `_ensure_world(world)` | Initialize or clear the module memo when the world object changes. |
| `_edges_from(world, u)` | Get and cache outgoing edges; retain the first edge per destination. |
| `_edges_to(world, v)` | Get and cache incoming edges for reverse graph searches. |
| `_neighbours(world, u, goal)` | Supply successors from outgoing-edge cache in geometric mode, or from the prepared graph in relaxed mode. |
| `_h_geometric(world, u, b, goal)` | Compute the straight-line travel and unavoidable charging lower bound. |
| `_reverse_dijkstra(world, goal, weight)` | Find minimum weighted path costs to the goal by traversing incoming edges. |
| `_prepare(world, goal)` | Build/cache relaxed-mode time, energy, and combined distances, plus a forward adjacency list. |
| `_h_relaxed(world, u, b, goal)` | Combine relaxed-graph lower bounds; return infinity if the graph shows no route to the goal. |
| `heuristic(world, building, battery, goal)` | Dispatch to the heuristic selected by `HEURISTIC_MODE`. |
| `_successors(world, u, b, goal)` | Yield each legal move and, if permitted, a one-unit charge with its exact time and action. |
| `_dominated(closed_list, b, c)` | Discard a state when a previously closed state at the same building has at least as much battery and no greater time. |
| `_reconstruct(parent, s)` | Follow parent links from a goal state and return actions in forward order. |
| `solve(world, start, goal, battery)` | Run A*, maintain costs/parents, apply dominance pruning, and return a plan. |

`CONTRACT`, `HEURISTIC_MODE`, `INF`, and `EPS` are module-level settings or
constants. `_MEMO` holds the cache described above.

## Changing the heuristic: what to include

The heuristic estimates **remaining objective time**, not general route
quality. It may account for movement time, charging time, distance, and
energy only when the resulting value is guaranteed to be a lower bound for
every possible completion.

- A road-graph travel-time lower bound and a geometric distance divided by
  `speed_max` are both valid travel-time lower bounds. They overlap; adding
  them would usually count travel twice. Use the stronger one, or their
  `max`, unless a proof shows the terms represent separate costs.
- A lower bound on charging is valid when it counts only charging that every
  completion must do. Energy deficit estimates can provide such a bound.
  Adding a guessed number of stops or charge units can overestimate.
- Distance by itself is not elapsed time. It can be converted to a travel-time
  lower bound with a proven maximum speed, as the geometric mode does.
- Road time and energy can be combined carefully, as in relaxed mode:
  travel time plus the cost of the minimum unavoidable recharging. The
  `HC - charge_time * battery` term is another lower bound, and the code takes
  the maximum of the two bounds rather than summing potentially overlapping
  estimates.
- A heuristic that adds a penalty, average, or predicted detour merely because
  it seems likely can exceed the actual remaining time. That can make A*
  return a non-optimal plan despite the `optimal` contract. If a desired term
  cannot be proved to be a lower bound, keep it out of `h` (or use it only as
  a tie-breaker that does not change `g + h`).

The search already charges exact movement time and exact charging time in
`g`. Adding those same costs to `g` again would be incorrect. A stronger,
safe heuristic can reduce explored states and runtime, but computing it may
consume more edge-query budget and memory. A weaker valid heuristic preserves
optimality but can cause more search. Any heuristic change should be checked
for goal-zero behavior, admissibility, consistency, and edge-budget use, then
compared with the oracle on small worlds.
