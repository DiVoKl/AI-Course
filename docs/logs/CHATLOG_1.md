# Team 09 – part B test log

Every test: what we wanted to check, why it matters, the exact command (run from `project/stage2/our_stage2`), the result,
and what we changed because of it. Raw outputs are in `measurements/` (folder given per test).
"Baseline" = the official `baseline_b.py` with our router; "best known" = `reference_b.json`.

**Archived on 16.12.** New results go into [`LOG_B.md`](LOG_B.md). `stage2/check/` is now
`project/stage2/backups/`.

**Moved on 16.12** (the old paths below are kept as they were; every old file is in git, commit be728b7):
`check/previous_official_15_12/` -> `check/base/`, `check/candidate_b12_b6/` -> `check/b12_b6/`. Removed: `check/a6/` (0.05 is
the same code as `check/base/`) and `check/upgrade/team09_b_v3b.py` (its change is in all versions).
Later on 16.12 `rejected/`, the raw results in `check/` and the `.json` files in `measurements/` were removed too (in git,
commit d063e0c; list in `LOG_B.md`, section 10).

## A. Tools we wrote for testing (test code, not part of the submission)

| tool | what it does |
|---|---|
| `tools/diag_day.py` | rebuilds a static day exactly like the grader, runs our `schedule()`, compares our fast estimate with the simulator order by order, splits the work into driving / charging / service |
| `tools/event_test.py` | runs a day like the grader (30 s / 5 s CPU limits) but injects events the grader never generates (unknown kind, fake `robot_stranded`, `world_change`: charger removed, road removed, charging twice as slow, battery cut to 70%) and checks the result with the official `validate_b.check` |
| `tools/tune_dynamic.py` | runs one setting of a constant of `team09_b.py` on 13 days (public 1-5, 1009, hidden 1-5, 77, 78), static or dynamic, in parallel, against the baseline |
| `my_oracle_b.py` | exact oracle for tiny days (every split x every order, template charging rule) |
| `../bench/bench.py` | test bench (14.12): runs any version through the grader on seeds 8001-8100 (public or hidden size, static/dynamic, repeats), stores every run, order and replan in `../bench/results.db`, reuses the baseline's results unless a course file or our router changes, and reports wins/ties/losses with a noise verdict (`py bench.py report <tag> --vs <tag>`) |

## B. Tests and findings

### B1. Router errors (before part B work started)
- **Why:** a router ERROR makes the robot's leg fail; everything else is unreliable on top of it.
- **Found:** our part A router returned `[]` for "no route" (part A forbade `None`). Part B counts `[]` as an invalid
  plan: 215-295 router ERRORS per day. **Changed:** `team09.py` returns `None` for an unreachable goal. Since then
  0 ERRORS on every day we ran (all grader outputs below).

### B2. Measure the starting version ("v2") – `measurements/v2/`
- `python ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3 --runs 3`
- `python ../../../teachers/stage2/grader_b.py team09_b.py --size hidden --mode static --seeds 1 2 3 4 5 77 78`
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
- `python ../../../teachers/stage2/grader_b.py team09_b.py --size hidden --mode dynamic --seeds 1 2 3 4 5 77 78`
- `python ../../../teachers/stage2/grader_b.py team09_b.py --mode dynamic --seeds 4 5 1009`
- `python ../../../teachers/stage2/break_it_b.py team09_b.py --tries 30`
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
- `python ../../../teachers/stage2/grader_b.py team09_b.py --tiny --seeds 1 2 3 4 5 6 7 8 9 10 --oracle my_oracle_b.py`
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
- `python ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3 --runs 5`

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
- Command (for every row; the baseline with the same params via `grader_b.py ../../../teachers/stage2/baseline_b.py --router team09.py ...`):
  `python ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3 --params '<params>'`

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
- `python ../../../teachers/stage2/break_it_b.py team09_b.py --tries 60 --start-seed 8000`
- `python ../../../teachers/stage2/break_it_b.py team09_b.py --tries 10 --start-seed 9000 --params '{"campus": {"cap": 30, "charger_frac": 0.05}, "robots": 6, "tightness": 0.4}'`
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

