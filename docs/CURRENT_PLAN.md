# Current plan

**Status on 19.12.2026: one current version for static and dynamic days (`team09_b.py` + `team09.py`); design document, test log, bug hunt, predictions and official results done.** **Submission: 23.12.2026.** What is left: the
papers to hand in and preparing the defence. The folder `stage2/submission/` was emptied on 27.12 and must be filled again; checklist: [`stage2/our_stage2/SUBMISSION_CHECKLIST.md`](stage2/our_stage2/SUBMISSION_CHECKLIST.md).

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

**One version for all days:** `stage2/our_stage2/team09_b.py`, with the router `team09.py` next to it. It sees which kind of day it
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
| **reserve fix** for orders that are blocked otherwise | yes | yes | 27.12 |
| **router2** low-energy routes on maps with a small battery or close chargers (`team09.py`) | yes | yes | 27.12 |
| **d17v6** fast orders first, protected near their deadline, with 3+ robots | – | yes | 27.12 |

Results: [log, 7.5](stage2/our_stage2/TEST_LOG_BY_THEME.md#75-the-main-solution-and-what-was-scrapped).

**If a plan turns out better on one kind of day only**, it goes into the same file and is switched on for that kind of day. We keep
one version.

**Backups**, all in `stage2/backups/`:

| backup | use it if |
|---|---|
| `b12_b6/team09_b_b5_b8_static.py` (B5 + B8 on static days only) | `replan()` turns out too slow |
| `b12_b6/team09_b.py` (plain B12 + B6) | B5 or B8 turns out unsafe |

## To do before the submission on 23.12, in this order

- [ ] **0. Added 27.12:** add the reserve fix, router2 and d17v6 ([log, 5.8](stage2/our_stage2/TEST_LOG_BY_THEME.md#58-plans-d1-to-d17-and-router2))
      to the papers; build the PDFs; fill `stage2/submission/`
- [ ] **1. Commit** (added 19.12): nothing from 18-19.12 is in git yet (cleaner code, extended oracle, design PDF, test log,
      bug-hunt part 2, official results of 19.12, docs)
- [ ] **2. Team reads the papers once** (added 19.12): the four PDFs for `stage2/submission/`, once they are built again (DESIGN, TEST_LOG, BUG_HUNT,
      PREDICTIONS_ANALYSIS)
- [ ] **3. Optional: rest of the code review** (added 18.12): B2.3, B3, B5, B6 in
      [`stage2/our_stage2/CODE_REVIEW.md`](stage2/our_stage2/CODE_REVIEW.md); each changes results, so each needs a test run

## Waiting (cannot start yet)

- [ ] **Part B peer breaking** (added 17.12; put away 18.12, we do not have the other team's file yet): run `break_it_b.py` on
      their scheduler and write the report; answer what they found in ours. Only stage 1 reports exist now

## After that

- [ ] **1. Prepare the defence: the live change** (added 17.12). Be ready to explain what breaks and what still works when the
      campus changes, for example when a charger disappears: [log, 3.6 to 3.8](stage2/our_stage2/TEST_LOG_BY_THEME.md#36-safety-check-of-the-main-solution)
- [ ] **2. Optional: less computing time** (added 17.12). It is 5% of the grade; half the search time gave the same static results
The full test of the main solution (16.12, without the reserve fix) is stored under the tag `b12_b6__b5_b8_b4`. `results.db` is not in git,
so it is only on this PC.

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

3. Keep restarting the search while there is time, instead of 4 fixed restarts (added 14.12)
4. A pool of 20-30 plans for the final simulation (added 12.12)
6. The B12 router without the route reuse: explains a result, but brings no gain by itself (added 15.12)
