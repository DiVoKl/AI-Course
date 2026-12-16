# Team 09 – part B working folder

| file | what it is |
|---|---|
| `team09_b.py` | our scheduler (simulated annealing over each robot's order list) – the submission file; since 16.12 B12 + B6 + B5 + B8 + B4 (TEST_LOG B31) |
| `team09.py` | our part A router (stage 1 solution + returns `None` when there is no route, so part B sees "no route", not an invalid plan); since 15.12 the fast version of plan B12 (map kept across requests, exact "relaxed" A* guess – same routes, ~4x faster) |
| `DESIGN.md` | design document: the 7 questions, with the measurement behind each decision |
| `archive/TEST_LOG.md` | the old log by date, entries B1-B31 (closed 16.12) |
| `TEST_LOG_BY_THEME.md` | **the log:** every test by theme, with every decision and its reason; every finished version and the removed files in section 10 |
| `BUG_HUNT.md`, `faulty_scheduler_fixed.py` | the bugs we found in the course's `faulty_scheduler.py`, and the fixed file |
| `PREDICTIONS_ANALYSIS.md` | predictions vs measurements, with the reasons for the gaps |
| `my_oracle_b.py` | exact oracle for tiny days (every split x every order, template charging rule) |
| `predictions_b.json` | the predictions we submitted on 09.12 (2,200 / 2,500 / 1,000 / 13,000 / 13,000 / 27,000) |
| `predictions_b_v1.json` | an older draft (2,900 / 1,300 / 12,000) – matches the table in the notes, NOT what we submitted |
| `PREDICTIONS_NOTES.md` | our notes from 05.12 explaining the draft numbers |
| `results/` | grader runs of 15.12 with B12 + B6, **not yet repeated with the main solution of 16.12**: public 1-3 + predictions + replays, hidden dynamic 1-3, hidden static 1-5/77/78 (contract), personal day 1009, tiny days vs our oracle; `results/results_baseline_public.json` = the template baseline (12.12) |
| `measurements/*.txt` | prototype-era logs (before the current scheduler) |
| `measurements/v2/` | step 2: current scheduler, public days x3 runs, hidden-size static days |
| `measurements/diag/` | diagnosis of hidden day 3 (static) – see `hidden3_diagnosis.md` |
| `measurements/step4/` | step 4: replan reliability and cost |
| `measurements/step5/` | step 5: exact oracle on tiny days, cross-exchange move |
| `measurements/step6/` | step 6: spread over 5 runs, stress days, break_it |
| `measurements/step7/` | step 7: bug hunt runs (faulty and fixed) |
| `measurements/step8/` | step 8: contract, normal and simulated 2x slower machine |
| `measurements/step9/` | step 9: predictions run |
| `measurements/safety_16_12/` | unexpected events and harsh days: the main solution (`_main`) and plain B12 + B6 (`_plain`) |
| `tools/break_safe.py` | test tool: `break_it_b.py` with a time limit on creating each day (see test log B12) |
| `tools/diag_day.py` | test tool: rebuilds a static day, compares our estimate with the simulator per order |
| `tools/event_test.py` | test tool: injects events the grader does not generate (unknown kind, world_change ...) |
| `tools/router_check.py` | test tool: the old router against ours on 2,500 random routes |
| `../bench/` | test bench (14.12): `bench.py` runs any version on seeds 8001-8100 and stores every run in `results.db` (not in git); see `archive/TEST_LOG.md` B16. Reset 15.12: old data summarized in `SUMMARY_before_reset.md`, new runs one day at a time (B30) |
| `../backups/base/` | backup: `team09_b.py` / `team09.py` before B12 + B6 were adopted on 15.12 (TEST_LOG B30) |
| `../backups/b12/` | backup: the same version + B12 only |
| `../backups/b12_b6/` | backup: B12 + B6, the version before 16.12; also `team09_b_b5_b8_static.py` (B5 + B8 on static days only) and the open test `team09_b_b5_b8_b4_b15.py` |
| `../experiments/make_plan_files.py` | writes the two extra files in `../backups/b12_b6/`; change a plan here, not in the files |
| `../experiments/b15/PLANNING.md` | design of plan B15 (optional, not run yet) |

The official course files stay untouched in `../teachers_stage2/` (updated on 14.12 to the lecturer's new `fleet.py`, `grader_b.py`, `break_it_b.py`; the previous versions are in git, before commit 1103020). There is no need to copy them: run the grader
from there, with this folder as the current directory (the grader finds `team09.py` next to `team09_b.py`):

```
cd stage2/our_stage2
python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3                       # public days 1-3, static + dynamic
python ../teachers_stage2/grader_b.py team09_b.py --size hidden --mode static --seeds 77
python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 --show                   # + visual replay in the browser
python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios all --baseline
```

(Windows: `py` instead of `python` also works.)
