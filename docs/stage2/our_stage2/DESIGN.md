# Team 09 – Part B design document: fleet scheduler

Files: `team09_b.py` (scheduler), `team09.py` (router, our part A file, improved – see d). [a]-[l] = a change in part 2
of the bug-hunt report: the problem, the fix and the measurement before and after. **13 days** = public 1-5, 1009, hidden
size 1-5, 77, 78; **140 days** = public 1-3 and 8001-8100, hidden size 1-5, 77, 78 and 8001-8030.

## Results of the final version

Official grader runs of 27.12, plus 230 extra dynamic days, not graded; 8101-8200 and the hidden-size ones were used for no
decision. "Share" = part of the way from the baseline to the best known cost, as the grader computes it.

| static days | our cost | share |
|---|---|---|
| public 1 / 2 / 3 | 1,466 / 2,280 / 926 | 109% |
| hidden size 1 / 2 / 3 / 4 / 5 / 77 / 78 | 2,043 / 18,608 / 1,877 / 1,858 / 11,765 / 4,784 / 2,672 | 100 / 100 / 100 / 100 / 108 / 126 / 123%, **109% together** |
| personal day 1009 | 707.5 | = best known |

| dynamic days | ours | baseline |
|---|---|---|
| public 1 / 2 / 3 | 10,075 / 12,397 / 8,828 | 15,345 / 32,914 / 55,308 |
| hidden size 1 / 2 / 3 | 11,283 / 37,349 / 6,750 | 41,690 / 86,232 / 11,053 |
| personal day 1009 | 5,345 | 38,470 |
| 200 public days 8001-8200, total | 2,078,782 – 191 better / 9 worse | 5,739,132 |
| 30 hidden-size days 8001-8030, total | 720,588 – better on 30 of 30 | 1,948,607 |
| team 10's break, days 7173 / 7337 | 18,122 / 20,194, all orders delivered | 58,662 / 46,823 |

- **Reliability:** 0 stranded robots, 0 missed orders, 0 warnings, 0 router errors on every grader day; longest
  `schedule()` 25.2 s of 30 s, longest `replan()` 3.1 s of 5 s (3.3 s in all our tests).
- **The 9 worse days – accepted** (6 by more than 10%, the worst 8162 +156%): the cause is late orders [f]; no change we found wins them
  without costing more elsewhere.
- **New since 19.12:** [j], [k], [l]. Single dynamic days move both ways (public 1: 7,019 -> 10,075, hidden size 3: 11,100 -> 6,750), so
  we decide on totals over many days.

## a. How we defined the problem

- **Variables:** for every robot, an *ordered list of orders*. Derived, not searched: charging (a fixed rule, c), routes
  (the router), times (the simulated clock).
- **Hard constraints (the rules):** each order at most once; one parcel per robot; no pickup before release or before it
  is known; one robot per charger at a time (the simulator queues the rest); schedule() <= 30 s, replan() <= 5 s. **Our
  own hard rule:** no robot left unable to reach a charger – a stranded robot loses its parcel and its orders (c).
- **Soft constraints (the official cost):** weighted lateness (1 or 3 per second), 0.05 per second of work, 7,200 x weight
  per missed order. On dynamic days our *search* also prices waiting at a pickup, busy robots and waiting orders
  (f) – our heuristics, not part of the graded cost.
- **Why only the order lists:** charging per order is a small local choice, decided inside the evaluation, so the search
  only orders and splits the orders. **Rejected:** searching charging stops too – the extended oracle below shows that
  this costs us 3.4% on tiny days, while it would multiply the search space by the charging choices per order.
- **Oracle:** for a tiny day (2 robots, 5 orders) it tries all 720 splits and orders, and for every order every charging
  choice (no stop or a stop at any charger, to full or just enough); the cheapest plans are scored with `ctx.simulate`.
  It keeps the reserve (c) but not our charger margin.

| tiny day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| oracle | 322.20 | 223.75 | 337.95 | 352.30 | 345.10 | 281.55 | 267.30 | 327.80 | 308.10 | 252.00 | 3,018.05 |
| ours | 344.40 | 250.00 | 344.85 | 360.70 | 355.90 | 281.55 | 271.80 | 337.00 | 308.10 | 267.15 | 3,121.45 |

