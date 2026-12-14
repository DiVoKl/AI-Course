# Team 09 – part B test log

Every test: what we wanted to check, why it matters, the exact command (run from `stage2/our_stage2`), the result,
and what we changed because of it. Raw outputs are in `measurements/` (folder given per test).
"Baseline" = the official `baseline_b.py` with our router; "best known" = `reference_b.json`.

## A. Tools we wrote for testing (test code, not part of the submission)

| tool | what it does |
|---|---|
| `tools/diag_day.py` | rebuilds a static day exactly like the grader, runs our `schedule()`, compares our fast estimate with the simulator order by order, splits the work into driving / charging / service |
| `tools/event_test.py` | runs a day like the grader (30 s / 5 s CPU limits) but injects events the grader never generates (unknown kind, fake `robot_stranded`, `world_change`: charger removed, road removed, charging twice as slow, battery cut to 70%) and checks the result with the official `validate_b.check` |
| `tools/tune_dynamic.py` | runs one setting of a constant of `team09_b.py` on 13 days (public 1-5, 1009, hidden 1-5, 77, 78), static or dynamic, in parallel, against the baseline |
| `my_oracle_b.py` | exact oracle for tiny days (every split x every order, template charging rule) |

## B. Tests and findings

### B1. Router errors (before part B work started)
- **Why:** a router ERROR makes the robot's leg fail; everything else is unreliable on top of it.
- **Found:** our part A router returned `[]` for "no route" (part A forbade `None`). Part B counts `[]` as an invalid
  plan: 215-295 router ERRORS per day. **Changed:** `team09.py` returns `None` for an unreachable goal. Since then
  0 ERRORS on every day we ran (all grader outputs below).

### B2. Measure the starting version ("v2") – `measurements/v2/`
- `python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3 --runs 3`
- `python ../teachers_stage2/grader_b.py team09_b.py --size hidden --mode static --seeds 1 2 3 4 5 77 78`
- **Result:** static days at 96-101% of the way (public), 62-110% (hidden; 101% together). Dynamic day 1 6% WORSE
  than the baseline. 0 stranded / missed / warnings / ERRORS. schedule() 11.5 s (public), 25 s (hidden).
