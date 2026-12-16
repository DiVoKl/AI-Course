# Current plan

**Status: main solution chosen by the team on 16.12.2026.** What is left: the top priority below, the slow-machine
check, new result files, and one optional test.

**Dates** (2026, day.month): every item shows when it was added. When a task is finished, tick it and add the date:
`- [x] task (added 16.12, done 17.12)`.

What we tried, the results and the reasons: [`TEST_LOG_BY_THEME.md`](stage2/our_stage2/TEST_LOG_BY_THEME.md).

## The main solution

**B12 + B6 + B5 + B8 + B4, on static and dynamic days:** `stage2/our_stage2/team09_b.py` with the router `team09.py` next to it.

| against B12 + B6 (280 runs, 16.12) | static | dynamic |
|---|---|---|
| total cost | **-5.6%** | +0.5% |
| days lost to the lecturer | 0 -> 0 | 4 -> **2** |

**Backups**, all in `stage2/backups/`:

| backup | use it if |
|---|---|
| `b12_b6/team09_b_b5_b8_static.py` (B5 + B8 on static days only) | `replan()` turns out too slow |
| `b12_b6/team09_b.py` (plain B12 + B6) | B5 or B8 turns out unsafe |
| `b12/`, `base/` | something is wrong with B6, or with the new router |

## TOP PRIORITY for 17.12: robots stranded when a charger disappears

*Set by the team 16.12.*