### B13. New course files (14.12) – now in `teachers/stage2/`
- **What changed:** `fleet.py`, `grader_b.py`, `break_it_b.py` replaced by the lecturer's new versions. `fleet.make_day`
  now raises `DayError` for a campus/settings combination it cannot make (fewer reachable buildings than robots, or no
  pair >= 200 m) instead of looping forever; the grader and break_it skip those days. This is exactly the hang we
  found in B12 (seed 8051): break_it try 51 is now reported as skipped.

### B14. 100 public days, ours vs the baseline – `stage2/check/compare_8001_8100/`
- **Why:** 3-13 days are few; 100 days show the rare bad cases.
- Seeds 8001-8100, static and dynamic, both solutions with our router (400 runs, 0 errors of any kind).
- **Result:** static 283,038 vs 786,467 (-64%), dynamic 1,150,711 vs 2,835,651 (-59%). Tie = within 10%:
  static 87 better / 11 ties / **2 worse** (8049 +18%, 8061 +66%); dynamic 88 / 6 / **6 worse**.
- **Found (dynamic losses, per order, `stage2/check/diag_dynamic/`):** the whole gap is lateness (work within 5%):
  65% from orders that arrived during the day, 35% from orders known at the start that were planned right at their
  deadline and then hit by a robot breakdown (8082, priority order 5: 4,992 s late vs 0). All of it is on normal
  orders (31,736 vs 16,853 weighted lateness); on priority orders we are better than the baseline.

### B15. Final choice with and without the charger margin, static days – `stage2/check/upgrade/`
- **Why:** on 8049 and 8061 the plain greedy plan (no margin) beat us; it was never one of our candidates.
- **Changed:** every candidate is also decoded without the margin, plus a greedy plan without it; `ctx.simulate` picks.
- **Result (100 days):** static 283,038 -> 274,611 (-3.0%), losses to the baseline 2 -> 0; public 1-3:
  1,746 / 2,686 / 962 -> 1,652 / 2,489 / 962 (contract share 101% -> 104%). A version that also dropped the
  waiting penalty in the final choice made dynamic days swing both ways and was rejected (`stage2/rejected/`).

### B16. Test bench and noise – `project/stage2/bench/`
- **Why:** dynamic days react strongly to small changes (8059: 2,326 -> 8,209 from one different choice); one run
  cannot tell a better version from luck.
- `py bench.py run team09_b.py --tag current --repeat 2` / `py bench.py report current --vs <tag>`
- **Result:** the same code twice on 100 dynamic days: totals 1,157,168 and 1,148,144 (0.4%); most days identical,
  a few swing a lot (8045: 1,004 / 6,870 – the search stops on the CPU clock). Rule since then: judge a change on the
  100-day total (difference must exceed the noise band), the number of losses and the worst days, never on one day.

### B17. A1 – final choice scored against made-up future orders (REJECTED) – `stage2/rejected/a1_future_orders/`
- **Idea:** 65% of the dynamic gap comes from orders not yet known. In the final choice, add to each candidate the
  extra cost of serving a few made-up future orders (buildings, slack and weights drawn from the day's own known
  orders, arrival rate from the orders seen so far), inserted at their cheapest place.
- **A1 (4 scenarios):** dynamic +2.0% vs the solution, 3 replans over the 5 s limit (old plan kept: 8064 1,313 ->
  11,508). Why: (1) the time check was only between candidates; (2) 4 scenarios are noisy, and the "future gain" was
  often larger than the real difference (8043 1,512 -> 6,880); (3) one made-up order that fits nowhere counted as a
  missed order (7,200 x weight) and decided the choice alone.
- **A1 fixed:** hard time stop inside the scoring; up to 40 scenarios while time allows; switch only if the mean gain
  is more than 2 standard errors; scenarios with an unfittable made-up order are dropped for everyone; made-up orders
  use real pickup -> dropoff pairs. **Result:** +0.2% (no gain), 0 time failures, 20 days better / 23 worse.
