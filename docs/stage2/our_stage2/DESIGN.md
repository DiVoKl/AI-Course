# Team 09 – Part B design document: fleet scheduler

Files: `team09_b.py` (scheduler), `team09.py` (part A router). Every number below was measured with the course
grader or our test tools; the commands and raw outputs are in `archive/TEST_LOG.md` and `measurements/`.

**Results in one table** (final version; "share" = part of the way from the baseline to the best known cost):

| | ours | baseline |
|---|---|---|
| public static days 1 / 2 / 3 | 1,978 / 2,313 / 940 (share 103%) | 4,687 / 8,558 / 2,645 |
| hidden-size static days 1-5, 77, 78 (each day run alone) | share 109% (98-122% per day) | 0% |
| 100 public days 8001-8100, **static**, total | 258,170 – 91 better / 9 within 10% / **0 worse** | 786,347 |
| 100 public days 8001-8100, **dynamic**, total | 1,086,246 – 95 better / 3 within 10% / 2 worse | 2,835,237 |
| 30 hidden-size days 8001-8030, static / dynamic | 176,008 / 725,010 – better on 30 of 30 / 30 of 30 | 652,836 / 1,948,607 |
| stranded robots / missed orders / warnings / router errors | 0 on every grader day | – |

Measured on 16.12 with the test bench `stage2/bench/bench.py`, public days 8001-8100 four at a time, hidden-size days one at a
time (every run stored in `bench/results.db`; noise between two identical runs of 100 dynamic days: +-0.4% on the total).
This is the version with plans B12 (fast router) and B6 (availability cost), adopted 15.12, and B5 (partial charging), B8
(charger queues) and B4 (3 `replan()` restarts), adopted 16.12: against B12 + B6 static days are 5.6% cheaper, dynamic days
cost the same (+0.5%), and 2 days instead of 4 are lost to the baseline (280 runs, TEST_LOG B31). The numbers of the earlier steps are in `archive/TEST_LOG.md`.

## a. How we defined the problem

- **Variables (what we decide):** for every robot, an *ordered list of orders*. Everything else is derived: the
  charging tasks come from a fixed rule (question c), the routes from the router, the times from the clock.
- **Hard constraints (never broken):** each order at most once; a robot carries one parcel; pickup not before
  release or before the order is known; charging only at chargers, one robot per charger; a robot must never be left
  where it cannot reach a charger; schedule() <= 30 s and replan() <= 5 s CPU.
- **Soft constraints (they only cost):** weighted lateness (1 or 3 per second), 0.05 per second of work, 7,200 x
  weight for a missed order; on dynamic days also waiting at a pickup (question f).
- **Why only the order lists:** the charging decision per order is a small local choice (straight / charge first /
  charge on the way), so making it inside the evaluation keeps the search space small (n! orderings instead of
  n! x charging levels). **Rejected:** searching over charging stops too – a far larger space for little gain: with
  the template's charging rule our search equals the exact oracle on 9 of 10 tiny days (`measurements/step5`).

## b. Algorithm, representation, neighbours, evaluation

- **Algorithm:** simulated annealing (lesson 4), started from the template's greedy plan, 4 restarts; the final
  plan is chosen among greedy + every restart's best by `ctx.simulate` (the real cost, including charger queues).
  Every candidate is checked twice in that final choice – decoded **with** the charger margin (question c) and
  **without** it – plus a greedy plan without the margin; `ctx.simulate` picks the cheapest (see c, "final choice").
