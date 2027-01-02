# Current plan

**Status on 30.12.2026:** stages 1 and 2 are finished, with one final version for static and dynamic days (`team09_b.py` + `team09.py`, 27.12). Stage 3 is in progress. Still open: stage 3, the
defence, and ideas for a better scheduler.

| # | what | when | state |
|---|---|---|---|
| 1 | [Stage 3](#1-stage-3-late-order-prediction) | predictions handed in, the rest **10.01.2027** | in progress |
| 2 | [Defence of stage 2](#2-defence-of-stage-2) | date set per team | to prepare |
| 3 | [The same 500 big days on every computer](#3-the-same-500-big-days-on-every-computer) | when a PC is free at night | notebook done, two PCs not started |
| 4 | [d18 and d19: fixes for the lost days](#4-plans-d18-and-d19-fixes-for-the-lost-days) | when the team allows runs | idea |
| 5 | [T1: a strategy per type of day](#5-plan-t1-a-strategy-per-type-of-day) | when the team allows runs | idea |
| 6 | [Smaller tasks](#6-smaller-tasks) | any time | open |

**For reference:** [the current version](#the-current-version-our-main-solution) · [special days are run again alone](#rule-special-days-are-run-again-alone) · [ideas for later](#ideas-for-later): [several ways to fix each open problem](#several-ways-to-fix-each-open-problem), [ideas from the lectures](#ideas-from-the-lectures)

## Rules of this file

1. **Only open work is listed here.** When a plan or task is finished, accepted or rejected, write the result, the reason and the
   date in the [log](logs/LOG_B.md), then delete it from this file.
2. **The most preferable plan comes first.** Each list is sorted by preference: safety of the current version, then expected gain,
   then the least work. When something changes, sort again.
3. **No results here.** They go into the log. Only a number that a task needs stays, such as a limit to pass.
4. **Every item shows the date it was added** (2026, day.month).

What we tried, the results and the reasons: [`LOG_B.md`](logs/LOG_B.md). Every version on one
page, with the current one in blue: [`VERSION_MAP.pdf`](VERSION_MAP.pdf).

## 1. Stage 3: late-order prediction

Files: `project/stage3/our_stage3/`, with its own [README](../project/stage3/our_stage3/README.md).
**All tasks, by urgency: [`TASKS.md`](stage3/our_stage3/TASKS.md)** (added 02.01.2027). Tick them off there; below is only the summary.

- [x] **Predictions, due 31.12.2026: handed in:** `predictions_c_team09.json` and `team09_predictions_c.pdf`
- [ ] **By 10.01.2027:** `monitor()` in `team09_c.py`, `tests_c.py`, the design document and the bug-hunt report

## 2. Defence of stage 2

- [ ] **Prepare the defence: the live change** (added 17.12). Be ready to explain what breaks and what still works when the
      campus changes, for example when a charger disappears: [log, 3.6 to 3.8](logs/LOG_B.md#36-safety-check-of-the-main-solution)

## 3. The same 500 big days on every computer

*Added 28.12, changed 30.12.*

**Team decision (30.12):** the notebook stops at day 8499, so it has days **8000-8499**: 500 days, static and dynamic, hidden-size, 1,000 runs. The other
computers need the same days. Before (28.12) the goal was 1,500 days; days 7000-7999 can be added later, but **not on the notebook: it is finished, no more big runs there** (team, 30.12). Final version, commit `3d76e9c`, **two runs at a time** (`--jobs 2`, [tested 28.12](logs/LOG_B.md#76-the-final-version-on-two-computers)),
the same on all three computers. The computers work on their own.

| computer | specs | tag | days | status |
|---|---|---|---|---|
| notebook | i7-12700H, 16 GB, Python 3.13.17 | `DNBRES` | 8000-8499 | **finished 30.12** |
| PC (Dima) | i7-14700, 32 GB DDR4, Python 3.14.0 | `DPCRESULTS` | the same | not started |
| collaborator (Igal) | AMD Ryzen 7 7800X3D, 32 GB DDR5, Python **to fill in** | `COLLABRESULTS` | the same | not started |

- **The same days on every computer** (team, 28.12): three results for each day, so more data per day, and we see which behaviour depends on the
  computer and its specs.
- **What to compare at the end, per computer:** cost, lost days, late orders, time of `schedule()` and `replan()`. Static and dynamic separately.
- **Computer or luck?** Two runs on one computer also differ. So run about 50 of the days a second time on each computer (`--repeat 2`) and
  compare the difference between computers with the difference between repeats.
- **Blocks of 100 days, then 5 minutes of rest** (team, 28.12), so that the computer cools down.
- **Last check of any new idea:** on days outside this range, for example 9001-9100 as in plan T1.
- **One results file per computer, with the computer's data in its header:** [`DNBRES.md`](stage2/our_stage2/final_results/DNBRES.md),
  [`DPCRES.md`](stage2/our_stage2/final_results/DPCRES.md), [`IPCRES.md`](stage2/our_stage2/final_results/IPCRES.md). Only results in them; the comparison is its own file.
- **Not in git:** `results.db`. Copy it by hand when the runs are done. Do not mix computers under one tag.

On the PC and the collaborator's computer (PowerShell, in the project folder; the example is for the PC):

```powershell
git fetch
git worktree add ../AI-Course-runs 3d76e9c
cd ../AI-Course-runs/stage2/bench
foreach ($d in "8000 8099","8100 8199","8200 8299","8300 8399","8400 8499") { $a, $z = $d.Split(" "); $t = Get-Date; python bench.py run ../our_stage2/team09_b.py --tag DPCRESULTS --size hidden --mode both --seeds $a $z --jobs 2 --notes "i7-14700 32GB DDR4 Python 3.14.0, PC, 2 runs at a time"; if (((Get-Date) - $t).TotalSeconds -gt 60) { Start-Sleep 300 } }
```

It can be stopped at any time; the same command continues. The computer must stay awake and plugged in, with no heavy programs.

## 4. Plans d18 and d19: fixes for the lost days

*Added 30.12.*

**Status: idea only, nothing built or tested.** No runs until the team says so, and after the stage 3 predictions (31.12). The reasons behind both: [`LOSS_REASONS.md`](stage2/our_stage2/final_results/LOSS_REASONS.md).
The submitted version stays as it is; both are built in a copy. All runs on the PC (Dima), none on the notebook.

### d18: plan for the delay that new orders will cause *(first, helps on every kind of day)*

- **Problem:** the plan assumes that no more orders come. An order planned third looks on time, then a new order pushes it back.
- **Size:** orders that could still be on time when a less urgent one was started first are 18% of our total cost (upper limit, not the expected gain).
- **Fix:** in `Evaluator.best` / `decode_robot`, count the lateness with a later delivery time: planned time + share x (planned time - now). Only while new orders can still arrive (until `W`) and
  only on dynamic days. The share comes from the order rate `lam` that `set_avail` already estimates, times one setting to tune.
- **Take care:** the real cost in `ctx.simulate` does not know this delay, so the final choice in `search` needs the same extra price, as for the waiting and busy prices.
- **Danger:** spare time for every order (A2) failed. New here: the extra time grows with the wait and ends with the last expected order. It overlaps with `LAST_PRICE`, so also test it with that price off.
- **Does not fix:** orders that are already too late. Fairness (A3) made that +8.0% dearer.

### d19: keep priority orders on short jobs *(second)*

- **Problem:** a started order is locked to its robot. If the robot breaks down, nothing can save the order afterwards.
- **Size:** the lateness that breakdowns add to priority orders is 6% of our total cost (upper limit). The quarter of priority orders with the longest jobs was hit in 9.8% of the cases, the shortest quarter in 2.5%.
- **Fix:** a price per second that a robot is tied to a priority order (drive to the pickup, waiting, charging on the way, delivery), higher when the order has little time to spare. The search then prefers a near robot
  and charges before the order, not during it.
- **Take care:** the chance of a breakdown is a setting, not copied from the lecturer's day generator.
- **Danger:** spare time for priority orders only (d8) failed: +2.0%. This is idea 5, A2 / A3 in [Ideas from the lectures](#ideas-from-the-lectures).

### Tasks

- [ ] **1. Build d18** in a copy. With the setting at 0 it must plan exactly like the final version
- [ ] **2. Choose its setting** on public days 7000-7299, at most 4 values
- [ ] **3. The same for d19,** then both together (d18d19)
- [ ] **4. Check the best one on days never used:** public 9101-9500 and hidden-size 8500-8599, against the final version on the same PC with the same number of runs at a time. The days
      7000-8499 do not count as new: the ideas come from them
- [ ] **5. Accept only if** it is at least 3% cheaper on the new days, there are not more lost days, no missed order or stranded robot, and no `replan()` over 4 s. Static days must not change

**Stop if** no value of step 2 is cheaper than the final version. Then write the result in the log and in `docs/stage2/rejected/README.md`.

## 5. Plan T1: a strategy per type of day

*Added 28.12, the team's idea.*

**Status: idea only (team, 28.12).** We develop it on paper. No code and no tests until the team says so.
Methods from the lectures that fit: [Ideas from the lectures](#ideas-from-the-lectures).

**Idea:** days are random, but they may fall into types. If another setting is better on one type, the code recognises the type and uses that
setting. We already do this in a small way: router2 only with a small battery or close chargers, d17v6 only with 3+ robots.

**Rule 1: only use what the code can know.** Never the seed, and never what will happen later.

| when | the code can know |
|---|---|
| start of the day (`schedule()`) | the map: chargers, distances to them, one-way roads; the known orders: driving time, deadlines, priority; where the robots start and their battery |
| during the day (`replan()`) | orders waiting now, how many are already late, robots that are free or broken, queues at chargers, how fast orders arrive |

**Rule 2: a type is useful only if another setting WINS there.** That a type is expensive is not enough: it may be expensive for every setting.

**What a type can be made of: everything the day and map generators can change** (from `fleet.py`, `campus.py`, `break_it_b.py`; team, 28.12). Other
ideas come later.

| thing | on normal days (public / hidden-size) | how it can change | group days by |
|---|---|---|---|
| **chargers** | 7 / 8, places random | number 5-20% of the buildings in `break_it_b` | number; average and worst distance to one; how clustered they are |
| **robots** | 3 / 5, start and battery random | 2, 3, 4, 6 | number; how far they start from the orders; battery at the start |
| **battery size** | 60 / 50 | 40-80 | trips possible with one full battery |
| **charging speed** | 6 s per unit | any value | charging time against driving time |
| **orders** | 18 / 35 | 10-35 | orders and driving time per robot |
| **deadlines** | normal | 0.4 to 1.5 x the slack | average slack; orders that are late even with a free robot nearby |
| **priority orders** | about 25%, random | – | share; how many at the same time |
| **orders known at the start** | about 50%, random | static day: all | share; how many arrive close together |
| **breakdowns** | 1 / 2, time and robot random | 0-3 | only during the day: how many robots are out now |
| **roads** | 15% one-way, slow roads and waiting places random | 30% one-way in team 10's test | detours: real driving time against straight line |

**Two kinds, kept apart:**
- **Random on every normal day:** the places of chargers and orders, starts, slow roads, arrivals. Only these can help on the hidden grading days, if they
  use the normal settings.
- **Changed only by a special setting:** the numbers of robots, chargers, orders and breakdowns, the battery and the deadlines. They matter for the live
  change in the defence and for other teams' break tests.

**Which strategy could fit which type.** These are guesses to test, not results. Settings marked * are already in our code.

| type of day | what could go wrong | strategy that could fit | what we already know |
|---|---|---|---|
| few or far chargers | robots queue or drive far to charge | battery-saving routes*; count charger queues more; charge when the charger is free | battery-saving routes help there. Extra safe charging (d13) did not: do not repeat |
| small battery | many charging stops | battery-saving routes*, partial charging* | works, already switched on for these maps |
| slow charging | charging blocks robots | charge only what is needed*; save battery more strongly | not tested |
| few robots (2) | one long task blocks half of the team | important orders first, "fast first" off* | "fast first" was clearly worse with 2 robots |
| many robots (5-6) | robots compete for chargers | keep robots free for new orders*; count charger queues more | holding one robot back completely (B15, d3) failed |
| too much work per robot | everything becomes late | accept that some normal orders are late, protect the priority ones | switching "fast first" off on such days (d17v3) rarely acted: needs a better sign |
| tight deadlines | little time to correct a plan | place the orders with the least time left first | d4 is similar and did not help on normal days |
| most orders known early | the day is almost a static day | static settings: cross-exchange, no waiting penalty | cross-exchange hurt on average dynamic days; never tested on these only |
| most orders arrive later | plans are soon outdated | higher price for busy robots | twice the price was not better on average |
| robots broken right now | their orders wait | for that time: priority orders first | spare time kept in advance (A2) failed; reacting only afterwards is not tested |
| long detours | straight-line guesses are wrong | probably none: we already use real driving times | – |

**Most promising to look at first:** (1) days where most orders are known early, (2) too much work per robot, (3) reacting while a robot is broken. All three can
be seen by the code in time, happen on normal days, and were not tested in this form.

**How it could look in the code later:** one small function looks at the day and returns the settings; the search stays the same. If no type fits, it returns today's
settings, so a normal day cannot change.

**Open questions for the team**
1. How many types are still easy to explain in the defence? Suggestion: 2-3.
2. Decide once in the morning, or again at every `replan()`? Suggestion: the map types once, "robot broken" and "too much work" every time.

**Steps, each one only if the one before gives something:**

- [ ] **1. Old data, no new runs.** The plan tests of 27.12 have many versions on the same 200 public days. Check: do some versions win on the
      same kind of days, or is it random? Compare with the best single version, on days not used to find the types
- [ ] **2. Measure the types on the big collection.** For every day compute the facts of the table that are random on normal days and look for the ones that go with lost or expensive days.
      Find the types on seeds 8000-8249, check them on 8250-8499 (or on 7000-7999, if they are run)
- [ ] **3. Choose at most 2-3 types**, with a simple rule that every team member can explain, for example "work per robot above X"
- [ ] **4. Test 2-3 existing settings per type** (waiting penalty, fast first, availability cost, number of restarts), on one computer
- [ ] **5. Accept only if** the total is at least 3% cheaper on days not used before, there are not more lost days, and no missed order or stranded robot.
      Final check on 9001-9100, once
- [ ] **6. Special settings, separately:** change one thing at a time (chargers, robots, battery, orders, deadlines, breakdowns), 20 days per value, against
      the baseline. Shows where our strategy breaks, also for the defence. Only after the big collection: both at once would disturb each other

**Stop if** step 1 or 2 shows no type that repeats on new days. Then the days are only random, and one strategy is right.

## 6. Smaller tasks

- [ ] **Team reads the papers once** (added 19.12): the four papers (DESIGN, TEST_LOG, BUG_HUNT,
      PREDICTIONS_ANALYSIS)
- [ ] **Optional: rest of the code review** (added 18.12): B2.3, B3, B5, B6 in
      [`CODE_REVIEW.md`](stage2/our_stage2/CODE_REVIEW.md); each changes results, so each needs a test run
- [ ] **Optional: less computing time** (added 17.12). It is 5% of the grade; half the search time gave the same static results

---

## The current version (our main solution)

**One version for all days:** `project/stage2/our_stage2/team09_b.py`, with the router `team09.py` next to it. It sees which kind of day it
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

Results: [log, 7.5](logs/LOG_B.md#75-the-main-solution-and-what-was-scrapped).

**If a plan turns out better on one kind of day only**, it goes into the same file and is switched on for that kind of day. We keep
one version.

**Backups**, all in `project/stage2/backups/`:

| backup | use it if |
|---|---|
| `b12_b6/team09_b_b5_b8_static.py` (B5 + B8 on static days only) | `replan()` turns out too slow |
| `b12_b6/team09_b.py` (plain B12 + B6) | B5 or B8 turns out unsafe |

The full test of the main solution (16.12, without the reserve fix) is stored under the tag `b12_b6__b5_b8_b4`. `results.db` is not in git,
so it is only on this PC.

**Days of the full test:** public 8001-8100 and 1-3; hidden-size 1-5, 77, 78 and 8001-8030. That is 140 days, static and dynamic.

## Rule: special days are run again alone

*Team, 16.12.*

**When it is needed:** only for errors, slow `replan()` or a doubt about the PC. A rerun uses the same random numbers, so it shows
whether a result repeats, not whether a version was lucky ([log, 7.3](logs/LOG_B.md#73-the-three-versions-again-on-another-pc)).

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

**Commands** (from `project/stage2/bench`; the first run stays stored as repeat 0):

```
py bench.py run <file> --tag <tag> --router <router> --mode <static or dynamic> --jobs 1 --seeds <day> <day> --repeat 3
py bench.py report <tag> --vs <other tag> --only-repeat 0
```

## Ideas for later

*Not planned.*

Sorted by preference; the order was suggested on 17.12 and is not agreed yet.

3. Keep restarting the search while there is time, instead of 4 fixed restarts (added 14.12)
4. A pool of 20-30 plans for the final simulation (added 12.12)
6. The B12 router without the route reuse: explains a result, but brings no gain by itself (added 15.12)

### Several ways to fix each open problem

*Added 30.12. Only ideas: nothing is built or tested.* Every way was compared with what already failed ([`rejected/`](stage2/rejected/README.md)). "Limit" = the most it could win, not what we expect.

**Our order, best first:** 4a, 2b, 1a, 4b, 1b. The first two should not make normal days worse, so they are the safest to try.

#### Problem 1: orders are left behind when new ones arrive

*Limit: 18% of our cost on public dynamic days is orders that could still have been on time when a less urgent one was started first.*

| way | how | why it could work | danger |
|---|---|---|---|
| **1a. Expect delays** | this is [plan d18](#d18-plan-for-the-delay-that-new-orders-will-cause-first-helps-on-every-kind-of-day): later deliveries count as a bit later than planned | an order at risk looks late early enough to be moved forward | close to A2, which failed |
| **1b. Count more orders** | the price for waiting counts only the next 3 orders of a robot (`SOON`). Try 4, 5 and all | today it does not matter for this price if an order is 4th or 10th in the list, so it can slide back almost for free. We found no test of another value | small: d17v2 (a higher price) failed |
| **1c. Calmer plans** | in `replan()`, a very small price for moving an order later than in the last plan | with nearly equal plans the search picks one by chance, and each time another order can lose its place | too high a price blocks useful changes |
| **1d. A limit** | an order may be passed at most 3 times, then it goes first | easy to explain; 85% of this cost is orders passed by 2 or more | close to fairness (A3), which cost +8.0% |

#### Problem 2: a breakdown locks the order to the broken robot

*Limit: 6% of our cost is the lateness that breakdowns add to priority orders, and about 7% the same for normal orders.*

| way | how | why it could work | danger |
|---|---|---|---|
| **2a. Short jobs for priority orders** | this is [plan d19](#d19-keep-priority-orders-on-short-jobs-second) | less time in which a breakdown can hit | close to d8, which failed |
| **2b. Split the job** | when the way to the pickup has a charging stop inside, plan the stop as its own `charge` task, then the order | same roads and same charging, so the same cost. But the order is locked only after the charging, and `replan()` can still give it to another robot. Also helps with problems 1 and 3 | the stop must be exactly the one the router would make; check that the cost of a static day does not change |
| **2c. Start later** | if a robot would arrive before the release, let it start the order later | it is not locked while it would only wait | our waiting price already avoids most of it, so first count how often it still happens |
| **2d. Rescue start** | idea 5, B1 below: at a breakdown, share out only the broken robot's list | the other robots keep their good plan | extra starts did not help before (d2, d4) |

#### Problem 3: a charger disappears and strands robots

*Not in the normal grader. The cause in 4 of 6 cases: the router adds its own charging stop and charges only enough to arrive at the next charger with almost 0.*

| way | how | why it could work | danger |
|---|---|---|---|
| **3a. Split the job** | the same as 2b | after the stop the robot is free again, so `replan()` can send it elsewhere | a robot already on its way to the missing charger is still not saved |
| **3b. Charge a little more** | at a stop that the router adds, plan it ourselves and charge enough to reach a second charger | hits the real cause, without the detours of B16 | more charging time: B16 cost +4.5% on normal days |
| **3c. Careful only after the change** | when `replan()` gets a `world_change`, use the safe charging of B16 from then on | costs nothing on normal days, because it starts only at the event | does not save a robot that is already on its way |

#### Problem 4: big days need all the computing time

*On the notebook, 499 of 500 big static days used all the search time, and 54% of the `replan()` calls on big dynamic days reached 2.9 s of about 3 s. So a slow computer gives worse plans.*

| way | how | why it could work | danger |
|---|---|---|---|
| **4a. Same work, faster** | (1) `_warm_start` scores every list again from the start: reuse the unchanged part. (2) `anneal` builds a new dict in every step: keep one. (3) Remember the score of lists already seen. (1) and (2) are B3 in [`CODE_REVIEW.md`](stage2/our_stage2/CODE_REVIEW.md) | without the clock the plans stay exactly the same, so it can be checked day by day; with the clock there are more steps | low. (3) needs memory: measure first how often a list comes back |
| **4b. Finishing touch** | after the final choice on static days, try small changes to the best plan with `ctx.simulate` (about 3 ms each), late orders first, and keep only real improvements | the search uses an estimate, the simulator the real cost. The search stops at 25 s of 30 s, so about 2 s could still be used | the time limit: stop at 3 s left. d1 also used more simulations and failed, but it chose between finished plans |
| **4c. Fewer restarts on a slow computer** | measure the steps per second at the start; if they are few, do 2 long searches instead of 4 short ones | each search gets enough steps to finish well | on a fast computer nothing may change |
| **4d. Aimed moves** | S1 below: pick late orders more often | fewer useless steps | the search can get stuck |

**Not an option:** several processes at once. The limit counts the computing time of our process, so this would go around the rule.

#### Problem 5: the three computers cannot be compared yet

| way | how | why it could work | danger |
|---|---|---|---|
| **5a. 100 days instead of 500** | both PCs run only the big days 8000-8099, static and dynamic, two at a time: 200 runs, about 1 hour | the notebook has the same days, and every day is compared with itself | sees only big differences; two runs of one big dynamic day often differ by 17% |
| **5b. The first 100 days twice** | the same, with `--repeat 2` | shows how much is the computer and how much is luck | the search is random by the clock, so it must run on a quiet PC |
| **5c. All 500 days** | [task 3](#3-the-same-500-big-days-on-every-computer) | the best data | 4-6 hours per PC |

**We suggest 5a first.** If the PCs look the same, 5c is not needed.

#### How to test any of them

1. Build it in a copy, one way at a time. With its setting off, the plans must be the same as today.
2. First the cheap checks from the table (count how often it happens), then the runs.
3. Same pass rule as [d18 and d19](#tasks): at least 3% cheaper on days not used before, not more lost days. For 4a: the same plans, in less time.

### Ideas from the lectures

*28.12.2026, numbers updated 30.12.*

**Status: ideas only (team).** No code and no tests until the team says so. Made from the 16 lecture files (1a to 11), matched with what our data
shows ([`CHATLOG_5.md`](logs/CHATLOG_5.md)). Belongs to [plan T1](#5-plan-t1-a-strategy-per-type-of-day).

**What limits us**
- The submitted file may use only Python's standard library. A model can be trained outside, but inside the file it must be small: a few rules, a table of counts or a
  few weights. The 90% promise and the 5 s of `replan()` must stay safe.
- The lectures' example uses rain, hour and zone. **Our simulator has none of them.** Driving times are known exactly, so a model for driving time (lectures 7, 9) brings nothing.
  What we do not know is *how long an order waits for a free robot*.

**The data we have (30.12):** 1,000 runs of the notebook, days 8000-8499, of 35 orders = 35,000 orders with arrival, deadline, priority, delivery time and lateness.
The same days on the other two computers would add 70,000 more.

#### The best ideas

##### 1. A decision tree that finds the types of days (lecture 7b) – for plan T1
- **Question for the tree:** on this kind of day, which of two strategies wins?
- **Input:** facts known in the morning: distance to chargers, work per robot, known orders, slack. **Output:** strategy A or B.
- **Why a tree:** it becomes 2-3 `if` rules that everyone can explain in the defence.
- **Needs:** both strategies on the same days. The plan tests of 27.12 have that for 200 public days.
- **Danger (lecture 7b):** a deep tree learns the noise. So depth 2 at most, and a check on days it has not seen.

##### 2. "Will this order be late?" (lectures 8a, 11)
- When an order arrives, a small model gives the chance that it will be late: waiting orders per free robot, time to the deadline, driving time, priority, robots broken.
- **Use:** protect an order early if it is at risk but can still be saved. Today we use one fixed rule: a higher price in the last 10 minutes.
- **Model:** naive Bayes (a table of counts) or a small tree. A mistake on a priority order counts 3 times.
- **Must beat first:** a simple rule such as "less than X minutes of slack and no free robot".
- **Danger:** knowing that an order will be late does not create a free robot. If all robots are busy, only the order of the work can change.

##### 3. Search where it hurts (lecture 4, minimum conflicts)
- Our search changes a random order. The lecture's method picks a variable *that has a conflict*. For us: choose late orders, or robots with late orders, more often, for example in half of the
  moves.
- **Why:** lateness is about 90% of the cost of a dynamic day, and hidden-size static days run out of time.
- **Good:** small change, no training, easy to explain. We found no test of it in our logs.
- **Danger:** the search can get stuck, so part of the moves stay random. More search alone did not help on dynamic days (5.8), so static days are the better place to try.

##### 4. Look beyond the horizon (lecture 5, evaluation function and horizon effect)
- **Our main weakness in the lecture's words:** the final choice sees only today's known orders, so a plan can look good and be bad just after the horizon.
- **Idea:** add a learned "value of the situation" to the cost: where the robots end, when they are free, battery, orders still expected. Learned from the collected days.
- **Danger, the highest of all:** plan A1 (invented future orders) and d15 (robots ready first) are close to it and failed.

##### 5. Reschedule when a robot gets stuck (team, 28.12; lecture 6, monitoring and replanning)

**Why:** a robot breakdown is a cause of 5 of the 6 dynamic days lost in the collection, and of both days that are lost again and again (8114, 8178). Measured on all 500
dynamic days (DNB, 30.12): the first order a robot delivers after its breakdown carries **about 18% of all lateness**. 243 of these 921 orders are priority orders, and they
carry **47% of all priority lateness**. This is the most we could win, not what we would win: many of these orders would be late anyway.

**What the simulator allows**

| order of the broken robot | can another robot take it? | today |
|---|---|---|
| not started yet | **yes** | `replan()` runs at the breakdown and may move it; it knows when the robot is back |
| started: the robot drives to the pickup, waits there or carries it | **no**, even if it is not loaded yet | the order waits for the repair, 20 to 45 minutes |

So the order that hurts most cannot be saved **after** the breakdown. The idea therefore needs two parts.

**Part A, before: fewer important orders that can get stuck**
- **A1. Lock late.** An order is locked when its task starts. If the robot must charge before the pickup, charge as a task of its own: during it the order is still free.
- **A2. Short tasks for priority orders.** Between two similar plans, take the one where the robot is busy with a priority order for less time: near robot, no charging stop on the way.
- **A3. A price for the risk:** chance of a breakdown during the task x the lateness it would cause x weight. A priority order with little spare time gets
  expensive on a long task, a normal order with much spare time costs almost nothing. The chance must be a setting, not copied from the lecturer's day generator.

**Part B, after: a real rescue round**
- **B1. Rescue start.** Today the search has two starts: the old lists, and a greedy plan made from scratch. Both know when the broken robot is back. Extra start: the old lists,
  but only the broken robot's list is emptied and shared out (priority first, then least spare time). The other robots keep their good plan.
- **B2. The usual final choice** compares the rescue plan with the normal one, so the better one wins.
- **B3. When the robot is back,** its list is filled again at the next event, as today. There is no event for the end of a repair.

**Other ways to be stuck:** a stranded robot is out for the day and loses what it carries; the grader has had none with the final version. A long wait at a charger gives no event, so we
cannot react to it at once.

**Danger**
- Close to ideas that failed: spare time for priority orders only (d8, +2.0%), one robot kept free (B15, d3), safe charging (B16, d7, d13), extra starts (d2, d4).
  New here: the price depends on the time a task takes, and the extra start is used only at a breakdown.
- Part A changes every day, also days where nothing important breaks. Part B acts only at a breakdown, so it is safer, but it wins less: `replan()` already moves
  the orders that can be moved.

**To prepare**
1. For every breakdown in the collection: was the order locked, how much later did it come, how many later orders stayed with the broken robot
2. If few later orders stay with it, B1 cannot win much and is dropped
3. Pass rule: cheaper on days not used before, not more lost days, no `replan()` over 4 s

**Order:** first the measurement (no scheduler change). Then A2 / A3, because the locked order is the big part; B1 only if the measurement shows a gain.

#### Making our strong parts stronger

Strong parts as in [`CHATLOG_5.md`](logs/CHATLOG_5.md), section 2. Also ideas only.

| # | strong part | idea | lecture | gain we can hope for | danger |
|---|---|---|---|---|---|
| S1 | **Static days** (72% cheaper, 1 of 500 lost, by 0.2%) | **Better moves, not more time:** pick late orders more often (idea 3), and let the search count which kinds of moves helped so far and use those more | 4 | the best chance of the five: everything is known in the morning | the promise is measured on these days; must not cost time |
| S2 | **Reliable** (0 missed, 0 stranded) | **Plan checker with a safe way back:** if the time ends before the final choice, return our best plan by estimate, not the greedy one | 6 | protects against a bad surprise in the defence; no change on normal days | very low |
| S3 | **The 90% promise** | **Keep it at 90% and make the margin bigger** (with S1) | 11 | safety only: 90% already gives the full 25 points if kept, 10 if missed (test log 7.2) | none if the promise stays; a higher one would add risk for no points |
| S4 | **Low waiting at chargers** (38-49% less than the baseline) | **Charger time slots as constraints:** when two robots want the same charger, try the other charger or the other order there first | 4 | small: about 90% of the cost of a dynamic day is lateness, not work | extra time per step |
| S5 | **Few lost hidden-size dynamic days** (6 of 500, 4 of them mostly luck) | **Same result every time:** stop by number of steps, not by the clock, where the time allows it | 4 | easier tests and defence, not cheaper days | fewer steps can cost quality |

**Not worth pushing:** simply more search time. Half the time gave the same share on static days (test log 7.2), and more `replan()` steps gave nothing (5.5).
**New on 30.12:** less search does cost on hidden-size static days: +7% with four runs at a time, +74% with 13 (test log 7.6). So faster code or better moves (S1) could help there.

**Best two:** S1 for lower cost, S2 for safety.

#### What to prepare for each idea

A list for later. Nothing of it is started; the team decides when. The first thing, the runs on three computers, is [task 3](#3-the-same-500-big-days-on-every-computer).

**For every idea**
- [ ] The runs are finished. A cost test needs a quiet computer.
- [ ] Days for building and days for checking are separate. A last group of days is used once, at the end.
- [ ] The rule to pass is written **before** the test, for example: at least 3% cheaper on unseen days, no new lost day, 90% promise safe.
- [ ] Several runs per day and version: two runs of the same hidden-size dynamic day typically differ by 11-14%.
- [ ] Work in a copy; the submitted version stays as it is.

| idea | we already have | to prepare |
|---|---|---|
| **1. Tree for types of days** | different strategies on 200 public days; the days can be made again from their seed | 1. table with the morning facts of each day 2. the strategies to compare 3. both on the same hidden-size days 4. a simple rule to beat: one strategy for all days |
| **2. "Will it be late?"** | for every order: arrival, release, deadline, priority, delivery, lateness, robot; the events of the day | 1. script that rebuilds what was known when the order arrived (waiting orders, busy robots, robots broken) 2. simple rule to beat: little slack and no free robot 3. price of a wrong alarm against a missed late order 4. check for leaks |
| **3 and S1. Search where it hurts** | the test bench; the 7 days with a known best cost | 1. count which moves help today 2. test copy with a setting for the share of aimed moves (0 = today) 3. time per step before and after |
| **4. Beyond the horizon** | when each robot delivered | 1. **save robot position and battery at every event: the runs do not do it now** 2. new runs with that 3. read again why A1 and d15 failed |
| **S2. Safe way back** | the place in the code is known (review B5) | 1. test that makes the time run out on purpose 2. the same days before and after: normal days must not change |
| **S3. Bigger margin for the promise** | the 7 days; results at normal, 2x and 3x slower speed | nothing of its own: repeat that check after S1 |
| **S4. Charger time slots** | charger waiting per run | 1. count how often two robots want the same charger, and what the waiting costs 2. stop here if it is small |
| **S5. Same result every time** | search time per run | 1. count the steps that fit into the time on each of the three computers 2. set the limit by the slowest one 3. compare the cost |

**Least to prepare:** S2, then S1. **Most:** idea 4, because it needs new runs.

#### Useful for the work and the defence, without changing the scheduler

| lecture | idea | what we get |
|---|---|---|
| 11 | **Groups, not only the average:** report every test by type of day | shows types where a "better" version is worse |
| 11 | **Shadow test:** old and new version on the same days, the old one stays official | a safe way to accept a version; backup ready for a rollback |
| 11 | **No leaks:** a model may not use the delivery time or later breakdowns | avoids results that are too good to be true |
| 11 | **Feedback loop:** the data comes from our current strategy; after a change the model is outdated | collect again after every big change |
| 6 | **Expected against real:** after every event, compare the planned delivery times with the real ones | explains each lost day, and what broke in the live change |
| 5 | **An opponent:** remove each charger in turn and look for the worst case | a list of weak chargers for the defence; not in the scheduler, because safe charging (B16, d7, d13) cost more |
| 4 | **Random algorithm: 20-30 runs, report best, mean and worst** | honest numbers; we usually had 1-3 runs |
| 8b | **Cluster the days** without labels (k-means, normalised facts) | a first look at whether types exist, before idea 1 |

#### Not worth it for us

| lecture | why not |
|---|---|
| 9, 10a, 10b: neural networks, deep learning | small table of numbers, hard to explain, no libraries allowed. The lecture itself says: a simple model fits here |
| 10b: LLM | nothing in our task is text |
| 8b: a fixed zone per robot | orders are spread evenly, and with 3-5 robots a fixed zone leaves a robot idle while another is late. Only as an extra start plan |
| 5: minimax, MCTS | nobody plays against us; simulating random futures is close to A1, which failed |
| 6: a general planner (PDDL) | finds a valid plan, we need a cheap one; our search does that |
| 2, 3: more on search | already used: A* in the router |

#### Suggested order, if the team decides to start

1. **Cluster / tree on the old data** (ideas 1 and 8b): no new runs, shows if types exist
2. **Search where it hurts** (idea 3 and S1): smallest change; S2 is a small safe fix that can go with it
3. **"Will it be late?"** (idea 2): when the big collection is ready
4. **Beyond the horizon** (idea 4): only if 1-3 give something
5. **Stuck robot** (idea 5): the measurement can be done at any time on the collected days; it may move up after that. **After the results of 30.12 we suggest to do this
   measurement first:** breakdowns are behind both days that we lose again and again

**If there is a part C** about machine learning (a guess), idea 2 is almost the example of lectures 8 and 11, and our data would be ready for it.
