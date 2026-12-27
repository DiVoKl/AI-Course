# Bug hunt – `faulty_scheduler.py` (team 09)

Commands run in the course's student package; the robots drive with our router `team09.py`. The numbers of part 1 are with fastest
routes on every map (`LOW_ENERGY_ROUTES = False` in `team09.py`), as when we did the hunt. Repeated on 27.12 with the final router: the same symptom,
missed orders on the same days, and the fixed file equals the baseline in all 22 runs.

## 1. How we searched

We ran the faulty scheduler on every day we had a baseline for, both modes, and compared with the baseline on the
same day – before opening the code:

```
py grader_b.py faulty_scheduler.py --router team09.py --seeds 1 2 3 4 5 1009
py grader_b.py faulty_scheduler.py --router team09.py --size hidden --seeds 1 2 3 77 78
```

| day | faulty | baseline | missed |
|---|---|---|---|
| public 1 static / dynamic | 80,393 / 90,790 | 4,687 / 13,200 | 0 / 0 |
| public 2 static / dynamic | 28,243 / 96,882 | 8,558 / 33,072 | 0 / 0 |
| public 3 static / dynamic | 67,507 / 88,390 | 2,645 / 55,308 | 5 / 4 |
| public 4 static / dynamic | 5,220 / 9,847 | same | 0 / 0 |
| public 5 static / dynamic | 50,375 / 84,678 | 42,686 / 76,628 | 0 / 0 |
| public 1009 static / dynamic | 822 / 52,823 | 828 / 39,070 | 0 / 0 |
| hidden 1 static / dynamic | 32,803 / 70,544 | 5,658 / 41,690 | 0 / 0 |
| hidden 2 static / dynamic | 196,991 / 209,395 | 41,024 / 86,232 | 20 / 15 |
| hidden 3 static / dynamic | 3,760 / 11,053 | same | 0 / 0 |
| hidden 77 static / dynamic | 265,385 / 255,334 | 14,547 / 116,886 | 8 / 8 |
| hidden 78 static / dynamic | 153,625 / 187,233 | 16,277 / 54,160 | 6 / 6 |

Rechecked on 19.12 with our router of that day: every faulty number repeats; two baseline numbers moved slightly with the router
(public 2 dynamic 33,247 -> 33,072, hidden 77 dynamic 117,090 -> 116,886); the table shows the new ones.

Observations before reading code: **"stranded robots 0" on every day**, yet costs up to 17x the baseline and missed
orders on 4 days; on some days (public 4, hidden 3) the result is identical to the baseline.

## 2. The failing day we studied

**Public day 1, static** (0 missed, 0 stranded – and still 80,393 vs 4,687):

```
py grader_b.py faulty_scheduler.py --router team09.py --seeds 1 --mode static --show
```

## 3. The symptom

- Orders 0-4 are delivered exactly as by the baseline.
- **Robot 2** drops order 4 at building 40 at t = 3,051 and is left with **3** battery units. The nearest charger
  needs **15**. **Robot 0** drops order 3 at building 43 at t = 3,235 with **7** units; the nearest charger needs **12**.
- Neither can ever reach a charger again, so neither gets another task: both stand idle for the rest of the day.
  They are not "stranded" in the engine's sense, because nobody asks them to move.
- **Robot 1** gets every remaining order (5-17): its plan has 23 tasks against 4 and 3. It works until t = 20,270
  (the day is 4 h = 14,400 s). Orders 6-17 are 1,675 to 22,476 weighted seconds late.
- On days where every robot ends up trapped like this, orders are missed (public 3, hidden 2, 77, 78). On days where
  no robot happens to end in that situation (public 4, hidden 3), nothing goes wrong.

## 4. The bug and the chain of causes

The only code difference from the baseline is `reserve()`, **lines 55-62** of `faulty_scheduler.py`:

```python
x, y = ctx.campus.pos[building]
for c in ctx.campus.chargers:                    # cheap: no router calls needed
    cx, cy = ctx.campus.pos[c]
    need = math.ceil(math.hypot(x - cx, y - cy) * ctx.campus.min_energy_per_meter)
```