- **Found:** on public days the search is deterministic (repeat of day 1 gave the same 2,432.15); on hidden days it
  stops on the CPU clock (25 s guard), so results depend on the machine (same seed: 2,579 on our machine, 1,907 on
  Dmitry's faster one).

### B3. Why hidden day 3 static reached only 62% – `measurements/diag/`
- `python tools/diag_day.py --size hidden --seed 3 --rng 3000 3001 3002` and `--budget 3`
- **Result:** other seeds give 1,882 / 1,890 (best known 1,869), so the day is not hard. On the bad seed 3 of 4
  restarts found plans our estimate rated ~1,900 that really cost 2,711-3,273: the estimate ignores **charger
  queues**. The final `ctx.simulate` choice rescued it only among 5 candidates.
- **Changed:** nothing yet (documented; the cross-exchange move later made hidden 3 static less sensitive – B9).

### B4. Reliability of replan() under the grader's events – `measurements/step4/`
- `python ../teachers_stage2/grader_b.py team09_b.py --size hidden --mode dynamic --seeds 1 2 3 4 5 77 78`
- `python ../teachers_stage2/grader_b.py team09_b.py --mode dynamic --seeds 4 5 1009`
- `python ../teachers_stage2/break_it_b.py team09_b.py --tries 30`
- **Result:** 13 dynamic days: 0 stranded / 0 missed / 0 warnings, longest replan 1.75 s. break_it: no failure in 30.

### B5. Events the grader does not generate – `measurements/step4/`
- `python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios all --baseline`
- **Result:** unknown event kind, fake robot_stranded, road removed, slower charging: no crash, no stranding.
  **Charger removed: robot stranded on days 1 and 2** – it was driving to that charger with just enough battery,
  and replan() cannot change a robot's current task. Battery cut to 70%: missed orders, but they became physically
  impossible (pickup too far from every charger with the smaller battery; `small_battery_missed_check.txt`).
- **Changed:** `CHARGER_MARGIN` (B7).

### B6. Why dynamic day 1 was worse than the baseline – `measurements/step4/day1_dynamic_ours_vs_baseline.txt`
- **Found:** robot 0 starts at the pickup of order 9 (release t=4,080) and waits there from t=0, locked into that
  task, while orders 5 and 7 needed it (~4,000 lateness). Waiting is free on paper (static view).
- **Changed:** `WAIT_PENALTY = 0.1` on dynamic days. `python tools/tune_dynamic.py --name WAIT_PENALTY --values 0 0.05 0.1 0.2 0.5`
  (+ `--rng-offsets 1 2` for 0.1 / 0.3 / 0.5): 13 dynamic days 294,881 → ~203,000, no day worse than the baseline.

### B7. Charger margin – `measurements/step4/`
- `python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios no_charger --set CHARGER_MARGIN=True`
- **Result:** strandings removed on days 1 and 2 (cost 20,244 → 11,158 and 25,487 → 8,287); day 3 still strands
  (isolated charger 15, needs two planned stops – accepted limit).
- Cost on normal days: `python tools/tune_dynamic.py --name CHARGER_MARGIN --values 0 1 --mode dynamic` / `--mode static`:
  dynamic +1.9%, static -1.3% (noise). **Kept.**

### B8. Oracle on tiny days – `measurements/step5/`
- `python ../teachers_stage2/grader_b.py team09_b.py --tiny --seeds 1 2 3 4 5 6 7 8 9 10 --oracle my_oracle_b.py`
- **Result:** with the oracle's charging rule (margin off) we equal the oracle on 9/10 days. With the margin we beat
  it on day 1 (other charging choices, 37 s less work) and lose 2.8-7.4% on 4 days (+1.7% in total).
- **Found:** day 5 (margin off, x1.034) is a search failure: the plan with the two robots' lists swapped is better
  by our own exact estimate, but single-order moves cannot reach it.
- **Changed:** cross-exchange move (B9).

### B9. Cross-exchange move – `measurements/step5/cross_*.txt`
- tiny day 5: 378.80 → 366.30 (= oracle) with margin off, 366.90 → 366.30 with margin on.
- `python tools/tune_dynamic.py --name CROSS_P --values 0 0.1 --mode static [--rng-offsets 1]` and
  `--mode dynamic [--rng-offsets 1 2]`:

  | 13 days, total | CROSS_P = 0 | CROSS_P = 0.1 |
  |---|---|---|
  | static, rng run 0 | 70,277 | 67,066 (-4.6%) |
  | static, rng run 1 | 72,251 | 67,818 (-6.1%) |
  | dynamic, rng run 0 | 205,819 | 235,489 (+14%) |
  | dynamic, rng runs 1-2 (mean) | 212,367 | 220,229 (+3.7%) |

- **Changed:** `CROSS_P = 0.1` on static days only (like WAIT_PENALTY on dynamic days only). We have no proven
  explanation for the dynamic loss; the decision is from the measurements. Grader check
  (`measurements/step5/final_public.txt`): static 1,746 / 2,686 / 962 (101% of the way), dynamic unchanged.
- **Noted:** hidden day 3 dynamic is fragile with any setting (rng runs 1-2 average 12,472 vs baseline 11,053).

### B10. Spread over 5 runs (final version) – `measurements/step6/runs5.txt`
- **Why:** the grader runs each hidden day once; we need to know how much one run can differ from another.
- `python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3 --runs 5`

| day | mean | min | max | stdev | baseline |
|---|---|---|---|---|---|
| 1 static | 1,775 | 1,746 | 1,889 | 64 | 4,687 |
| 2 static | 2,686 | 2,686 | 2,686 | 0 | 8,558 |
| 3 static | 962 | 962 | 962 | 0 | 2,645 |
| 1 dynamic | 7,946 | 6,664 | 9,115 | 889 | 13,200 |
| 2 dynamic | 10,905 | 7,815 | 13,857 | 2,990 | 33,247 |
| 3 dynamic | 5,331 | 5,331 | 5,331 | 0 | 55,308 |

- **Result:** 0 stranded / missed / warnings in all 30 runs, longest replan 0.91 s. Static days are stable; dynamic
  days can vary by a factor ~1.8 between runs, but every run is far below the baseline.

### B11. Stress tests (`--params`) – `measurements/step6/stress_*.txt`
- **Why:** the hidden days may be harder than the public ones; we want to know what breaks first.
- Command (for every row; the baseline with the same params via `grader_b.py ../teachers_stage2/baseline_b.py --router team09.py ...`):
  `python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3 --params '<params>'`

| test | params | days ours < baseline | ours vs baseline (static / dynamic, days 1-3) | problems |
|---|---|---|---|---|
| low battery | `{"campus": {"cap": 30}}` | 5/6 | -12% -33% -8% / -88% -84% +1% | none |
| few chargers | `{"campus": {"charger_frac": 0.05}}` | 5/6 | -10% -47% -38% / -68% -76% **+26%** | none |
| busy chargers | `{"robots": 6, "campus": {"charger_frac": 0.05}}` | 6/6 | -20% -6% -8% / -1% -47% -38% | none |
| tight deadlines | `{"tightness": 0.4}` | 6/6 | -43% -43% -55% / -63% -47% -60% | none |
| 35 orders + 3 breakdowns | `{"orders": 35, "downs": 3}` | 6/6 | -68% -59% -79% / -50% -59% -60% | none |

- **Result:** 30 days, 0 stranded / 0 missed / 0 warnings / 0 router ERRORS; longest replan 2.14 s (35 orders);
  schedule() 25.1 s on the 35-order days (the CPU guard, as on hidden days).
- **Found (few chargers, day 3 dynamic, +26%, the same on 3 runs – `few_chargers_day3_runs3.txt`,
  `few_chargers_day3_diag.txt`):** final 3,147; WAIT_PENALTY = 0 → 2,088; CHARGER_MARGIN off → 1,150; baseline 2,491.
  With only 3 chargers the nearest *other* charger is far, so the margin makes robots carry big reserves and drive
  extra charging trips (~2,900 s more work), and together with the waiting penalty it is worse than either alone.
- **Decision (team):** keep the margin. On the 26 normal days of step 4 (12% / 8% chargers, like the grading days)
  it was cost-neutral; the loss appears only with very few chargers (5%), as on the tiny days (B8).

### B12. break_it_b against the final version – `measurements/step6/break_it_*.txt`
- **Why:** random harsh days (2-6 robots, 10-35 orders, tight deadlines, 0-3 breakdowns, small batteries, few
  chargers, one-way roads) – what another team will try against us.
- `python ../teachers_stage2/break_it_b.py team09_b.py --tries 60 --start-seed 8000`
- `python ../teachers_stage2/break_it_b.py team09_b.py --tries 10 --start-seed 9000 --params '{"campus": {"cap": 30, "charger_frac": 0.05}, "robots": 6, "tightness": 0.4}'`
- **Result:** tries 0-50: all ok. **Try 51 hung `break_it_b.py` for 20 minutes** – not in our code: with battery 40,
  5% chargers and one-way roads (seed 8051) only 6 buildings are "serviceable" and no two are 200 m apart, so
  `fleet.make_day` (course file) loops forever looking for an order pair. Found by: the output file stopped growing,
  only the break_it main process was busy (no grader worker), and `fleet.serviceable()` on that campus returned
  6 buildings / 0 pairs >= 200 m (`break_safe_60_from51.txt`).
- **Changed:** wrote `tools/break_safe.py` = break_it_b with the same random settings and checks, but each day is
  generated first in a separate process with a 20 s limit (days the generator cannot make are reported, not run).
  `python tools/break_safe.py team09_b.py --tries 60 --start-seed 8000 --from-try 51` and the combined attack
  `python tools/break_safe.py team09_b.py --tries 10 --start-seed 9000 --params '{"campus": {"cap": 30, "charger_frac": 0.05}, "robots": 6, "tightness": 0.4}'`
- **Result:** random: 59/60 ok, 1 not a valid day. Combined: 8/10 ok, 2 not valid days – a second generator problem:
  with 6 robots and very few serviceable buildings `fleet.make_day` crashes (`ValueError: min() iterable argument is
  empty` while placing robots). **67 valid harsh days, 0 failures** (no crash, no stranding, no missed order, no rule
  violation, longest replan 2.98 s). Worth telling the lecturer: other teams' break_it runs can hang the same way.
