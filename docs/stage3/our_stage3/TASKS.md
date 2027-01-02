# Stage 3 tasks: will the order be late?

Written 02.01.2027 from the lecturer's [part C document](../../../teachers/stage3/project_partC_student_document.docx) and a check of what is already in
[`project/stage3/our_stage3/`](../../../project/stage3/our_stage3/README.md). Our campus: 1009.

**Must** = the document asks for it, or points depend on it. **Nice** = only if the must tasks are done. Suggested days are ours, not the lecturer's.

## Deadlines

| date | what | state on 02.01 |
|---|---|---|
| 31.12.2026 | predictions | **handed in** (team, 02.01) |
| **10.01.2027** | final zip | **8 days left** |
| 12-14.01.2027 | defence, 15 minutes, the whole team | to prepare |

## Order of work

| # | task | must / nice | urgent | points | suggested day |
|---|---|---|---|---|---|
| 1 | [Predictions handed in](#1-predictions-handed-in) | must | **done** | 10 | - |
| 2 | [Install scikit-learn, run the grader](#2-grader-runs-on-this-pc) | must | **today**, 4-8 need it | - | 02.01 |
| 3 | [Write `monitor()`](#3-monitor) | must | **yes**, not written | 10 | 03.01 |
| 4 | [Write `tests_c.py`](#4-tests_cpy) | must | **yes**, not written | 6, with task 5 | 04.01 |
| 5 | [Bug hunt and its report](#5-bug-hunt) | must | **yes**, not written | 6, with task 4 | 05.01 |
| 6 | [Decide: keep or change model, threshold, scheduler](#6-freeze-the-model-and-the-scheduler) | must | before task 7 | 30 + 10 | 05.01 |
| 7 | [Design document, PDF, up to 6 pages](#7-design-document) | must | **yes**, not written | 20 | 06-08.01 |
| 8 | [Build, test and hand in the zip](#8-final-zip) | must | by 10.01 | all | 09.01 |
| 9 | [Prepare the defence](#9-defence) | must | after 10.01 | 10 | 11.01 |
| 10 | [Extras](#10-nice-to-have) | nice | no | - | only if time is left |

## Already done (28.12)

| part | points | state | evidence |
|---|---|---|---|
| `split_by_day`, `choose_threshold` | 4 | PASS in our grader | [`grader_28_12.txt`](../../../project/stage3/our_stage3/measurements/grader_28_12.txt) |
| `train`, `predict_proba`, `THRESHOLD` | 30 | practice days 41-50: recall 81.6%, cost 15% below "flag every order" | the same file |
| model comparison, random split against split by day | in the document | 5 models + ours, on the same splits | [`model_comparison_1009.txt`](../../../project/stage3/our_stage3/measurements/model_comparison_1009.txt) |
| choice of the threshold | in the document | 0.069, aims for recall 90% on unseen days | [`threshold_final_1009.txt`](../../../project/stage3/our_stage3/measurements/threshold_final_1009.txt) |
| scheduler with the prediction | 10 | -20.4% on 6 practice days, -6.6% on 48 extra days, about 0 on 37 other campuses | [`system_1009_48_extra_days.txt`](../../../project/stage3/our_stage3/measurements/system_1009_48_extra_days.txt), [`system_37_campuses.txt`](../../../project/stage3/our_stage3/measurements/system_37_campuses.txt) |
| predictions file and note | 10 | written: recall 0.90, cost 0.59, system change -0.05 | [`predictions_c_team09.json`](../../../project/stage3/our_stage3/predictions_c_team09.json) |

The points are the maximum of each part, not what we have for sure: the grade comes from hidden days.

## Which plans matter now

All open plans, also those of [`CURRENT_PLAN.md`](../../CURRENT_PLAN.md), judged on 02.01 by what they give until 14.01. A suggestion; the team decides.

| group | plan | why |
|---|---|---|
| **Needed** | tasks 2-9 of this file | they are the part C grade |
| **Needed** | defence of stage 2 | graded; the date is set per team. Preparing needs no new runs |
| **Much less needed** | team reads the stage 2 papers once | helps in the defence, one evening |
| **Much less needed** | safe way back when the time runs out (S2, review B5) | small and safe, but never needed in a test, and stage 2 is finished |
| **Not important now** | the same 500 big days on the two PCs | about stage 2 only, and blocks the PCs for hours |
| **Not important now** | d18, d19, T1, other scheduler ideas | stage 2 is finished, and part C uses the baseline scheduler |
| **Not important now** | rest of the code review, less computing time | each needs new tests, for no part C points |

## Do we need new runs?

| run | needed? | when |
|---|---|---|
| full grader run, campus 1009 | **yes**, short | after `monitor()` is written, and once more on the final zip |
| `monitor()` on history and on the weeks of the other campuses | **yes**, short | task 3 |
| `faulty_model.py`, before and after the fix | **yes**, short | task 5 |
| `set_threshold.py`, `compare_models.py`, `system_test.py`, `more_days.py` again | **only if** model, threshold or scheduler change | task 6 |
| more stage 2 runs | **no** | - |

## What the earlier runs taught us

**Part C runs (28.12)**
1. **Aim higher than the requirement.** Aiming for recall 80% met it on only 38% of the test sets, aiming for 90% on 80% (trained on 30 days).
2. **The best model is not the most complex one.** Plain Naive Bayes was cheaper than the random forest (0.558 against 0.617).
3. **A good model does not make a better day by itself.** The same average risk for every order helped about as much as our model (-8.0% against -6.1%, shift 3,000 s).
4. **Planning risky orders first hurts** (+6% on our campus, +10% on the others); asking for their delivery earlier is the better use.
5. **The gain of the system is not certain.** -6.6% on 48 days, but the days differ so much (sd 0.47) that the average is uncertain by about 7 points. The -20.4% comes from
   6 days only. On the 12 hidden days expect a much wider range.

**Stage 2 runs, useful here** ([`CHATLOG_5.md`](../../logs/CHATLOG_5.md), section 8)
1. Do not judge by one day or a few days: a few days carry most of the cost.
2. Settings chosen on known days often fail on new days, so keep days for the last check.
3. Breakdowns and orders that arrive during the day cause most of the lateness. Worth checking in late orders that the model did not flag.

## The tasks

### 1. Predictions handed in
- [x] `predictions_c_team09.json` was handed in (confirmed by the team on 02.01). Do not change the numbers any more

### 2. Grader runs on this PC
The grader was not run again yet on this PC. The results above are from 28.12.
- [x] `py -m pip install scikit-learn numpy` (done 02.01 on Dima's PC: scikit-learn 1.10.0, numpy 2.4.4, Python 3.14.0)
- [ ] In `project/stage3/our_stage3/`: `py ../../../teachers/stage3/grader_c.py team09_c.py --predictions predictions_c_team09.json`
- [ ] The results are the same as in `grader_28_12.txt`

### 3. `monitor()`
Now it always answers "no alarm": quiet in the normal week (5 points), but it misses the drift week (5 points).
- [ ] `train()` also stores what normal days look like: average and spread of the features
- [ ] `monitor(model, rows)` compares the new rows with that and returns `{"alarm": ..., "why": ...}`, with numbers in `why`
- [ ] Choose the alarm limit on history: groups of 10 history days should (almost) never give an alarm
- [ ] Alarm on the drift week and quiet on the normal week, for our campus and the others in `teachers/stage3/monitor/`
- [ ] Write down which change it cannot see (for example slower roads with the same features). Needed in the document

What we saw on 02.01 in the files of campus 1009: in the drift week it rains on **every** order (history: 36%), `n_pending` is 0.34 standard deviations lower, the other features
hardly move. **Do not check rain only:** the grade and the defence use other weeks, where something else can change. Two traps: rain is the same for a whole day, so 180 rows are
only about 10 independent values; and the rows have no `day` column.

Done when: `--part monitor` shows "as it should be" twice.

### 4. `tests_c.py`
At least 3 tests. It may read the data files; `team09_c.py` may not.
- [ ] Every probability is between 0 and 1
- [ ] The model uses no outcome column: `predict_proba` gives the same answer with and without them in the row
- [ ] `train()` ends in time (limit 60 s of computing time; 0.5 s on 28.12)
- [ ] `split_by_day`: no day in two groups, every row once. `choose_threshold`: same answer as trying every threshold
- [ ] `schedule()` works when `ctx.risk` returns `None`
- [ ] `monitor()`: quiet on the normal week, alarm on the drift week
- [ ] The test from task 5

### 5. Bug hunt
`teachers/stage3/faulty_model.py`; work on a copy. The report has at most 1 page.
- [ ] Run its own validation and the grader, write down both results
- [ ] Explain the cause. First reading of the code: the feature `pickup_delay_s` uses `picked_s`, which is known only **after** the order is picked up (leakage). In the grader that column is
      missing, so the feature is always 0. To confirm with runs
- [ ] Explain why its validation did not see it: it splits by day correctly, but its test rows still contain `picked_s`
- [ ] Fix it and show the real quality after the fix
- [ ] Short automatic test that would have caught it
- [ ] Report: `BUG_HUNT.md` in this folder, then PDF

### 6. Freeze the model and the scheduler
- [ ] Team decision. **Suggestion: keep both.** The predictions were made for this version, and 10 points depend on how close they are
- [ ] Known weak point: recall on the practice days is 81.6%, just above the required 80%. Below 80% the model part gives at most 14 of 30 points. On simulated 20-day
      periods the requirement held in about 93%
- [ ] If anything changes: run everything again and save the output in `measurements/`

### 7. Design document
PDF, up to 6 pages. It must show our own numbers, what did not work, and reasons; not the code line by line. Source: `DESIGN.md` in this folder.
- [ ] **Data:** 2-3 findings with a graph or table: late orders by rain, hour, zone, building; `actual_trip_s` against `map_trip_s`. **These numbers are not saved yet**
- [ ] **Validation and models:** how our split works, random split against split by day, one table on the same splits, which model and why. Be honest: on our campus the two splits give
      nearly the same numbers, and plain Naive Bayes was cheaper than our calibrated one in this table (0.558 against 0.597). Explain both
- [ ] **Threshold:** how it was chosen, what we expect on new days
- [ ] **System:** what the scheduler does with a risky order, what we tried, what worked and what not (planning risky orders first: +6%; the same average risk for every order helped about as much)
- [ ] **Monitor:** what it measures and what it cannot see (task 3)
- [ ] **Feedback loop:** our scheduler changes the order of the deliveries, so next month's data differs from the history. What this means for training again

### 8. Final zip
- [ ] `team09_c.py` and the router `team09.py`
- [ ] Design document (PDF), bug-hunt report (PDF), `tests_c.py`
- [ ] Unzip into a fresh copy of the lecturer's folder: the grader runs without errors, the tests pass
- [ ] `team09_c.py` reads no data file and contains no table copied from the data
- [ ] Hand in by **10.01.2027**

### 9. Defence
Everybody must know all of the code.
- [ ] Run a day with `--part system --show` and explain it in the replay
- [ ] A new week with a change: run `monitor()` and explain its answer
- [ ] Train again live and explain what changed
- [ ] `split_by_day` and `choose_threshold`: explain every line, and change them live (recall 85%, 10 groups)

### 10. Nice to have
- [ ] Look in the replay for late orders that were not flagged: a missing feature?
- [ ] Use our stage 2 scheduler instead of the baseline. Allowed, but the points count only the change with and without the model, and it would make the predictions wrong

## Rules to keep

- `train()` at most 60 s of computing time, otherwise 0 points for the model. Saved model files are not loaded.
- Only the feature columns in `predict_proba` and `monitor`.
- `split_by_day` and `choose_threshold` without library functions for splitting or choosing a threshold.
- Only numpy and scikit-learn; another library needs the lecturer's approval.
