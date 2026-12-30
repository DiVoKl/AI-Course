# replan(): reliability first, then cost

All commands are run from `project/stage2/our_stage2`. Every number below is in the `.txt`/`.json` next to this file.

## 1. Reliability of the version we started from (no code change)

| test | command | result |
|---|---|---|
| 7 hidden-size dynamic days | `python ../../../teachers/stage2/grader_b.py team09_b.py --size hidden --mode dynamic --seeds 1 2 3 4 5 77 78` | 0 stranded / 0 missed / 0 warnings / 0 router ERRORS, longest replan 1.56 s |
| public dynamic 4, 5, 1009 | `python ../../../teachers/stage2/grader_b.py team09_b.py --mode dynamic --seeds 4 5 1009` | same, longest replan 1.75 s |
| break_it_b x30 | `python ../../../teachers/stage2/break_it_b.py team09_b.py --tries 30` | no failure in 30 tries |
| unseen events, days 1-3 | `python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios all --baseline` | unknown kind, fake robot_stranded, road removed, slower charging: no crash / stranding / missed order |
| | | **charger removed: robot stranded on days 1 and 2** (it was driving to that charger with just enough battery; replan cannot change a current task) |
| | | battery cut to 70%: 3 missed orders – physically impossible after the cut (`small_battery_missed_check.txt`), not a bug |

## 2. Cost: why dynamic day 1 (and hidden day 3) were worse than the baseline

`day1_dynamic_ours_vs_baseline.txt`: robot 0 starts the day AT the pickup of order 9 (release t=4,080) and order 9 is
its first task, so it waits there from t=0 to t=4,080 – and a robot's current task cannot be changed by replan().
Orders 5 (arrives t=2,970) and 7 (both deadline 4,850) needed a nearby free robot; together they cost ~4,000 lateness.
On a static day waiting is free, so the search sees nothing wrong with "drive to the pickup and wait".

**Fix: `WAIT_PENALTY`** (dynamic days only, `ctx.day.mode == "dynamic"`): every second a robot would wait at a pickup
for the release costs `WAIT_PENALTY` in the search's estimate and in the final choice between candidates
(simulated cost + penalty x estimated waiting). It prices the lost flexibility of a committed robot.

Tuning (`tools/tune_dynamic.py`, 13 dynamic days: public 1-5, 1009, hidden 1-5, 77, 78; grader rng seed = run 0):

| WAIT_PENALTY | total cost, 13 days | vs baseline 621,563 | days worse than baseline |
|---|---|---|---|
| 0 (before) | 294,881 | 52.6% lower | 2 (public 1, hidden 3) |
| 0.05 | 206,816 | 66.7% lower | 0 |
| 0.1 | 203,007 | 67.3% lower | 0 |
| 0.2 | 228,606 | 63.2% lower | 0 |
| 0.5 | 195,956 | 68.5% lower | 0 |

Repeated with rng runs 1 and 2 (`tune_wait_penalty_seeds12.txt`): 0.1 → 222,470, 0.3 → 218,338, 0.5 → 219,092
(means). Hidden day 3 decides: with 0.1 it is below the baseline (11,053) on average (9,222 / ~6,400 / 14,629 over
the three runs); with 0.3 and 0.5 it is above. **Chosen: 0.1** – the most robust against the baseline, and the
smallest change to our original objective.

## 3. Repair vs rebuild

replan() builds two starts – `rebuild (greedy)` from scratch and `repair (old plan)` (previous lists, new orders
inserted at their cheapest place) – anneals from both and lets ctx.simulate choose. Winners over all replans of the
13 days (WAIT_PENALTY = 0.1, rng run 0): repair-based 116 (repair 32 + search from repair 84), rebuild-based 74
(rebuild 21 + search from rebuild 53). Neither dominates, so we keep both; together they still use < 2 s of the 5 s.

## 4. Charger margin (`CHARGER_MARGIN`)

When our plan sends a robot to a charger ("charge first", or a deliver task with a charger stop), it must arrive
with enough battery to reach the nearest OTHER charger; options that break this are used only if no option keeps it.

`python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios no_charger --set WAIT_PENALTY=0.1 CHARGER_MARGIN=True`

| day | margin off | margin on |
|---|---|---|
| 1 | robot stranded, cost 20,244 | no stranding, 11,158 |
| 2 | robot stranded, cost 25,487 | no stranding, 8,287 |
| 3 | robot stranded, cost 20,919 | robot stranded, cost 25,535 |

Known limit (accepted): on day 3 the only feasible way for order 5 goes through charger 15, which is isolated (26
units to the next charger). Arriving there with 26 spare would need two planned charging stops before it; a task can
hold one, and the router tops up only what it needs. So the fallback (keep the order, unsafe stop) was used.

Cost of the margin on normal days (`python tools/tune_dynamic.py --name CHARGER_MARGIN --values 0 1 --mode dynamic`
and `--mode static`, WAIT_PENALTY = 0.1, 13 days each, rng run 0):

| | margin off | margin on |
|---|---|---|
| 13 dynamic days, total | 202,020 | 205,819 (+1.9%) |
| 13 static days, total | 71,165 | 70,212 (-1.3%) |
| static, share of the way baseline -> best known | 100% | 101% |
| days worse than baseline / stranded / missed / crashes | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

Single days move a lot in both directions (static public 1: 2,432 -> 1,770; hidden 78: 4,161 -> 5,021), so the
difference is within the run-to-run noise. **Decision: margin on** – no measurable cost, 2 of 3 strandings removed.

Note: the same day can differ between these runs and the grader (e.g. hidden 77 static: 6,679 in the grader,
7,797 here) because on hidden-size days the search stops on the CPU clock (25 s guard), and 6-8 runs in parallel
make each run a bit slower. Static results at hidden size depend on the machine's speed.

## 5. Final check of the step 4 version (WAIT_PENALTY 0.1, CHARGER_MARGIN on, REPLAN_MIN_LEFT 2.0) – `final/`

| day | before step 4 | after | baseline |
|---|---|---|---|
| public 1 dynamic | 14,036 | 8,030 | 13,200 |
| public 2 dynamic | 13,708 | 7,815 | 33,247 |
| public 3 dynamic | 28,458 | 5,331 | 55,308 |
| hidden 3 dynamic | 13,508 | 10,192 | 11,053 |
| hidden 77 dynamic | 32,702 | 24,394 | 117,090 |
| public 1 / 2 / 3 static | 2,432 / 2,495 / 976 | 1,770 / 2,712 / 976 | contract 101% MET |

0 stranded / 0 missed / 0 warnings on all grader days; longest replan 1.36 s. Event scenarios (`final/step4_events.txt`):
only the known charger-15 case on day 3 strands; the battery-cut scenario misses orders that became unreachable –
which ones depends on where the robots are at the cut (day 3: margin off → 8, 11, 16; margin on → 8, 9, 11, 16;
margin on + penalty 0 → 8, 11), and margin on is the cheaper of the two (60,436 vs 73,902).