- **A1 as the judge for A4 (B18):** -4.3% vs the solution but +2.6% worse than A4 alone.
- **Why it cannot work like this:** the made-up futures can only be scored with our fast estimate (the simulator
  cannot run made-up orders); the estimate ignores charger queues and cannot know where real orders will come from,
  so the judge is calm but not predictive. **Kept for later:** it would need a better model of the future (e.g. the
  real arrival pattern of grading days) or a simulator that accepts extra orders.

### B18. A4 – the same final choice on dynamic days (ADOPTED) – `stage2/rejected/a4_judges_and_spike_rules/`
- **Changed:** the with/without-margin final choice of B15 is used on dynamic days too (one condition removed).
- **Result (2 x 100 dynamic days):** 1,152,656 -> 1,094,976 (**-5.0%**, noise band +-1% -> a real difference);
  losses to the baseline 8 -> 4; replan max 3.1 s; 0 errors. Hidden size, 10 days: static -9.0%, dynamic -4.7% vs
  the version before the static change; better than the baseline on 10/10 days in both modes.
- **Known cost:** 4 days more than 2x worse than before (8031 x2.8, 8054 x2.7, 8059, 8030), all still better than
  the baseline. Diagnosis (debug run): not low batteries (robots end with the same or more battery); many switches
  are near-ties early in the day that change the rest of the day.
- **Rules tried against those days (rejected):** R1 no switch in schedule() at the start of the day: -4.2% (+2.6%
  vs A4 alone, removed 1 of 4 bad days, lost 8045 / 8051 / 8064); R2 switch only if the gain is at least one service
  time of lateness: worse than before A4 on the 12 test days; R1+R2: worse still.

### B19. Final checks of the submitted version (14.12) – `stage2/check/contract/`
- `python ../../../teachers/stage2/grader_b.py team09_b.py --size hidden --mode static --seeds 1 2 3 4 5 77 78`
- **Contract (each day run alone):** 98% together (95 / 107 / 100 / 96 / 98 / 103 / 79%); with two graders running
  at the same time 81% – the hidden-size search stops on the CPU clock (25 s), as in B2 and step 8. Promise 50%: met.
- `python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios no_charger`: days 1-2 no stranding, day 3
  stranded at the isolated charger 15 – the same as with the margin alone (B7), so the final choice without the
  margin did not weaken the protection in this test.

### B20. WAIT_PENALTY re-tuned on 100 days (ADOPTED: 0.1 -> 0.05) – `stage2/check/a6/`
- **Why:** the waiting penalty was tuned on 13 days (B6); the bench now allows 100 days with a noise verdict.
- `py bench.py run ../check/a6/team09_b_wp005.py --tag a6_wp005 --repeat 2` (and wp000 / wp020 / wp030, 1 run each)
- **Result (100 dynamic days, vs 0.1 = 1,091,313 in the same kind of run):** 0 -> 1,699,103 (+56%, 15 losses to the
  baseline); 0.05 -> 1,064,566 (-2.5%); 0.2 -> 1,076,606 (-1.4%); 0.3 -> 1,089,053 (-0.2%). Second run of 0.05:
  mean 1,063,649 vs 1,094,976 (both 2 runs) = **-2.9%, noise band +-0.7% -> real**; losses to the baseline 4 = 4
  (8082, 8038, 8036, 8009 instead of 8048, 8036, 8038, 8016); late orders 7.2 -> 6.9 per day. Big swings on single
  days both ways (8048 -76%, 8022 +809%), as with A4.
- **Hidden size (10 days 8001-8010, 1 run):** 221,011 vs 216,261 (+2.2%), 5 days better / 5 worse, 10/10 better than
  the baseline – not conclusive (single days swing +-40%); to be re-checked on more hidden-size days.
- **Decision (team):** adopt 0.05 – a real gain on 2 x 100 public days for a one-number change.
- **Hidden size, 30 days 8001-8030 (1 run each):** 0.05 -> 758,246 vs 0.1 -> 768,812 (-1.4%); 10 days better / 10 the
  same / 10 worse; resampling the days: -8.4% .. +6.8% (90%) -> no sign that 0.05 is worse on grading-size days (the
  +2.2% on 10 days above was noise: the same 10 days gave -4.6% in this run). replan() max 3.1 s for both. Kept 0.05.

