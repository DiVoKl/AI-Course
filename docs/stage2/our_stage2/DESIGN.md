# Team 09 – Part B design document: fleet scheduler

Files: `team09_scheduler.py` (scheduler), `team09_router.py` (router). [a]-[i] = a change in part 2 of the bug-hunt
report: the problem, the fix and the measurement before and after.

## Results of the final version

Official grader runs. To have more results to study, we also ran 100 extra public days (8001-8100) and 30 hidden-size
days (8001-8030), static and dynamic, on our test bench; they are not graded. "Share" = part of the way from the
baseline to the best known cost, as the grader computes it.

| static days | our cost | share |
|---|---|---|
| public 1 / 2 / 3 | 1,978 / 2,313 / 940 | 103% |
| hidden size 1 / 2 / 3 / 4 / 5 / 77 / 78 | 1,985 / 15,896 / 1,890 / 1,941 / 13,145 / 4,600 / 3,104 | 101 / 112 / 99 / 98 / 99 / 128 / 119%, **110% together** |
| personal day 1009 | 707.5 | = best known |

| dynamic days | ours | baseline |
|---|---|---|
| public 1 / 2 / 3 | 9,455 / 11,551 / 8,537 | 13,200 / 33,072 / 55,308 |
| hidden size 1 / 2 / 3 | 13,371 / 47,931 / 9,910 | 41,690 / 86,232 / 11,053 |
| personal day 1009 | 3,411 | 39,070 |
| 100 public days 8001-8100, total | 1,086,246 – 97 better / 3 worse | 2,835,237 |
| 30 hidden-size days 8001-8030, total | 725,010 – better on 30 of 30 | 1,948,607 |

- **Reliability:** 0 stranded robots, 0 missed orders, 0 warnings, 0 router errors on every grader day; longest
  `schedule()` 22.4 s of 30 s, longest `replan()` 2.28 s of 5 s.
- **The 3 worse days (8036 +44%, 8080 +80%, 8082 +8%) – accepted:** days 8001-8100 are our test area, not graded.
  The cause is late orders [f]; no change we found wins them without costing more elsewhere.

## a. How we defined the problem

- **Variables:** for every robot, an *ordered list of orders*. Charging comes from a fixed rule (c), routes from the
  router, times from the clock.
- **Hard constraints:** each order at most once; one parcel per robot; no pickup before release or before it is known;
  one robot per charger; no robot left unable to reach a charger; schedule() <= 30 s, replan() <= 5 s.
- **Soft constraints:** weighted lateness (1 or 3 per second), 0.05 per second of work, 7,200 x weight per missed
  order; on dynamic days also waiting at a pickup (f).
- **Why only the order lists:** charging per order is a small local choice, decided inside the evaluation, so the space
  stays n! orders. **Rejected:** searching charging stops too – an exact oracle shows we already find the best plans.
- **Oracle:** tries all 720 plans of a tiny day (2 robots, 5 orders) with `ctx.simulate`, one fixed charging rule
  (charge to full). With that rule our search found its best plan on 9 of 10 tiny days (day 5 needed [e]).

| tiny day | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| oracle | 353.65 | 256.75 | 345.45 | 360.70 | 366.30 |
| ours | 345.95 | 251.05 | 344.85 | 360.70 | 355.80 |

  We are *below* the oracle on 4 days: it always charges to full, so it does not try our partial charging (c).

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
  every restart cools down on a slow machine too: share 61% -> 70% on a 2x slower machine. [b]

## c. When we charge, and how we prevent a robot from getting stuck

- **Rule:** per order, the cheapest of drive straight / charge first / charge on the way, allowed only if the robot
  ends at the dropoff with at least `reserve(dropoff)` = the router's energy to the nearest charger.
- **Partial charging:** a stop may charge only what the order needs + the reserve; charging left for later is priced
  at 0.05 per second. With charger queues and a 3rd `replan()` restart: static -5.6%, worse days 7 -> 3. [c]
- **Real-energy reserve:** a straight-line reserve is too low on 48 of 53 buildings (1.61x) and leaves robots unable
  to reach a charger. [bug hunt, section 4]
- **Charger margin (our addition):** a robot sent to a charger must be able to reach *another* one, so a removed charger
  does not strand it: 2 of 3 strandings removed, normal days within noise. **Known cost:** few chargers cost more. [g]
- **Final choice with and without the margin:** the margin sometimes adds needless stops, so the final choice also
  tries every candidate without it: static -3.0%, dynamic -5.0%. [h]
- **Result:** 0 stranded robots on all grader days, 30 stress days and 67 random `break_it_b` days.

## d. What the router does not know, and how we compensate

The router finds the fastest route for *one* robot from A to B with a given battery. It does not know:

| it does not know | consequence | what the scheduler does |
|---|---|---|
| what the robot does next | arrives with the minimum battery, may be trapped | reserve at the dropoff (c) |
| that a charger may vanish | plans to reach a charger with 0 spare | charger margin (c) |
| other robots | no charger queues in its times | charger timetable, final choice with `ctx.simulate` (b) |
| the clock, releases, deadlines | – | the order lists and the waiting penalty (f) |

Router changes: it returns `None` for "no route" (part A's `[]` is an invalid plan in part B), and it keeps the map
across requests – the same routes, about 4x faster, so more search fits in the time (share 104% -> 108%). [d]

**Rejected:** telling the router about the other robots (charger queues). It plans one robot at a time and the
grader gives it no other robots' plans; the scheduler sees all robots, so the charger timetable (b) belongs there.

## e. A case where a lower cost does not mean better service

A missed order costs 7,200 x weight, less than one delivered over 2 hours late. On public day 2 (static) our plan
delivers orders 25 and 13 at 7,803 and 9,945 s late; dropping them would cut the cost by 3,348 (~5%) – and two
customers would get nothing. We never drop an order.

## f. What replan() does, and why 5 seconds are enough

- Plans all pending orders from where each robot will be free (a robot always finishes its current task).
- **Two starts:** rebuild (greedy from scratch) and repair (previous lists + new orders at their cheapest place), then
  3 annealing restarts; `ctx.simulate(plan, state)` picks the best. Over 13 dynamic days repair won 116 replans and
  rebuild 74 – neither dominates, so both are kept.
- **Waiting penalty (dynamic days):** 0.05 per second a robot would wait at a pickup, because a waiting robot is locked
  into its task while urgent new orders need it. 0.1 against none: 294,881 -> ~203,000 on 13 days; 0.05 against 0.1:
  -2.9% on 100 days. [i]
- **Every event kind** runs the same code; tested with an unknown kind, a fake `robot_stranded`, a removed road and
  slower charging – no crash. If anything raises, the greedy plan is returned.
- **Why 5 s is enough:** longest `replan()` 3.1 s on 140 dynamic days, 2.28 s in the official run; the search stops
  with 2 s left as a margin for a slower grader.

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
| official grader run | **110%** | 98% |

- **Decision:** all speeds give 102-113%, and none of 10,000 random sets of 5 days fell below 90%. **Rejected:** 75% and
  50% – safer, but 3-7 points fewer when kept. Unmeasured risks: other days, a busy grader, a better "best known".