- **Neighbours:** relocate one order (any robot, any position), swap two orders, reverse a segment (2-opt), move a
  block of 2-3 orders (or-opt), and on static days a **cross-exchange** (swap the tails of two robots' lists).
  Cross-exchange was added after the oracle showed a plan we could not reach: on tiny day 5 the better plan was ours
  with the two robots' lists swapped – better by our own estimate, but 2-3 single moves away through worse plans.
  With it: tiny day 5 378.80 -> 366.30 (= oracle); 13 static days -4.6% / -6.1% (2 seeds). On dynamic days it
  measured +7% (3 seeds), so it is used on static days only.
- **Evaluation:** a fast estimate (lateness + 0.05 x work per robot, from cached router legs) with **delta
  evaluation**: a move changes at most two robots from a given position, so only those tails are re-decoded.
  The router legs depend on (building, battery, order), not on the clock, so they are memoised: after the first
  second almost no router calls are needed. **Rejected:** `ctx.simulate` inside the loop – exact but far too slow.
- **Availability cost (dynamic days only, plan B6):** each robot also pays 680 x (1 - exp(-lam x D)) when its plan
  keeps it busy D more seconds while new orders can still arrive (lam = orders known at the start / release window
  seen; 680 = measured average cost of an order that arrives while no robot is free). Used in the search and in the
  final choice. It makes the search prefer plans that leave robots free for the orders that have not arrived yet.
- **Charger queues (plan B8, 16.12):** the estimate used to ignore them. On hidden day 3 three restarts found plans it
  rated ~1,900 that really cost 2,711-3,273 (`measurements/diag`). Now all charging stops of a plan are put on one timetable
  per charger, and the lateness caused by waiting is added. On 140 static days the waiting fell by 20%. Still not seen:
  charging inside a router leg, and robots still charging at a `replan()`. The final `ctx.simulate` choice protects us there.
- **Time:** temperature follows the larger of iteration progress and time progress, and each restart gets a fair
  share of the time. On our machine this changes nothing (deterministic); on a simulated 2x slower machine the
  share rose from 61% to 70% because every restart still cools down (`measurements/step8`).

## c. When we charge, and how we prevent a robot from getting stuck

- **Rule (from the template, cached):** for each order compare three ways – drive straight, charge to full first,
  or stop at a charger between pickup and dropoff – and take the cheapest; a way is allowed only if the robot ends
  at the dropoff with at least `reserve(dropoff)` = the router's energy to the nearest charger.
- **Partial charging (plan B5, 16.12):** a stop may also charge only what the order needs + the reserve. The charging left for
  later is priced at 0.05 per second, and the final choice also tries plans that always charge the minimum.
- **Why the reserve must be the router's real energy:** the bug hunt (`BUG_HUNT.md`) shows what a straight-line
  reserve does – it is a lower bound (too low on 48 of 53 buildings, 1.61x on average); robots were left with 7 and 3
  units where 12 and 15 were needed and stood idle for the rest of the day (cost 80,393 vs 4,687).
- **Charger margin (our addition):** a robot we send to a charger must arrive able to reach *another* charger, so a
  charger that disappears (world_change) does not strand it; unsafe options are used only if no safe one exists.
  It removed 2 of 3 strandings in our charger-removal test and was cost-neutral on 26 normal days (+1.9% dynamic,
  -1.3% static). **Known cost:** with very few chargers (5%) it costs more (one stress day +26% vs baseline).
- **Final choice with and without the margin (14.12):** on 100 days (seeds 8001-8100) we still lost 2 static days to
  the plain greedy baseline (8049 +18%, 8061 +66%): the margin added charging stops the baseline did not need, and its
  plan was never one of our candidates. The search still uses the margin, but the final choice now also decodes every
  candidate without it and lets `ctx.simulate` pick. Static: 2 losses -> 0, total -3.0% (hidden-size days -9.0%).
  Dynamic (`A4`, same rule): total -5.0% (2 x 100 days; noise +-1%), losses to the baseline 8 -> 4, but 4 days get
  more than 2x worse than before (8031, 8054, 8059, 8030 – all still better than the baseline). Two rules against
  those days (no switch at the start of the day; ignore small gains) lost more than they saved (`archive/TEST_LOG.md` B18).
  The charger-removal test gives the same result as with the margin alone (days 1-2 no stranding; day 3 the
  isolated charger 15 – the known limit).
- **Result:** 0 stranded robots on all grader days, 30 stress days and 67 random break_it days.

## d. What the router does not know, and how we compensate

The router finds the fastest route for *one* robot from A to B with a given battery. It does not know:

| it does not know | consequence | what the scheduler does |
|---|---|---|
| what the robot does next | arrives with the minimum battery, may be trapped | reserve at the dropoff (c) |
| that a charger may vanish | plans to reach a charger with 0 spare | charger margin (c) |
| other robots | no charger queues in its times | final choice with `ctx.simulate` (b) |
| the clock, releases, deadlines | – | the order lists and the waiting penalty (f) |

We also had to change the router itself: part A required "never return None", so it returned `[]` for "no route",
which part B counts as an invalid plan (215-295 router errors per day). It now returns `None` (0 errors since).

Since 15.12 the router is also about 4x faster with the same answers (plan B12; 2,500 random routes compared with
the old router: same time on every one, 0 errors): it keeps the campus map across requests (it still reads all roads
on every request and rebuilds the map when they changed, so world_change is safe) and uses the exact "relaxed" A*
guess of part A design B, kept per goal. The scheduler also reuses a route computed at a higher battery when it has
no charging stop and the battery is enough. More search fits in the same time: hidden static share 104% -> 108%.

## e. A case where a lower cost does not mean better service

An order delivered more than 2 hours late costs more than an order never delivered (7,200 x weight). So the cost
can be lowered by *not serving* customers. Measured: on public day 2 with 35 orders (static) our plan delivers
orders 25 and 13 at 7,803 and 9,945 seconds late; not delivering them would lower the cost by 3,348 (~5%), and two
customers would never get their parcels. We deliberately never drop an order. A second, smaller case from the bug
hunt: on day 1009 the faulty scheduler is *cheaper* than the baseline (822 vs 828) because its too-small reserve
let a robot skip a charge – lower cost bought with the risk of a trapped robot.

## f. What replan() does, and why 5 seconds are enough

- Plans all still-pending orders from where each robot will be free (each robot finishes its current task).
- Two starts: **rebuild** (greedy from scratch) and **repair** (the previous lists with finished orders removed and
  new orders inserted at their cheapest place); 3 annealing restarts (2 until 16.12, plan B4; 750 iterations per order each); the best of the
  starts and results is chosen by `ctx.simulate(plan, state)` (with and without the charger margin, see c). Over 13 dynamic days repair-based plans won 116
  replans and rebuild-based plans 74 – neither dominates, so we keep both.
- **Waiting penalty (dynamic days):** each second a robot would wait at a pickup costs 0.05 (re-tuned on 14.12, see below; first 0.1). Found on dynamic day 1:
  a robot waited 68 minutes at a pickup for the release, locked into that task (replan() cannot change a current
  task) while two urgent orders needed it. Tuned on 13 days x 3 seeds: total 294,881 -> ~203,000; before, public 1
  and hidden 3 were worse than the baseline, after, no day is (with the grader's seed). Re-tuned on 14.12 on
  100 dynamic days: 0 -> +56% (the penalty is essential), 0.05 -> -2.9% vs 0.1 (2 runs, noise +-0.7%), 0.2 -> -1.4%,
  0.3 -> -0.2% (1 run each); on 10 hidden-size days 0.05 was +2.2% (5 days better, 5 worse, 1 run - not conclusive).
- **Same code for every event kind**, including unknown ones (tested: unknown kind, fake `robot_stranded`, road
  removed, slower charging). A safety net returns the greedy plan if anything raises.
- **Why 5 s is enough:** longest replan measured 3.1 s on 140 dynamic days (16.12);
  the search stops with 2 s still left, as a margin for a slower grader machine.

## g. Our CONTRACT: `{"improve": 0.5}`

Measured on the 7 hidden-size static days, 3 runs each (`measurements/step8`), per run as the grader would run it:

| machine | run 0 | run 1 | run 2 |
|---|---|---|---|
| ours | 101% | 106% | 104% |
| simulated 2x slower (search stops after 12.5 s) | 75% | 73% | 63% |

Re-checked on 14.12 with the final version (with and without the margin in the final choice), each day run alone:
98% together (95 / 107 / 100 / 96 / 98 / 103 / 79%); with two graders running at the same time (a busy machine) 81%.
In the official results file (15.12, `results/results_team09_b_hidden_static.json`, with B12 + B6): 108% (95 / 103 / 91 / 100 /
108 / 143 / 107%); the weakest day rose from 69% to 91% because the faster router leaves more time for the search.
With the version of 16.12 (bench, each day run alone): 109% (102 / 104 / 98 / 99 / 109 / 122 / 121%). The slow-machine test
has not been repeated with it, so the promise stays 0.5.

The rule we fixed *before* measuring: promise 0.75 only if the slow machine is clearly above 75%. It is not (days 5
and 77 need more search time than half the budget), so we promise 0.5 – met at both speeds. **Rejected:** 0.9 /
0.75 – met on a machine like ours (25 / 22 points), but on a slower grader likely missed (10 points).