`reserve(b)` should be the battery a robot must still have at building `b` to reach a charger. The faulty version uses
straight-line distance x the minimum energy per metre. That is a **lower bound** of the real energy: roads are longer
than the straight line, uphill roads cost 1.5x, and each road's energy is rounded up separately. (The same formula
is fine as an A* heuristic, which must never overestimate – but a safety reserve must never *underestimate*.)

Numbers: building 43: faulty reserve 7, real 12; building 40: faulty 3, real 15. On day 1 the
faulty reserve is too low for 48 of the 53 non-charger buildings, on average 1.61x too low.

Chain from the line to the symptom:
1. `reserve(dropoff)` is too low (7 instead of 12 at building 43).
2. `try_order` accepts "drive straight to the dropoff" if the robot arrives with at least `reserve(dropoff)` – so it
   accepts arriving with 7 (robot 0 was left with exactly 7, robot 2 with exactly 3).
3. At the dropoff the robot really needs 12 (15) to reach any charger, so it cannot reach one.
4. From then on `try_order` finds no safe way for that robot for any order, so the greedy never assigns it again.
5. All later orders go to the robots that are still free – here only robot 1 – and lateness piles up; if every robot
   is trapped, the remaining orders are missed (7,200 x weight each).

## 5. The fix and before/after

`faulty_scheduler_fixed.py`: `reserve()` asks the router for the real energy to the nearest charger (as the baseline).

```
py grader_b.py faulty_scheduler_fixed.py --router team09.py --seeds 1 2 3 4 5 1009
py grader_b.py faulty_scheduler_fixed.py --router team09.py --size hidden --seeds 1 2 3 77 78
```

| day (static / dynamic) | faulty | fixed |
|---|---|---|
| public 1 | 80,393 / 90,790 | 4,687 / 13,200 |
| public 3 | 67,507 (5 missed) / 88,390 (4 missed) | 2,645 / 55,308 (0 missed) |
| hidden 2 | 196,991 (20 missed) / 209,395 (15 missed) | 41,024 / 86,232 (0 missed) |
| hidden 77 | 265,385 (8 missed) / 255,334 (8 missed) | 14,547 / 116,886 (0 missed) |
| all 22 day runs | – | **identical to the baseline on every one** (0 stranded / missed / warnings) |

Identical to the baseline everywhere means `reserve()` was the only bug. One detail: on public day 1009 static the
faulty version is slightly *cheaper* than the baseline (822 vs 828) – the too-small reserve let a robot skip a charge
and that day it happened not to get trapped: a lower cost bought with a risk that luckily did not hit.

---

# Part 2 – Problems we found in our own version, and how we upgraded it

Besides the course's faulty scheduler, we hunted problems in our own scheduler. We wanted to upgrade our version to
be much faster and to stop wasting search time, so each problem below was found by measuring, then fixed, then measured
again. The design document points here as [a]-[l]. [j] was found by team 10, not by us.

## [a] Charger queues ignored by the estimate

**What and why:** hidden day 3 (static) reached only 62% of the way. We rebuilt the day with our diagnosis tool and
compared our estimate with the simulator order by order.

**Result:** the day is not hard. The search uses random numbers, and the grader fixes them with a seed; with two other
seeds (3001, 3002) the search reached 1,882 and 1,890, but with the grader's seed (3000) its three restarts ended in
plans our estimate rated ~1,900 that really cost 2,711-3,273: several robots reached the same charger at the same time.
Charging itself was not wasteful (battery left at the end of the day ~2% of the cost).

**Change:** all charging stops of a plan are put on one timetable per charger, and the waiting is added to the
estimate. On 140 static days the waiting at chargers fell by 20%. Still not seen by the estimate: charging inside a
router leg, and robots still charging at a `replan()` – the final `ctx.simulate` choice covers these.

## [b] Cooling by time on a slow machine

**What and why:** on a slow grader the search is cut by the clock before the temperature falls, so restarts end
while still taking bad moves.

**How:** the temperature follows the larger of iteration progress and time progress; each restart gets a fair share
of the time. Simulated 2x slower machine, 7 hidden static days, 3 runs.

