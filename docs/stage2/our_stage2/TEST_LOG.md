# Test log – team 09, part B (scheduler `team09_b.py`, router `team09.py`)

Every test: what we wanted to check, why it matters, the exact command, the result, and what we did about it. All commands
run in the course's student package with our two files next to the grader. Runs of 27.12.2026, final code.

## 1. Oracle on tiny days

**What and why:** is our search finding the best plan when the best plan can be known? On a tiny day (2 robots, 5 orders) an
oracle can try everything, so any gap is our search's fault, not the day's.

**What the oracle tries** (`my_oracle_b.py`):
- every order of the 5 orders and every split of it between the 2 robots: 5! x 6 = 720 splits;
- for every order every charging choice: before the pickup and between pickup and dropoff, no stop or a stop at any
  charger, charging to full or just enough (the battery needed to finish the order and still reach a charger);
- per robot it keeps every choice sequence not beaten on battery left, time and cost together, then scores the 3 cheapest
  per robot together with `ctx.simulate` (the real cost, with charger queues).

**What it assumes:** (1) charging levels are only "full" or "just enough"; (2) charger queues between the two robots are
counted only for the 3 cheapest plans per robot; (3) every plan keeps the reserve (after a dropoff the robot can reach a
charger). It does not use our charger margin.

**Command:** `py grader_b.py team09_b.py --tiny --seeds 1 2 3 4 5 6 7 8 9 10 --oracle my_oracle_b.py`

| tiny day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| oracle | 322.20 | 223.75 | 337.95 | 352.30 | 345.10 | 281.55 | 267.30 | 327.80 | 308.10 | 252.00 | 3,018.1 |
| ours | 344.40 | 250.00 | 344.85 | 360.70 | 355.90 | 281.55 | 271.80 | 337.00 | 308.10 | 267.15 | 3,121.5 |
| ours / oracle | 1.069 | 1.117 | 1.020 | 1.024 | 1.031 | 1.000 | 1.017 | 1.028 | 1.000 | 1.060 | 1.034 |

**Result:** we never beat the oracle, and we are 3.4% above it in total (equal on days 6 and 9).

**What we found and changed:** our first oracle charged only to full, the template's rule. Our scheduler beat it on 4 of 5
tiny days, which the grader flags ("explain!"): the oracle did not try partial charging, which our scheduler does. We
extended the oracle with every charging choice our scheduler can make; since then the oracle is at or below us everywhere,
as it should be. Where the remaining 3.4% comes from: with the charging rule fixed, the old oracle (orders only) showed
that our search finds the best order on 9 of 10 days (day 5 needed the cross-exchange move, bug hunt [e]), so the gap is in
the charging choices – partly our charger margin, which costs +1.3% on tiny days but is within noise on full-size days ([g]).

## 2. Spread over 5 runs

**What and why:** how much does one result depend on luck (the random numbers of the search)? A difference between two
versions smaller than this spread proves nothing.

**Command:** `py grader_b.py team09_b.py --seeds 1 2 3 --runs 5`

| day | mean | min | max | stdev |
|---|---|---|---|---|
| 1 static | 1,466 | 1,466 | 1,466 | 0 |
| 2 static | 2,280 | 2,280 | 2,280 | 0 |
| 3 static | 929 | 926 | 940 | 6 |
| 1 dynamic | 9,002 | 4,711 | 10,075 | 2,399 |
| 2 dynamic | 12,061 | 11,604 | 12,396 | 285 |
| 3 dynamic | 8,828 | 8,828 | 8,828 | 0 |

**Result:** static days hardly move; a dynamic day can move by a factor of 2 (day 1: 4,711 to 10,075).

**What we did about it:** we never judge a change on one day or one run. Changes are judged on the total of 100 test days
(public size) and 30 at hidden size, and since 27.12 also on fresh days (section 5).

## 3. Our own tests: low battery, busy chargers, late orders

**Why:** the grading days are hidden and may be harder than the public ones; we wanted to know what breaks first. Each test
runs our scheduler and the course baseline (`baseline_b.py`, with our router) on the same days.

**Commands:**
```
py grader_b.py team09_b.py --seeds 1 2 3 --params "{\"campus\": {\"cap\": 30}}"                                   (low battery)
py grader_b.py team09_b.py --seeds 1 2 3 --params "{\"robots\": 6, \"campus\": {\"charger_frac\": 0.05}}"           (busy chargers)
py grader_b.py team09_b.py --seeds 1 2 3 --mode dynamic --params "{\"tightness\": 0.4}"                           (late orders)
```
and the same with `baseline_b.py --router team09.py`.

