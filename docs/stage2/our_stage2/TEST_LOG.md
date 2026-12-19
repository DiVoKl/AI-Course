# Test log – team 09, part B (scheduler `team09_b.py`, router `team09.py`)

Every test: what we wanted to check, why it matters, the exact command, the result, and what we did about it. All commands
run in the course's student package with our two files next to the grader. Runs of 19.12.2026, final code.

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
| oracle | 323.40 | 223.75 | 337.95 | 352.30 | 354.35 | 281.55 | 267.30 | 327.80 | 308.10 | 252.00 | 3,028.5 |
| ours | 345.95 | 251.05 | 344.85 | 360.70 | 355.80 | 281.55 | 271.80 | 340.20 | 308.10 | 267.15 | 3,127.2 |
| ours / oracle | 1.070 | 1.122 | 1.020 | 1.024 | 1.004 | 1.000 | 1.017 | 1.038 | 1.000 | 1.060 | 1.033 |

**Result:** we never beat the oracle, and we are 3.3% above it in total (equal on days 6 and 9).

**What we found and changed:** our first oracle charged only to full, the template's rule. Our scheduler beat it on 4 of 5
tiny days, which the grader flags ("explain!"): the oracle did not try partial charging, which our scheduler does. We
extended the oracle with every charging choice our scheduler can make; since then the oracle is at or below us everywhere,
as it should be. Where the remaining 3.3% comes from: with the charging rule fixed, the old oracle (orders only) showed
that our search finds the best order on 9 of 10 days (day 5 needed the cross-exchange move, bug hunt [e]), so the gap is in
the charging choices – partly our charger margin, which costs +1.3% on tiny days but is within noise on full-size days ([g]).

## 2. Spread over 5 runs

**What and why:** how much does one result depend on luck (the random numbers of the search)? A difference between two
versions smaller than this spread proves nothing.

**Command:** `py grader_b.py team09_b.py --seeds 1 2 3 --runs 5`

| day | mean | min | max | stdev |
|---|---|---|---|---|
| 1 static | 1,798 | 1,644 | 1,978 | 162 |
| 2 static | 2,313 | 2,313 | 2,313 | 0 |
| 3 static | 932 | 926 | 940 | 7 |
| 1 dynamic | 5,438 | 3,361 | 7,019 | 1,790 |
| 2 dynamic | 12,039 | 11,551 | 13,990 | 1,090 |
| 3 dynamic | 8,426 | 8,097 | 8,537 | 190 |

**Result:** static days 2 and 3 hardly move, static day 1 by up to 19%; a dynamic day can move by a factor of 2 (day 1:
3,361 to 7,019).

**What we did about it:** we never judge a change on one day or one run. Changes are judged on the total of 100 test days
(public size) and 30 at hidden size, and the difference must be larger than the noise of two identical runs (+-0.4% on the
100-day total).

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
| low battery | battery 30 instead of 60 | 734 (842) / 769 (1,138) / 484 (526) | 972 (8,858) / 1,143 (13,778) / **571 (543)** |
| busy chargers | 6 robots, 5% of the buildings are chargers | 742 (921) / 973 (1,052) / 872 (941) | **1,453 (885)** / 1,430 (3,110) / 1,227 (2,045) |
| late orders | 60% less time to each deadline, orders arriving during the day | – | 19,613 (33,323) / 25,521 (43,274) / 22,721 (57,234) |

**Result:** 0 stranded robots, 0 missed orders, 0 warnings, 0 router errors in all 30 runs (ours and baseline); longest `replan()` 1.38 s.
We are cheaper than the baseline on 13 of 15 days. Two days are dearer: low battery dynamic day 3 (+5%) and busy chargers
dynamic day 1 (+64%).

**What we found:** both dearer days are dynamic days with little battery or few chargers. The same pattern appeared in our
first stress test (12.12, few chargers, +26%), where we traced it to the charger margin: with very few chargers, "arrive able
to reach a second charger" forces extra charging stops. We kept the margin, because it removed 2 of 3 strandings when a
charger disappears and costs nothing measurable on normal days (bug-hunt report, part 2 [g]). The busy-chargers day of this
run was not traced separately.

**Late orders, measured on 100 test days:** on our 100 public dynamic days (8001-8100), orders that arrive during the day
cause 64% of our lateness (611,484 of 961,980 weighted seconds; baseline 63%). That is the reason for the availability cost
(bug-hunt report, part 2 [f]) and the waiting penalty ([i]).

## 4. A test that shows a known weakness: a charger that disappears

**What and why:** the grading days may change the campus during the day (`world_change`); a charger that disappears is the
worst case for battery planning.

**How:** our event tool removes the charger the plan uses most, at 25%, 35% and 50% of the day, on public days 1-5 and
hidden-size days 1-3 (8 days, 24 runs; dynamic days):
`py tools/event_test.py team09_b.py --seeds 1 2 3 4 5 --scenarios no_charger --at 0.25` (also `--at 0.35`, `--at 0.5`, and
`--size hidden --seeds 1 2 3`).

**Result:** 19 robots stranded in 24 runs. Of 6 we traced, 4 had a charging stop that the *router* added inside a leg,
charging only enough to arrive with ~0, so our charger margin never saw it. With that charger removed on public days 1-5 we
still cost 101,028 against the baseline's 486,128: `replan()` gives a stranded robot's orders to the others.

**What we did:** a fix that avoids such legs halved the strandings but cost +4.5% on 103 normal dynamic days and lost 6 days
to the baseline instead of 2, so we rejected it and kept this as a known weakness (design document, c).

## 5. Tests that found bugs

The tests that found a real problem, each with the fix and the measurement before and after, are in the bug-hunt report,
part 2: the router's "no route" answer counted as an invalid plan (215-295 router errors a day, [d]); robots stranded when a
charger disappeared ([g]); the estimate did not see charger queues ([a]); the search was cut while still hot on a slow
machine ([b]). The course's faulty scheduler is in part 1.
