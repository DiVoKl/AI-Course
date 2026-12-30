# Stage 2: every file, and how to run it

Code, tools and results are in [`project/stage2/our_stage2/`](../../../project/stage2/our_stage2/), documents are here and in [`docs/logs/`](../../logs/).

## Our code

| file | what it is |
|---|---|
| `team09_b.py` | our scheduler (simulated annealing over each robot's order list) – the submission file; since 16.12 B12 + B6 + B5 + B8 + B4 (CHATLOG_1 B31), since 27.12 also the reserve fix and d17v6, fast orders first (log 5.8) |
| `team09.py` | our part A router (stage 1 solution + returns `None` when there is no route, so part B sees "no route", not an invalid plan); since 15.12 the fast version of plan B12 (map kept across requests, exact "relaxed" A* guess – same routes, ~4x faster); since 27.12 low-energy routes on some maps (router2, log 5.8) |
| `my_oracle_b.py` | exact oracle for tiny days (every split x every order, template charging rule) |
| `predictions_b.json` | the predictions we submitted on 09.12 (2,200 / 2,500 / 1,000 / 13,000 / 13,000 / 27,000) |

## Documents

| file | what it is |
|---|---|
| `DESIGN.md` | source of the design document (handed in as `DESIGN.pdf`): the results and the 7 questions (3 pages); changes made because of a problem point to bug-hunt part 2 [a]-[i] |
| `docs/logs/CHATLOG_1.md` | chat log 1 (was `archive/TEST_LOG.md`, moved to `docs/logs/` on 19.12): the old log by date, entries B1-B31 (closed 16.12) |
| `LOG_B.md` | **the log:** every test by theme, with every decision and its reason; every finished version and the removed files in section 10 |
| `BUG_HUNT.md`, `faulty_scheduler_fixed.py` | the bugs we found in the course's `faulty_scheduler.py`, and the fixed file |
| `LOG_A.md` | source of the test log (handed in as `TEST_LOG.pdf`) |
| `DECISIONS.md`, `CODE_REVIEW.md` | every decision in plain words; the code review |
| `PREDICTIONS_ANALYSIS.md` | predictions vs measurements, with the reasons for the gaps |
| `PREDICTIONS_NOTES.md` | our notes from 05.12 explaining the draft numbers |
| [`final_results/`](final_results/) | what the final version does on many days, and why it loses on some |

## Results

| file | what it is |
|---|---|
| `results/` | grader runs of 19.12 with the version of that day and the 90% promise (`grader_output_19_12.txt` = the printed output): public 1-3 + predictions + replays, hidden dynamic 1-3, hidden static 1-5/77/78 (contract), personal day 1009, tiny days vs our oracle; `results/results_baseline_public.json` = the template baseline (12.12) |
| `results/final_27_12/` | official grader run of the final version (27.12): the source of its numbers; the files one level up are from 19.12 |

## Raw measurements

| file | what it is |
|---|---|
| `measurements/predictions_05_12/` | baseline and prototype runs behind the predictions of 05.12 |
| `measurements/v2/` | step 2: current scheduler, public days x3 runs, hidden-size static days |
| `measurements/diag/` | diagnosis of hidden day 3 (static) – see `hidden3_diagnosis.md` |
| `measurements/replan_reliability/` | step 4: replan reliability and cost |
| `measurements/oracle_tiny_days/` | step 5: exact oracle on tiny days, cross-exchange move |
| `measurements/spread_stress_breakit/` | step 6: spread over 5 runs, stress days, break_it |
| `measurements/bug_hunt/` | step 7: bug hunt runs (faulty and fixed) |
| `measurements/promise/` | step 8: contract, normal and simulated 2x slower machine |
| `measurements/predictions_final/` | step 9: predictions run |
| `measurements/safety_16_12/` | unexpected events and harsh days: the main solution (`_main`) and plain B12 + B6 (`_plain`) |
| `measurements/bench_16_12/` | per-day results (cost, lateness, work, missed, stranded, times) of the final version and the baseline on the 140 bench days, exported 19.12 from `results.db` – the source of the 100-day and 30-day numbers in the papers |
| `measurements/plans_b15_c_27_12/` | raw results of the rejected plans B15, C1 and C2 (27.12); the code was removed, see `docs/stage2/rejected/README.md` |
| `measurements/plans_d_27_12/` | raw results of plans d1 to d17 and router2 (27.12); test log 5.8 |
| `measurements/three_computers/` | the final version on 4,000 day-runs, on three computers; index of all raw results: [`measurements/README.md`](../../../project/stage2/our_stage2/measurements/README.md) |

## Test tools

| file | what it is |
|---|---|
| `tools/break_safe.py` | test tool: `break_it_b.py` with a time limit on creating each day (see test log B12) |
| `tools/diag_day.py` | test tool: rebuilds a static day, compares our estimate with the simulator per order |
| `tools/event_test.py` | test tool: injects events the grader does not generate (unknown kind, world_change ...) |
| `tools/router_check.py` | test tool: the old router against ours on 2,500 random routes |
| `tools/update_version_map.py` | adds the results of 27.12 to `docs/VERSION_MAP.pdf` |

## Next to this folder

| file | what it is |
|---|---|
| `../bench/` | test bench (14.12): `bench.py` runs any version on seeds 8001-8100 and stores every run in `results.db` (not in git); see `docs/logs/CHATLOG_1.md` B16. Reset 15.12: old data summarized in [`docs/logs/SUMMARY_before_reset.md`](../../logs/SUMMARY_before_reset.md), new runs one day at a time (B30) |
| `../backups/base/`, `../backups/b12/` | deleted 18.12 (in git commit 92c1fea): the version before 15.12, and the same with the fast router only |
| `../backups/b12_b6/` | backup: B12 + B6, the version before 16.12; also `team09_b_b5_b8_static.py` (B5 + B8 on static days only) |
| `../experiments/make_plan_files.py` | writes the backup `../backups/b12_b6/team09_b_b5_b8_static.py`; change a plan here, not in the file. Plan B15 was rejected on 27.12, so its test file is no longer written |
| `../backups/fix_router2/` | backup: the final version without d17v6 |

## Run it

The official course files stay untouched in `../../../teachers/stage2/` (updated on 14.12 to the lecturer's new `fleet.py`, `grader_b.py`, `break_it_b.py`; the previous versions are in git, before commit 1103020). There is no need to copy them: run the grader
from there, with this folder as the current directory (the grader finds `team09.py` next to `team09_b.py`):

```
cd project/stage2/our_stage2
python ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3                       # public days 1-3, static + dynamic
python ../../../teachers/stage2/grader_b.py team09_b.py --size hidden --mode static --seeds 77
python ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 --show                   # + visual replay in the browser
python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios all --baseline
```

(Windows: `py` instead of `python` also works.)