**Problem:** when the busiest charger disappears during the day, the main solution strands 7 robots on 4 of 8 days. Worst case:
hidden day 3, 4 robots, cost 246,657. Plain B12 + B6 has the same weakness (5 robots on 4 days), and switching B5 off does not
help (8 robots). Numbers: [themed log, 3.6](stage2/our_stage2/TEST_LOG_BY_THEME.md#36-safety-check-of-the-main-solution).

- [ ] Check the project document, or ask the lecturer: can a charger disappear during grading? (added 16.12)
- [ ] Find out why the charger margin does not protect these robots: did the plan use an option without the margin, or was the robot
      already on its way? Start with hidden day 3 and public days 1, 3 and 4 (added 16.12)
- [ ] If it can be fixed: build a test copy in `stage2/experiments/` and run the 8 days again (added 16.12)
- [ ] Check the price on normal days: the 140 days, static and dynamic (added 16.12)
- [ ] Decide: adopt the fix, or accept the weakness (added 16.12)

**Adopt a fix only if** fewer robots are stranded on the 8 days, normal days do not get clearly dearer, and no more days are
lost to the lecturer.

From `stage2/our_stage2`:

```
py tools/event_test.py team09_b.py --seeds 1 2 3 4 5 --scenarios no_charger
py tools/event_test.py team09_b.py --size hidden --seeds 1 2 3 --scenarios no_charger
```

## To do after that, in this order

- [x] Choose the main solution and put it in `our_stage2/` (added 16.12, done 16.12)
- [x] **Safety check with unexpected events** (added 16.12, done 16.12). No failure on 67 harsh days and on all events except
      one: when the busiest charger disappears, robots get stranded on 4 of 8 days. Plain B12 + B6 has the same weakness
      ([themed log, 3.6](stage2/our_stage2/TEST_LOG_BY_THEME.md#36-safety-check-of-the-main-solution))
- [ ] **1. Slow-machine check** (added 16.12). The search stops when 5 s of the 30 s are left, so the likely problem is a weaker
      plan, not a time failure. Passed if the contract share stays above the promised 50%
- [ ] **2. Make the grader result files and replays again** (added 16.12). The ones in `our_stage2/` are from 15.12
- [ ] **3. Optional: one run of B15** on the main solution (added 16.12), see below
- [ ] **4. Commit and push** (added 16.12)

## Scrapped on 16.12

Short version; the full reasons are in the [themed log, 7.5](stage2/our_stage2/TEST_LOG_BY_THEME.md#75-the-main-solution-and-what-was-scrapped).

| scrapped | what spoke for it | why we still do not do it |
|---|---|---|
| B4, B5 and B8 one by one or in pairs | would show which one helps | the package works as a whole; on dynamic days gains below ~8% cannot be seen |
| the package on `base` and B12 | would show if the gain is general | the three variants cost the same, and B12 + B6 loses the fewest days |
| the other B4 settings | some were tuned on only 13 days | small gains we cannot tell from luck |
| B15 on other variants, and its other 5 settings | B6 and B15 may disturb each other | B15 has not shown any gain yet |
| more reruns, other random numbers | would show if 2 losses against 4 is luck | the static gain stays, so the choice would not change |

# Plan B15 – "responder" robot (optional)

*Plan added 15.12. Full design: [`stage2/experiments/b15/PLANNING.md`](../stage2/experiments/b15/PLANNING.md)*

**Idea:** one robot mainly serves orders that arrive during the day, and holds at most one order known at the start.

**Why it is still worth one run:** orders that arrive during the day are 56% of the dynamic cost (593,266 of 1,068,541, 103
public days), and in 89% of arrivals no robot is idle. B5 + B8 + B4 did not help these orders.

**Main risk:** the other robots carry more of the known orders, whose lateness is already 33% of the cost.

- [x] Build it: responder window, choice of the robot, limit in the search (added 16.12, done 16.12)
- [x] Put it on top of the main solution: `experiments/b15/team09_b_b5_b8_b4_b15.py` (added 16.12, done 16.12; not run yet)
- [ ] Crash test on public day 1, then the 140 dynamic days, ~25-30 min (added 16.12)
- [ ] Record the result, accepted or not (added 16.12)

**Accept it only if all of these hold:**
- dynamic cost about 8% lower: at most 1,840,000 against 2,000,369 of the main solution
- at most 2 days lost to the lecturer
- no errors, and `replan()` under 3.5 s
- nothing changes on static days

From `stage2/bench`:

```
py bench.py run ../experiments/b15/team09_b_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09.py --mode dynamic --jobs 4 --seeds 1 3
py bench.py run ../experiments/b15/team09_b_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09.py --mode dynamic --jobs 4 --seeds 8001 8100
py bench.py run ../experiments/b15/team09_b_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09.py --mode dynamic --jobs 1 --size hidden --seeds 1 5
py bench.py run ../experiments/b15/team09_b_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09.py --mode dynamic --jobs 1 --size hidden --seeds 77 78
py bench.py run ../experiments/b15/team09_b_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09.py --mode dynamic --jobs 1 --size hidden --seeds 8001 8030
py bench.py report main_b15 --vs b12_b6__b5_b8_b4
```

The full test of the main solution is stored under the tag `b12_b6__b5_b8_b4`. `results.db` is not in git, so it is only on
this PC.

**Days of the full test:** public 8001-8100 and 1-3; hidden-size 1-5, 77, 78 and 8001-8030. That is 140 days, static and dynamic.

# Rule: special days are run again alone (team, 16.12)

**Checked 16.12:** reruns are needed only for errors, slow `replan()` or a doubt about the PC. They use the same random numbers,
so 68 of 69 checks gave the same cost all 3 times. They show whether a result repeats, not whether a version was lucky.

A day is **special** if one of our versions has any of these:

| sign | limit |
|---|---|
| loses to the lecturer | cost more than 10% above the lecturer's |
| spike, bad **or** good | cost more than 30% above or below `base` on the same day |
| error | a crash, a missed order, a stranded robot, a rule violation or a time failure |
| slow `replan()` | more than 3.5 s |

**What to do:** run that day 2 more times with **every** version we compare, with nothing else running (`--jobs 1`).

| the 3 results | meaning |
|---|---|
| the same each time | real: look for the cause |
| sometimes special, sometimes not | noise: write down the range, do not use this day as a reason |

**To keep it fair:**
- The total cost and the win / tie / loss counts always use the **first run**. Replacing only the bad days with a better rerun
  would make a version look better than it is.
- Good spikes are rechecked too, for the same reason.
- The lecturer's solution gives the same result every time, so it is not run again.

**Why:** on 16.12 `base` gave 14,555 / 7,995 / 14,555 on public dynamic day 1 in three runs, one day at a time.

**Commands** (from `stage2/bench`; the first run stays stored as repeat 0):

```
py bench.py run <file> --tag <tag> --router <router> --mode <static or dynamic> --jobs 1 --seeds <day> <day> --repeat 3
py bench.py report <tag> --vs <other tag> --only-repeat 0
```

# Ideas for later (not planned)

- A pool of 20-30 plans for the final simulation (added 12.12)
- Low-energy routes that avoid a charging stop (added 14.12)
- Keep restarting the search while there is time, instead of 4 fixed restarts (added 14.12)
- Regret insertion in `replan()`: place the order that loses most by waiting first (added 15.12)
- The B12 router without the route reuse, to see which part makes public dynamic days worse (added 15.12)
- Testing B15 with a lower B6 weight for the other robots (added 15.12)
