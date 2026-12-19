# Current plan

**Status on 19.12.2026: one current version for static and dynamic days, chosen by the team on 16.12; design document done.** **Submission: 23.12.2026.** What is left: the
papers to hand in and preparing the defence. Papers are prepared in [`stage2/submission/`](stage2/submission/README.md).

## Rules of this file

1. **Only open work is listed here.** When a plan or task is finished, accepted or rejected, write the result, the reason and the
   date in the [log](stage2/our_stage2/TEST_LOG_BY_THEME.md), then delete it from this file.
2. **The most preferable plan comes first.** Each list is sorted by preference: safety of the current version, then expected gain,
   then the least work. When something changes, sort again.
3. **No results here.** They go into the log. Only a number that a task needs stays, such as a limit to pass.
4. **Every item shows the date it was added** (2026, day.month).

What we tried, the results and the reasons: [`TEST_LOG_BY_THEME.md`](stage2/our_stage2/TEST_LOG_BY_THEME.md). Every version on one
page, with the current one in blue: [`VERSION_MAP.pdf`](VERSION_MAP.pdf).

## The current version (our main solution)

**One version for all days:** `stage2/our_stage2/team09_scheduler.py`, with the router `team09_router.py` next to it. It sees which kind of day it
is and switches on the right parts:
- **static day:** `schedule()` makes one plan at the start of the day
- **dynamic day:** `schedule()` makes the first plan, and `replan()` updates it after every event

| part | static | dynamic | added |
|---|---|---|---|
| main search, 4 restarts at the start of the day | yes | yes | 12.12 |
| charger margin: a robot sent to a charger can still reach another one | yes | yes | 12.12 |
| final choice with and without the margin (static upgrade + A4) | yes | yes | 14.12 |
| **B12** fast router + route reuse | yes | yes | 15.12 |
| **B5** partial charging | yes | yes | 16.12 |
| **B8** charger queues in the estimate | yes | yes | 16.12 |
| cross-exchange move | yes | – | 12.12 |
| waiting penalty 0.05 | – | yes | 14.12 |
| **B6** availability cost | – | yes | 15.12 |
| **B4** third `replan()` restart | – | yes | 16.12 |