### B21. More replan() search (REJECTED) – `stage2/rejected/a6_tuning/`
- **Why:** replan() used at most 3.2 s of its 5 s; more search per event might plan new orders better.
- `py bench.py run ../check/a6/team09_b_rp2250.py --tag a6_rp2250` (and rp3000), 100 dynamic days each
- **Result:** REPLAN_ITERS_PER_ORDER 1,500 -> 2,250: 1,072,595 (+0.8% vs the solution); -> 3,000: 1,064,753 (+0.1%);
  the solution itself moves 0.2% between two runs. Losses to the baseline 4 in all three. replan() max stays 3.1 s.
- **Found:** on the hard events the time guard (stop with 2 s left) ends the search before the step count; on the easy
  ones 1,500 steps already find the same plan. More steps change nothing. **Kept 1,500.**

### B22. A2 – spare time before deadlines (REJECTED) – `stage2/rejected/a2_spare_time/`
- **Idea:** 35% of the dynamic lateness is on orders known at the start whose tight plan was broken by a breakdown.
  On dynamic days, plan as if each deadline were earlier by SPARE_SHARE x (deadline - release) of that order, in the
  search and in the final choice (simulated cost + the same rule on the simulated delivery times).
- **Result (100 dynamic days, 1 run each, vs the solution's mean of 2 runs 1,063,649):** 0.1 -> 1,053,224 (-1.0%,
  6 losses to the baseline instead of 4-5); 0.2 -> +4.7%; 0.3 -> +6.4%. Lateness of orders known at the start fell
  (321,927 -> 287,984 at 0.3) but lateness of orders arriving later rose more (619,367 -> 718,552): robots busy
  finishing known orders early are not free for new ones. **Kept the solution without spare time.**
- **Why 0.3 is bad (analysis):** (1) racing the earlier "fake" deadlines, the search books the robots back-to-back on
  the known orders, so when a new order arrives every robot is inside a task replan() cannot change, and the new
  order waits (+16% lateness on late arrivals, which are 65% of all lateness); (2) the buffer is a share of each
  order's own window, so relaxed orders get the biggest buffer (2,700 s window -> 810 s, 900 s window -> 270 s) and
  are served before tight ones - the urgency order is distorted; (3) the final choice uses the same rule, so it also
  prefers plans that look good against the fake deadlines even when their real simulated cost is higher; (4) the only
  upside is fewer extreme days (losses to the baseline 5 -> 3), but the average day gets worse (34 better / 46 worse).

### B23. A3 – fairness: long delays cost more than linearly (REJECTED) – `stage2/rejected/a3_fairness/`
- **Idea:** normal orders carry 75% of the dynamic lateness and some were pushed back at every replan until hours
  late. On dynamic days, count lateness as late x (1 + k x late / window), window = the order's deadline - release,
  in the search and in the final choice, so one very late order costs more than spreading the delay.
- **Result (100 dynamic days, 1 run each, vs the solution's mean of 2 runs 1,063,649):** k = 1 -> 1,148,881 (+8.0%,
  6 losses to the baseline); k = 1 on top of A2 (share 0.1) -> 1,141,754 (+7.3%, 7 losses).
- **Why:** (1) normal-order lateness went up (712,595 -> 739,241), not down; (2) priority orders paid most
  (228,699 -> 285,738, +25%): one long-late normal order can outweigh a slightly late priority order although the
  real cost weighs priority x3; (3) the final choice adds a penalty the grader does not have, so it often picks a plan
  that is dearer in real cost; (4) A2 and A3 together add their weaknesses. k = 0.5 / 2 not run (expected 0..+8%).
- **End of the A plan:** adopted A4 (-5.0%) and WAIT_PENALTY 0.05 (-2.9%); rejected A1, A2, A3, the spike rules and
  more replan() steps; A5 (moving idle robots ahead) was not built, it depended on A1's model of future orders.