**Result:** on our machine public days 1-3 give exactly the same costs; on the 2x slower machine the mean share rose
from 61% to 70%.

## [c] Partial charging + charger queues + a third `replan()` restart, together

**What and why:** three changes adopted together on 16.12: a stop may charge only what the order needs plus the reserve
(partial charging), the charger timetable of [a], and 3 instead of 2 annealing restarts in `replan()`.

**How:** all 140 days (100 public + 40 hidden-size, static and dynamic), 2 runs each, 280 runs, against the version
before.

| | static | dynamic | days worse than the baseline |
|---|---|---|---|
| change | -5.6% | +0.5% (= noise) | 7 -> 3 |

**Conclusion:** adopted. The static gain is clear; dynamic days stay the same.

## [d] Router changes

**"No route" (05.12):** part A had to return `[]` when there is no route; part B counts that as an invalid plan –
215-295 router errors per day. The router now returns `None`: 0 errors since.

**Faster router (15.12):** the map is kept across requests (still rebuilt when the roads change) and the exact
"relaxed" A* guess of part A is kept per goal; the scheduler reuses a route computed at a higher battery when it has no
charging stop. Compared with the old router on 2,500 random routes: the same time on every one, 0 errors, ~4x faster.
More search fits in the same time: hidden static share 104% -> 108%.

## [e] Cross-exchange move

**What and why:** on tiny day 5 the oracle's plan was ours with the two robots' lists swapped – better by our own
estimate, but 2-3 single moves away through worse plans, so annealing did not reach it. A move that swaps the tails
of two robots' lists reaches it in one step.

**How:** tiny days 1-10, then 13 static days (2 runs) and dynamic days (3 runs), with and without the move.

| | without | with |
|---|---|---|
| tiny day 5, margin off / on | 378.80 / 366.90 | 366.30 / 366.30 (= oracle); other 9 tiny days the same |
| 13 static days, run 1 / run 2 | – | -4.6% / -6.1% |
| dynamic days | – | +14% / +3.7% (worse) |

**Conclusion:** used on static days only.

## [f] Availability cost (dynamic days)

**What and why:** in 89% of the moments a new order arrived, no robot was free, so late orders waited for a robot. A
cost for keeping robots busy makes the search leave room for orders that have not arrived yet.

**How:** each robot pays 680 x (1 - exp(-lam x D)) for D more busy seconds while orders can still arrive; 680 = the
measured average cost of an order that arrives while no robot is free. Tested at 50 / 100 / 200% of that price on the
public dynamic days.

**Result:** at 100%, -1.9% against the same version without it; 50% and 200% gained less.

**Conclusion:** adopted, at 100%, on dynamic days only.

## [g] Charger margin

**What and why:** a removed charger (`world_change`) stranded robots that were driving to it with exactly enough battery.

**How:** charger-removal test, 26 normal days, 30 stress days, with and without the margin.

| test | result |
|---|---|
| charger removed | 2 of 3 strandings removed (the 3rd: an isolated charger, known limit) |
| 26 normal days | dynamic +1.9%, static -1.3% (both within noise) |
| very few chargers (5%) | costs more: extra charging stops |

**Conclusion:** adopted; the cost on normal days is noise, the extra cost appears only with very few chargers.
It does not cover a charging stop the router adds inside a leg: with the busiest charger removed during the day, 19 robots
were still stranded in 24 runs (16 with the final version), 4 of the 6 traced ones by such a stop (test log, section 4).

## [h] Final choice with and without the margin

**What and why:** on 2 of 100 public static days a plain greedy plan without the margin was cheaper than ours
(+18% and +66%): the margin added charging stops that were not needed, and such a plan was never one of our
candidates. The final choice now decodes every candidate also without the margin and lets `ctx.simulate` pick.

**How:** 100 public days, static, with and without this rule; then the same rule on dynamic days, 2 x 100 days,
noise +-1%.

| | total | |
|---|---|---|
| static (hidden-size static) | -3.0% (-9.0%) | the 2 days above: no longer more expensive than the greedy plan |
| dynamic | -5.0% | days more than 10% worse than the baseline: 8 -> 4 (per-day costs of 14.12 not kept) |