Ours is +3.4% in total, equal on days 6 and 9, at most +11.7% (day 2). With the charging rule fixed, the old oracle
(orders only) showed the search itself finds the best order on 9 of 10 days (day 5 needed [e]), so the gap is in the
charging choices: partly our margin, which costs +1.3% on tiny days but is within noise on full-size days [g].

## b. Algorithm, representation, neighbours, evaluation

- **Algorithm:** simulated annealing (lesson 4) from the greedy plan, 4 restarts; the final plan is chosen among greedy
  and every restart's best by `ctx.simulate` (the real cost), each with and without the charger margin (c).
- **Rejected: hill climbing** (the same search, accepting only better moves; 1 run per day): on the 7 hidden-size
  static days it cost 12.9% more (share 106% against 113%, worse on 5 of 7); on public days 1-3 it won day 1 only.
- **Neighbours:** relocate one order, swap two, reverse a segment (2-opt), move a block of 2-3 (or-opt), and on static
  days a **cross-exchange** (swap the tails of two robots' lists): static -4.6% / -6.1%, dynamic +14% / +3.7%. [e]
- **Evaluation:** a fast estimate (lateness + 0.05 x work) from memoised router legs; a move re-decodes only the two
  changed robot tails: ~0.1 ms, ~196,000 moves per hidden-size day. **Rejected:** `ctx.simulate` in the loop – exact,
  but 2.4-3.0 ms per call: only 10,000-12,000 states in 30 s, 23-30x fewer.
- **Availability cost (dynamic days):** a price for every second a plan keeps a robot busy while orders can still
  arrive, so robots stay free for them: -1.9% on public dynamic days. [f]
- **Charger queues:** all charging stops go on one timetable per charger and the waiting is added to the estimate.
  Without it, plans rated ~1,900 really cost 2,711-3,273; with it, charger waiting fell 20% on 140 days. [a] [c]
- **Time:** the temperature follows the larger of iteration and time progress, and restarts share the time fairly, so
  every restart cools down on a slow machine too: on an earlier version, share 61% -> 70% on a 2x slower machine; the
  final version reaches 111-113% there (g). The search stops by `ctx.time_left()`, not a fixed iteration count. [b]

## c. When we charge, and how we prevent a robot from getting stuck

- **Rule:** per order, the cheapest of drive straight / charge first / charge on the way, allowed only if the robot
  ends at the dropoff with at least `reserve(dropoff)` = the router's energy to the nearest charger.
- **Partial charging:** a stop may charge only what the order needs + the reserve; charging left for later is priced
  at 0.05 per second. With charger queues and a 3rd `replan()` restart: static -5.6%, worse days 7 -> 3. [c]
- **Real-energy reserve:** a straight-line reserve is too low on 48 of 53 buildings (1.61x) and leaves robots unable
  to reach a charger. [bug hunt, section 4]
- **Blocked orders (team 10's break) [j]:** the *fastest* way to a charger can need more battery than another one, so our reserve could be higher
  than any robot can have, and the order was never delivered. Such an order now uses the least battery that reaches a charger.
  **Rejected:** the same for every order (+1.8% over 159 runs).
- **Charger margin (our addition):** a robot sent to a charger must be able to reach *another* one, so a removed charger
  does not strand it: 2 of 3 strandings removed, normal days within noise. **Known cost:** few chargers cost more. [g]
- **Final choice with and without the margin:** the margin sometimes adds needless stops, so the final choice also
  tries every candidate without it: static -3.0%, dynamic -5.0%. [h]
- **Result:** 0 stranded robots and 0 missed orders on all grader days, 15 stress days and 40 `break_it_b` days with team 10's settings.
- **Known weakness – a charger that disappears during the day:** with the busiest charger removed (8 days, 24 runs), 16 robots were
  stranded. Of 6 we traced, 4 had a stop that the *router* added inside a leg, arriving with ~0, which our margin never saw. **Rejected:**
  avoiding such legs halved the strandings but cost +4.5% on normal days. On public days 1-5 we still cost 418,991 against
  1,157,765 for the baseline: `replan()` gives a stranded robot's orders to the others.

## d. What the router does not know, and how we compensate

The router finds the route for *one* robot from A to B with a given battery. It does not know:

| it does not know | consequence | what the scheduler does |
|---|---|---|
| what the robot does next | arrives with the minimum battery, may be trapped | reserve at the dropoff (c) |
| that a charger may vanish | plans to reach a charger with 0 spare | charger margin (c) – not for stops the router adds |
| that used battery must be charged later | the fastest route can be a bad deal | low-energy routes, below [k] |
| other robots | no charger queues in its times | charger timetable, final choice with `ctx.simulate` (b) |
| the clock, releases, deadlines | – | the order lists and the waiting penalty (f) |

Router changes: it returns `None` for "no route" (part A's `[]` is an invalid plan in part B), and it keeps the map
across requests – the same routes, about 4x faster, so more search fits in the time (share 104% -> 108%). [d]

**Low-energy routes [k]:** with a small battery (under 50) or chargers close by, the router minimises time + half the time to charge the
used battery again. Day 7173: 17 s slower, but 48 s of charging saved. Team 10's settings -4.7%, 200 normal public days +0.3% (noise).

**Rejected:** telling the router about the other robots (charger queues). It plans one robot at a time and the
grader gives it no other robots' plans; the scheduler sees all robots, so the charger timetable (b) belongs there.

## e. A case where a lower cost does not mean better service

A missed order costs 7,200 x weight, less than one delivered over 2 hours late. On public day 2 (static) our plan
delivers orders 25 and 13 at 7,803 and 9,945 s late; dropping them would cut the cost by 3,348 (~5%) – and two
customers would get nothing. We never drop an order.

## f. What replan() does, and why 5 seconds are enough

- Plans all pending orders from where each robot will be free (a robot always finishes its current task).
- **Two starts:** rebuild (greedy from scratch) and repair (previous lists + new orders at their cheapest place), then
  3 annealing restarts; `ctx.simulate(plan, state)` picks the best. Over 190 replans on the 13 days, repair won 116
  and rebuild 74 – neither dominates, so both are kept.
- **Waiting penalty (dynamic days):** 0.05 per second a robot would wait at a pickup, because a waiting robot is locked
  into its task while urgent new orders need it. 0.1 against none: 294,881 -> ~203,000 on the 13 days; 0.05 against 0.1:
  -2.9% on 100 days. [i]
- **Fast orders first (3+ robots) [l]:** every order pays 0.02 per second until it is delivered, and 0.1 in the last 10 minutes before its
  deadline: quick orders are done early, and no order is pushed back until it is late. 200 public days **-5.1%** (-4.7% on the 100
  unseen), 30 unseen hidden-size days -1.7% (not proven). With 2 robots +18.5%, so it is off there.
- **Every event kind** runs the same code; tested with an unknown kind, a fake stranded-robot event, a removed road and
  slower charging – no crash. If anything raises, the greedy plan is returned – never `None`, which would leave new
  orders unassigned.
- **Why 5 s is enough:** the search stops when 2 s are left (`ctx.time_left()`), a margin for a slower grader; the final
  `ctx.simulate` choice runs after it. Longest `replan()` 3.1 s in the official run, 3.3 s in all tests.

## g. Our CONTRACT: `{"improve": 0.9}`

- **The percentage:** of the way from the baseline's cost to the best known cost, over all hidden static days added
  together (0% = the baseline, 100% = the best known, above = better). A kept promise of 90 / 75 / 50% gives 25 / 22 /
  18 points of 25, a missed one 10 / 10 / 8 – so 90% pays only if we are clearly above it.
- **How we measured:** the 7 hidden-size static days with a known best cost, each day alone, 3 runs; at 3 computer
  speeds – our PC, and 2x and 3x slower ones simulated by stopping the search earlier.

| computer | share of the 7 days together, 3 runs | weakest single day |
|---|---|---|
| our PC | 110 / 109 / 113% | 96% |
| 2x slower | 113 / 111 / 111% | 94% |
| 3x slower | 106 / 102 / 103% | 87% |
| official grader run, 19.12 / 27.12 | 110% / **109%** | 97% / 100% |

- **Decision:** all speeds give 102-113%, and none of 10,000 random sets of 5 days fell below 90%. **Rejected:** 75% and
  50% – safer, but 3-7 points fewer when kept. Unmeasured risks: other days, a busy grader, a better "best known".