### B24. Official results files regenerated with the final code (15.12) – `our_stage2/results_*.json`, `replay_*.html`
- **Why:** the grader keeps `results_<file>.json` for grading; ours were from the 12.12 code.
- `python ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3 --predictions predictions_b.json --show --no-open`
  (-> `results_team09_b.json`, copied to `results_team09_b_public.json`, and the 6 replays):
  static 1,652 / 2,489 / 962, dynamic 7,995 / 9,808 / 5,922; predictions: see `PREDICTIONS_ANALYSIS.md` (update).
- `--size hidden --mode dynamic --seeds 1 2 3`: 11,794 / 42,925 / 6,870 (baseline 41,690 / 86,232 / 11,053).
- `--size hidden --mode static --seeds 1 2 3 4` and `--seeds 5 77 78` (one after the other, merged into
  `results_team09_b_hidden_static.json`): contract share **104%** together (93 / 109 / 69 / 96 / 96 / 132 / 97%).
- `--seeds 1009`: static 707.5 (= best known), dynamic 2,577 (baseline 39,070).
- `--tiny --seeds 1 2 3 4 5 --oracle my_oracle_b.py`: 351.80 / 256.75 / 345.45 / **360.70** / 366.30; tiny day 4
  improved from 387.25 to the oracle's 360.70 (the oracle uses the template charging rule = no margin, which the final
  choice now also tries); day 1 still beats the oracle by 1.85, as explained in `measurements/step5/STEP5_NOTES.md`.
- `results_baseline_public.json` (template baseline) not re-run: not our code.

### B25. Measuring where the next upgrade can pay (plans B1-B14, 15.12) – `stage2/check/calc/`
- **Plan B3 (REJECTED, `stage2/rejected/b3_more_start_search/`):** 3x the schedule() search at the start of dynamic
  days: 1,067,020 vs 1,063,649 on 100 dynamic days (+0.3%), losses to the baseline 4. The first plan is replanned at
  the first event, so a better start plan does not last.
- **Idle robots when an order arrives** (`b2_measure.py`, 12 dynamic days, 105 orders known only during the day): in
  89% of the cases NO robot was idle at that moment, and those cases carry 100% of the lateness of such orders (wait
  until pickup 1,737 s vs 946 s when a robot was idle). The 43% idle robot time is mostly late in the day, after the
  last orders (releases end at 60% of the day). Plan B2 (positioning idle robots) therefore has almost nothing to work
  with: dynamic gains must come from doing the work faster (charging, search), not from where idle robots wait.
- **More search time on hidden static days** (`tools/diag_day.py --budget 2`): hidden day 3: 2,413 -> 1,892 (-22%),
  hidden day 78: 4,942 -> 4,621 (-6.5%). The search is short of time on the grading-size days; the router takes about
  half of schedule() (`b1_measure.py`: 10.6 s of 20 s on hidden day 3). Reusing a route computed at a higher battery
  when it fits would save 36% of the route computations; full-battery reuse alone only 10%.
- **Charging** (`b5_measure.py`, public days 1-3): 41,790 s of charging, of which only 6% is unused at the end of the
  day - partial charging can only help through timing.

### B26. Plan B12 – faster router (tested, decision pending) and B12 + A2 (REJECTED) – `stage2/rejected/b12_alone/`
- **Change (test copy):** the part B router keeps the campus map across route requests (read and compared on every
  request, so a changed campus is detected) and uses the exact "relaxed" A* guess (fastest time / least energy /
  time + charging to the goal) once per (campus, goal); the scheduler reuses a route computed with a higher battery
  when it has no charging stop and its energy fits (exact). `check/b12/router_check.py`: 2,500 random routes on 5
  campuses -> identical travel times and no-route answers, 0 router errors, 4.2x faster.
- **Result vs the solution:** hidden static 10 days (4 at once) -34.5%, 0 days worse; contract days each alone 102%
  (solution 104%), weakest day 83% (solution 69%); hidden dynamic -0.4%; public static -0.3%; public dynamic +1.4%
  (2 runs, identical: 1,078,718 / 1,079,245), losses to the baseline 6 instead of 4.