On dynamic days 4 days got more than 2x worse (8031, 8054, 8059, 8030 – all still better than the baseline). Two
rules against them (no switch at the start of the day; ignore small gains) lost more than they saved. The
charger-removal test gives the same result as with the margin alone.

**Conclusion:** adopted on both day types.

## [i] Waiting penalty

**What and why:** on dynamic day 1 a robot waited 68 minutes at a pickup for the release, locked into that task
(`replan()` cannot change a current task) while two urgent orders needed it. So every second a robot would wait at a
pickup costs a penalty.

**How:** penalty 0.1 against 0.05 per second, 100 dynamic days, 2 runs each (noise between runs +-0.7%).

| penalty per second | total cost |
|---|---|
| 0.1 | 1,094,976 |
| **0.05** | 1,063,649 (**-2.9%**) |

**Conclusion:** 0.05 – the difference is four times the noise.

## [j] Reserve too high: an order that is never delivered (found by team 10)

**What and why:** team 10 broke our scheduler on two solvable days (public 7173 and 7337, dynamic, 2 robots, 18 orders, battery 40, 5%
chargers): one order was never delivered. The bug is real; our answer to them has the full story.

**Cause:** `reserve()` asked the router for the way to a charger with a *full* battery. The router returns the **fastest** way, not the one that
needs the least battery. So the reserve could be higher than any robot can have at that dropoff, and no plan was accepted.

| day, order | our reserve | most a robot can arrive with | really needed |
|---|---|---|---|
| 7173, order 17 | 22 | 19 | 14 |
| 7337, order 15 | 19 | 18 | 15 |

It is the mirror image of the course's bug in part 1: there the reserve was too *low*, here too *high*.

**Change:** if an order cannot be done with the normal reserve even from a full charge at any charger, it is planned with the least battery that
still reaches a charger. That number is found by asking the router again with one unit less until no charger can be reached.

| | missed orders on the 2 days | cost 7173 / 7337 | 159 other runs |
|---|---|---|---|
| before | 1 / 1 | 24,499 / 28,280 | – |
| least battery for *every* order (rejected) | 0 / 0 | 19,191 / 17,567 | +1.8% |
| **only for blocked orders** | 0 / 0 | 18,361 / 25,239 | used only on day 7173 |

**Conclusion:** adopted.

## [k] Low-energy routes

**What and why:** while tracing [j] we saw that the fastest route can save 17 s and cost 8 units more battery, which take 48 s to charge again. The router
does not know that.

**How:** the router minimises time + half the charging time of the used battery. On all maps: 108 days better, 61 worse, but a few expensive
late orders. So it is on only where it helped: battery under 50, or chargers close by (at most 17.2% of the battery on average).

| days (dynamic) | change |
|---|---|
| team 10's settings, 40 days | **-4.7%** (19 better, 7 worse) |
| public 8001-8100 / 8101-8200 (unseen) | -0.9% / +1.4% (noise; most of these days have the same routes) |

It also removes the cause of [j]: with these routes the old scheduler delivers both orders without the fix. The fix stays for the other maps.

**Conclusion:** adopted; `LOW_ENERGY_ROUTES = False` switches it off.

## [l] Fast orders first

**What and why:** on dynamic days the search did not care in which order it did two orders that are both on time. Doing the quick one first leaves less open
when a new order arrives.

**How:** a small price for every second until an order is delivered. Alone it did not hold on fresh days (hidden size +0.7%), because long orders were
pushed back until they were late. A second price in the last 10 minutes before the deadline stops that.

| days (dynamic) | change |
|---|---|
| public 8001-8100 / 8101-8200 (unseen) | -5.4% / **-4.7%** |
| hidden size 8001-8030 (not used to find it) | -1.7% (not proven, range -5.2 to +2.0) |
| 2 robots (team 10's settings) | +18.5%, so it needs 3 or more robots |

**Conclusion:** adopted for 3 or more robots. We tested about 30 other ideas that day; several looked good on known days and failed on fresh ones, so
only changes checked on fresh days were kept.