Results: [log, 7.5](stage2/our_stage2/TEST_LOG_BY_THEME.md#75-the-main-solution-and-what-was-scrapped).

**If a plan turns out better on one kind of day only**, it goes into the same file and is switched on for that kind of day. We keep
one version.

**Backups**, all in `stage2/backups/`:

| backup | use it if |
|---|---|
| `b12_b6/team09_scheduler_b5_b8_static.py` (B5 + B8 on static days only) | `replan()` turns out too slow |
| `b12_b6/team09_scheduler.py` (plain B12 + B6) | B5 or B8 turns out unsafe |

## To do before the submission on 23.12, in this order

- [ ] **1. Commit** (added 19.12): nothing from 18-19.12 is in git yet (rename to `team09_scheduler.py` / `team09_router.py`,
      cleaner code, design PDF, bug-hunt part 2, docs)
- [ ] **2. Oracle: adopt the extended one** (added 17.12; new oracle built 19.12, scratch copy). It also tries every charging
      choice (full or just enough, at any charger); then replace `my_oracle_b.py` and write what it assumes in the test log
- [ ] **3. Official results run with the final code** (added 19.12): fresh `results_*.json` from the grader, on a quiet PC
- [ ] **4. Short test log to hand in** (added 17.12): oracle and what it assumes, spread over 5 runs (run again with the current code),
      low battery, busy charger, an order that arrives late (no test of its own yet), and what we found
- [ ] **5. Predictions analysis: update the table** with the run of task 3 (added 18.12)
- [ ] **6. Bug hunt: fix one baseline number** (added 19.12): public day 2 dynamic baseline is 33,072 with today's router, the
      table says 33,247
- [ ] **7. Solution file name** (added 19.12): the task asks for `teamNN_b.py`; decide or ask the lecturer whether
      `team09_scheduler.py` is accepted
- [ ] **8. Optional: rest of the code review** (added 18.12): B2.3, B3, B5, B6 in
      [`stage2/submission/CODE_REVIEW.md`](stage2/submission/CODE_REVIEW.md); each changes results, so each needs a test run

## Waiting (cannot start yet)

- [ ] **Part B peer breaking** (added 17.12; put away 18.12, we do not have the other team's file yet): run `break_it_b.py` on
      their scheduler and write the report; answer what they found in ours. Only stage 1 reports exist now

## After that

- [ ] **1. Prepare the defence: the live change** (added 17.12). Be ready to explain what breaks and what still works when the
      campus changes, for example when a charger disappears: [log, 3.6 to 3.8](stage2/our_stage2/TEST_LOG_BY_THEME.md#36-safety-check-of-the-main-solution)
- [ ] **2. Optional: less computing time** (added 17.12). It is 5% of the grade; half the search time gave the same static results
- [ ] **3. Optional: one run of B15** (added 16.12), see below. B15 is no longer in our file, only in the test
      copy; if it wins, it must be added

# Plan B15 – "responder" robot (optional)

*Plan added 15.12. Full design: [`stage2/experiments/b15/PLANNING.md`](../stage2/experiments/b15/PLANNING.md)*

**Idea:** one robot mainly serves orders that arrive during the day, and holds at most one order known at the start.

**Why it is still worth one run:** orders that arrive during the day are our biggest cost, and B5 + B8 + B4 did not help them.

**Main risk:** the other robots carry more of the known orders, which may then be late.

- [ ] The 140 dynamic days, ~25-30 min (added 16.12)
- [ ] Record the result, accepted or not (added 16.12)

**Accept it only if all of these hold:**
- dynamic cost about 8% lower: at most 1,840,000 against 2,000,369 of the main solution
- at most 2 days lost to the lecturer
- no errors, and `replan()` under 3.5 s
- nothing changes on static days

From `stage2/bench`:

```
py bench.py run ../experiments/b15/team09_scheduler_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09_router.py --mode dynamic --jobs 4 --seeds 1 3
py bench.py run ../experiments/b15/team09_scheduler_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09_router.py --mode dynamic --jobs 4 --seeds 8001 8100
py bench.py run ../experiments/b15/team09_scheduler_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09_router.py --mode dynamic --jobs 1 --size hidden --seeds 1 5
py bench.py run ../experiments/b15/team09_scheduler_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09_router.py --mode dynamic --jobs 1 --size hidden --seeds 77 78
py bench.py run ../experiments/b15/team09_scheduler_b5_b8_b4_b15.py --tag main_b15 --router ../backups/b12_b6/team09_router.py --mode dynamic --jobs 1 --size hidden --seeds 8001 8030
py bench.py report main_b15 --vs b12_b6__b5_b8_b4
```

The full test of the main solution is stored under the tag `b12_b6__b5_b8_b4`. `results.db` is not in git, so it is only on
this PC.

**Days of the full test:** public 8001-8100 and 1-3; hidden-size 1-5, 77, 78 and 8001-8030. That is 140 days, static and dynamic.

# Rule: special days are run again alone (team, 16.12)

**When it is needed:** only for errors, slow `replan()` or a doubt about the PC. A rerun uses the same random numbers, so it shows
whether a result repeats, not whether a version was lucky ([log, 7.3](stage2/our_stage2/TEST_LOG_BY_THEME.md#73-the-three-versions-again-on-another-pc)).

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

**Commands** (from `stage2/bench`; the first run stays stored as repeat 0):

```
py bench.py run <file> --tag <tag> --router <router> --mode <static or dynamic> --jobs 1 --seeds <day> <day> --repeat 3
py bench.py report <tag> --vs <other tag> --only-repeat 0
```

# Ideas for later (not planned)

Sorted by preference; the order was suggested on 17.12 and is not agreed yet.

1. Low-energy routes that avoid a charging stop: charging is ~30% of the work time, but the router must change (added 14.12)
2. Regret insertion in `replan()`: place the order that loses most by waiting first; a small gain is expected (added 15.12)
3. Keep restarting the search while there is time, instead of 4 fixed restarts (added 14.12)
4. A pool of 20-30 plans for the final simulation (added 12.12)
5. B15 with a lower B6 weight for the other robots, only if B15 helps (added 15.12)
6. The B12 router without the route reuse: explains a result, but brings no gain by itself (added 15.12)