- **B12 + A2 (spare share 0.3) – REJECTED (`stage2/rejected/b12_with_a2/`):** public dynamic +9.9%, hidden dynamic
  +8.3%, 7 losses to the baseline: lateness of orders arriving later rose to 732,172 (solution 628,604).

### B27. Plan B14 – ruin-and-recreate move (REJECTED) – `stage2/rejected/b14_ruin_recreate/`
- **Change:** in 1% of the annealing iterations, remove a random order and its nearest orders by pickup (2-5 in all)
  from every robot and re-insert them one by one at their cheapest place; accepted with the annealing rule.
- **Result (vs the solution; same days, 4 days at a time):** hidden static 10 days +3.5% (B12 + B14: -28.9%, B12
  alone -34.5%); hidden dynamic -5.1% (B12 + B14: +2.0%); public static -0.2% (+0.6%); public dynamic 100 days +3.0%
  (+4.0%), 24 days worse / 16 better. No errors or time failures.
- **Why:** one move costs about 40 normal moves, so on the time-limited hidden static days the search makes fewer
  moves; the hidden-dynamic gain (10 days, 1 run) did not hold on 100 public dynamic days.

### B28. Plan B6 – availability cost, on the solution and on B12 – `stage2/check/candidate_b12_b6/`, `stage2/rejected/b6_availability/`
- **Idea:** a robot kept busy for D more seconds while new orders can still arrive misses them with probability
  1 - exp(-lam x D); such an order costs about 680 (measured: weighted lateness of orders that arrived while no robot
  was free). Per robot: p x 680 x (1 - exp(-lam x D)), D counted only until the last release seen, lam = orders known
  at the start / release window. Dynamic days only, in the search (per-robot term in the estimate) and in the final
  choice.
- **Result, public dynamic 100 days vs the solution (1,063,649):** on the solution p = 50 / 100 / 200%: +0.4% / +1.6% /
  +1.5%; on B12 (+1.4% alone): +1.1% / **-1.9%** / -1.0%. B12 + B6 100%, second run identical (1,043,390 /
  1,043,038): -1.9%, 3 losses to the baseline (solution 4, B12 6).
- **Hidden dynamic 30 days (8001-8030) vs the solution (758,246):** B12 -5.1% (90% range -11.6% .. +2.0%), B12 + B6
  100% -0.9% (-8.4% .. +7.5%); the first 10 days alone had shown +6.2% for B12 + B6.
- **Against the baseline (all days):** B12 + B6 100% public static -65.2%, public dynamic -63.2%, hidden static (10
  days, 4 at once) -65.7%, hidden dynamic (30 days) -61.3%; solution -65.1% / -62.5% / -47.6% / -60.9%.