| test | what it changes | static 1 / 2 / 3: ours (baseline) | dynamic 1 / 2 / 3: ours (baseline) |
|---|---|---|---|
| low battery | battery 30 instead of 60 | 725 (841) / 768 (1,138) / 483 (526) | 1,293 (8,842) / 1,501 (13,778) / **567 (542)** |
| busy chargers | 6 robots, 5% of the buildings are chargers | 740 (921) / 971 (1,052) / 872 (941) | 862 (885) / 1,462 (3,110) / 1,044 (2,045) |
| late orders | 60% less time to each deadline, orders arriving during the day | – | 15,311 (33,121) / 28,046 (43,167) / 24,754 (57,234) |

**Result:** 0 stranded robots, 0 missed orders, 0 router errors in all 30 runs (ours and baseline); longest `replan()` 2.1 s.
We are cheaper than the baseline on 14 of 15 days. One day is dearer: low battery dynamic day 3 (+5%).

**What we found:** in our earlier runs (12.12 and 19.12) the dearer days all had little battery or few chargers (busy chargers, dynamic day 1: 1,453 against
885 on 19.12). We traced one to the charger margin: with very few chargers, "arrive able to reach a second charger" forces extra charging stops.
We kept the margin, because it removed 2 of 3 strandings when a charger disappears (bug-hunt report, part 2 [g]). **What this test missed:** it changes the battery
*or* the chargers, never both. Team 10 changed both and found a real bug (section 6).

**Late orders, measured on 100 test days:** on our 100 public dynamic days (8001-8100), orders that arrive during the day
cause 64% of our lateness (611,484 of 961,980 weighted seconds; baseline 63%; version of 16.12). That is the reason for the availability cost
(bug-hunt report, part 2 [f]), the waiting penalty ([i]) and fast orders first ([l]).

## 4. A test that shows a known weakness: a charger that disappears

**What and why:** the grading days may change the campus during the day (`world_change`); a charger that disappears is the
worst case for battery planning.

**How:** our event tool removes the charger the plan uses most, at 25%, 35% and 50% of the day, on public days 1-5 and
hidden-size days 1-3 (8 days, 24 runs; dynamic days):
`py tools/event_test.py team09_b.py --seeds 1 2 3 4 5 --scenarios no_charger --at 0.25` (also `--at 0.35`, `--at 0.5`, and
`--size hidden --seeds 1 2 3`).

**Result:** 16 robots stranded in 24 runs (19 with the version of 16.12). Of 6 we traced then, 4 had a charging stop that the *router* added inside a
leg, charging only enough to arrive with ~0, so our charger margin never saw it. On public days 1-5 (15 runs) we still cost 418,991 against the
baseline's 1,157,765: `replan()` gives a stranded robot's orders to the others.

**What we did:** a fix that avoids such legs halved the strandings but cost +4.5% on 103 normal dynamic days and lost 6 days
to the baseline instead of 2, so we rejected it and kept this as a known weakness (design document, c).

## 5. Checking the changes of 27.12 on fresh days

**What and why:** on 27.12 we tried about 30 changes on the same test days. The best of many versions always looks better than it is, so the
best candidates had to repeat their gain on days that were not used to find them.

**How:** the same runs on 100 other public days (8101-8200) and 30 hidden-size days (8001-8030, 2 runs each), dynamic. The public ones
were never used before; the hidden-size ones had helped to choose versions up to 19.12, but none of these changes.

| change | on known days | on fresh days | decision |
|---|---|---|---|
| fast orders first, protected near the deadline ([l]) | public -5.4% | public **-4.7%**, hidden size -1.7% | adopted |
| fast orders first without protection | hidden size -4.4% | +0.7% | rejected |
| plans with less battery reserve | hidden size -5.3% | +2.3% | rejected |
| a pool of plans on static days | -1.7% (40 days) | +1.3% (60 days) | rejected |

**What we found and changed:** three of four gains were luck. Our earlier "97 better, 3 worse" was optimistic too: over 200 public days the final version is better than
the baseline on 191 and worse on 9.

## 6. Tests that found bugs

The tests that found a real problem, each with the fix and the measurement before and after, are in the bug-hunt report,
part 2: the router's "no route" answer counted as an invalid plan (215-295 router errors a day, [d]); robots stranded when a
charger disappeared ([g]); the estimate did not see charger queues ([a]); the search was cut while still hot on a slow
machine ([b]). The course's faulty scheduler is in part 1.

**Team 10's break** found the one our own tests missed: an order that is never delivered, because our battery reserve was too high ([j]).
`py break_it_b.py team09_b.py --tries 1 --start-seed 7173 --params "{...}"` with their settings reported BROKEN before and finds nothing now; our
answer to them has the details.