- **Kept as a candidate (not adopted yet):** `stage2/check/candidate_b12_b6/` (team09_b.py + team09.py). Rejected: B6
  on the solution and B6 50% / 200% on B12. Dropped from the plan: B13 (B12's router already keeps the map).

### B29. Plan B12 alone – scrapped as a stand-alone option (15.12) – `stage2/rejected/b12_alone/`
- B12 alone and the candidate B12 + B6 have the same static results; on public dynamic days B12 alone is +1.4% with 6
  losses to the baseline, the candidate -1.9% with 3. The router and route reuse stay in the candidate
  (`stage2/check/candidate_b12_b6/`). Remaining choice: the candidate or the current solution.

### B30. Final check on a quiet machine and adoption of B12 + B6 (15.12)
- **Bench reset:** the old database (33 versions, 4,678 runs) is summarized in [`docs/logs/SUMMARY_before_reset.md`](SUMMARY_before_reset.md)
  and was erased. New runs: one day at a time (`--jobs 1`), 1 run per day, lecturer / solution / candidate, on public
  days 1-3 and 8001-8100 and hidden-size days 1-5, 77, 78, 8001-8010, static and dynamic (240 runs per version).
- **Result (lower is better; W/T/L vs the lecturer, +-10%):**

| days | lecturer | solution | candidate B12 + B6 | candidate vs solution |
|---|---|---|---|---|
| public 8001-8100 static | 786,467 | 279,080 (88/12/0) | 274,903 (88/12/0) | -1.5% |
| public 8001-8100 dynamic | 2,835,651 | 1,091,611 (93/2/5) | 1,036,072 (90/7/3) | -5.1% (30 better / 37 tie / 33 worse) |
| public 1-3 static | 15,889 | 5,104 | 5,104 | 0% |
| public 1-3 dynamic | 101,755 | 24,135 | 32,469 | +34.5% (days 1 and 2) |
| hidden 17 days static | 294,308 | 113,660 (17/0/0) | 107,141 (17/0/0) | -5.7% |
| hidden 17 days dynamic | 1,019,444 | 391,685 (17/0/0) | 398,494 (17/0/0) | +1.7% |
| **all 240** | 5,053,514 | 1,905,275 (221/14/5) | 1,854,183 (218/19/3) | **-2.7%** |

- Largest single-day swings (public dynamic): 8004 -25,267 for the candidate; 8057 +9,663, 8059 +6,676. Without
  day 8004 the candidate is still -2.9% on public dynamic. Losses to the lecturer: solution 8009, 8030, 8036, 8038,
  8082; candidate 8016, 8036, 8080. No errors, no violations; longest schedule() 23.5 s, longest replan() 3.04 s.
- **Decision: ADOPTED** (team decision 15.12). `our_stage2/team09_b.py` and `our_stage2/team09.py` are now the
  candidate's files; the previous official files are kept in `stage2/check/previous_official_15_12/`.
- **Checks after the swap:** router vs the previous router, 2,500 random routes on 5 days: same time on every
  route, same no-route answers, 0 errors, x4.0 faster. Official grader runs (results files regenerated): public static
  1,652 / 2,489 / 962 (share 104%), public dynamic 11,816 / 15,649 / 5,004 (same as the bench, deterministic), hidden
  dynamic 1-3 18,597 / 51,028 / 8,529, hidden static 1-5, 77, 78 share 108% (95 / 103 / 91 / 100 / 108 / 143 / 107%),
  day 1009 707.5 / 2,577, tiny days 1-5 unchanged (= oracle; day 1 below the oracle as before). break_it_b 8 tries:
  no failure.
- **Known weak spot:** public dynamic days 1 and 2 (11,816 / 15,649; before 7,995 / 9,808). Day 1 is now only 10%
  below the baseline (13,200).

### B31. Plans B5 + B8 + B4 on B12 + B6, all 140 days, and adoption (16.12)
- **What:** partial charging (B5), charger queues in the estimate (B8), 3 `replan()` restarts instead of 2 (B4).
- **Days:** public 1-3 and 8001-8100, hidden-size 1-5, 77, 78 and 8001-8030, static and dynamic (280 runs per version), on
  another PC than B30. `base` = the version before B12 + B6.

| total cost (W/T/L, +-10%) | lecturer | `base` | B12 | B12 + B6 | + B5 + B8 + B4 |
|---|---|---|---|---|---|
| static, 140 days | 1,571,940 | 514,010 (128/12/0) | 514,924 (128/12/0) | 511,067 (128/12/0) | **482,511 (131/9/0)** |
| dynamic, 140 days | 5,279,482 | 1,974,221 (131/2/7) | 1,976,382 (128/6/6) | 1,990,946 (128/8/4) | 2,000,369 (**135/3/2**) |

- No errors; longest schedule() 25.2 s of 30 s, longest replan() 3.11 s of 5 s.
- **Decision: ADOPTED on static and dynamic days** (team, 16.12). Static is clearly cheaper (-5.6%); dynamic costs the same,
  with fewer losses. `our_stage2/team09_b.py` is the new version; the one before is `stage2/check/b12_b6/team09_b.py`.
- **After the swap:** public days 1-3 gave the tested costs, except static day 3 (940 instead of 926, timing).
- **Not done yet:** safety check with unexpected events, slow-machine check, new grader result files.
- Full tables, backups and the scrapped tests with their reasons: `LOG_B.md` 7.3-7.5.
