# Code review, 18.12.2026 (done; the proposals are applied in plan task 5, after the team approves them)

Nothing was changed. Every item below is a **proposal**: the team approves it first, and it is applied only after the other
tasks. Each code change is then proven like the 17.12 cleanup: the same robot moves on the same 52 runs, unless it says
"changes results".

## A. Checks that ran

| What | How | Result |
|---|---|---|
| 4 backups (`base`, `b12`, `b12_b6`, `b12_b6/..._static`) | lecturer's grader, public day 1, static and dynamic | all run, 0 errors |
| `router_check.py` | 2,500 random route requests, old router vs ours | same times, 0 mismatches, ours 3.7x faster |
| `diag_day.py` | public day 1 | runs |
| `event_test.py` | day 1, unknown event + fake stranded robot | no crash, nothing missed or stranded, checker ok |
| `break_safe.py` | 1 random try | ok |
| `tune_dynamic.py` | only checked that it loads (a real run is 13 days per value) | ok |

**Worth knowing:** on public day 1 static the backups cost 1,652 and our current version costs 1,978 (116% vs 103% of
the gap). On the 140 test days the current version is 5.6% better, so it is one bad day, not a bug. Day 1 is in the result
files the lecturer sees, so the design document should mention it.

## B. Proposed changes to the code

### B1. Important numbers as NAME = value at the top (no change in results)

| Now, hidden in the code | Proposed name | Value |
|---|---|---|
| `CONTRACT = {"improve": 0.9}` | `PROMISE` | 0.9 |
| start temperature `cur * 0.02` | `START_TEMP_SHARE` | 0.02 |
| end temperature `+ 1e-3` | `END_TEMP` | 0.001 |
| clock checked every `64` steps | `CLOCK_CHECK_EVERY` | 64 |
| move mix `0.45 / 0.75 / 0.87` | `MOVE_RELOCATE`, `MOVE_SWAP`, `MOVE_2OPT` (rest = or-opt) | 0.45, 0.30, 0.12 |
| or-opt block `(2, 3)` | `BLOCK_SIZES` | (2, 3) |
| final simulation stops at `0.5` s left | `FINAL_MIN_LEFT` | 0.5 |
| warm start stops at `REPLAN_MIN_LEFT + 1.0` | `WARM_START_MIN_LEFT` | 3.0 |

### B2. Repeated code to merge (no change in results)

1. `reserve()` and `reserve2()` both search "the cheapest charger from here": one helper, two short calls.
2. "Does this route have a charging stop?" is written twice: one small function `_has_charge_stop(leg)`.
3. Three functions walk the same order lists with `ev.best`: `decode_robot`, `plan_from_seqs`, `plan_wait`.
   `plan_wait` can go: the wait is already stored in each track's items. In `search` each candidate is then decoded once
   instead of twice.
4. The robots' start state is built twice (`_schedule` and `schedule`): one helper.
5. `_set_avail` sets four fields of the Evaluator from outside, and `_variants` copies them by hand: make it an
   Evaluator method and give the Evaluator a `copy(margin, eager)` method.
6. `estimate`: a 3-line loop that is one `sum(...)`.
7. `search`: `ctx.simulate(plan, state) if ... else ctx.simulate(plan)` written as one call.
8. `RobotTrack.items` is filled after the track is made: pass it in directly.

### B3. Faster, same results

1. `_warm_start` (replan): for every new order it decodes each robot's list again **from the start** for every insert
   position. Reusing the unchanged start of the list (as the annealing already does) cuts this from n x n to about n steps
   per robot. More time is then left for the search in the 5 s of `replan()`.
2. `anneal`: a new dict of all order lists is built at **every** step (line 527). Keep one dict and update it only when a
   move is accepted.
3. `search`: the "seen this plan already" keys are computed again for each of the 3 charging styles. Compute them once.

### B4. Readability (no change in results)

1. `ev.best()` returns a 5-item tuple read as `r[1]`, `r[2]`, `r[3]`, `r[4]` in 6 places: give the fields names
   (`tasks, after, score, wait, item`). A 10-item tuple (`item`) is also unpacked by position in `queue_cost`.
2. Rename `_robots_now(state)` to `_free_robots(state)`: now it has the same name as the variable `robots_now`.
3. `known_orders` uses `known_at == 0`, `_set_avail` uses `known_at <= 0`: use the same test in both.
4. Group the module-level memory (`_PREV`, `_REUSE`) at the top with one comment each.

### B5. Small risk to fix

`search()`: if less than 0.5 s is left when the final choice starts, no plan is simulated, `best` stays empty and the code
throws an error. `replan()` catches it and returns the **greedy** plan, so the whole search is thrown away. Fix: then return
the best plan by our estimate. Never seen in a test (the search stops at 2 s left), but cheap to close.

### B6. Changes results, needs a full test run first

1. Relocate and or-opt are the same move (relocate = a block of 1): one function. It draws random numbers in another order,
   so the plans change. Same quality expected, but it must be tested.
2. `diag_day.py` writes `6000` by hand instead of reading `SCHEDULE_ITERS_PER_ORDER`.

**Done 19.12** (no change in results): B1 all; B2.1, B2.2, B2.4, B2.5, B2.6, B2.7, B2.8; B4 all; a docstring for every
function; functions grouped by logic (settings, robots and orders, routes, one order, order lists, start plans, annealing,
final choice, schedule, replan). Checked: identical plans on 9 days without the clock; the grader gives the 18.12 costs on
public days 1-3. **Still open:** B2.3 (could change which plan wins on an impossible plan), B3, B5, B6.

**Size:** about 707 -> 640 lines. B3.1 is the only change that makes the program noticeably faster.

## C. The router `team09.py`

Short and clean (113 lines). One proposal: the comment at the top cites "TEST_LOG B30" and the stage 1 path; replace that
with one plain sentence. No repeated code and no unused code found.

**Done 19.12:** plain header, clear names, a docstring per function, comments on the A* steps. Checked: the same
plans on 4,200 requests (7 days), the same speed, and the grader gives the same costs and router counts on public day 1.

## D. Files and folders

| Item | Finding | Proposal |
|---|---|---|
| `project/stage2/backups/` | all 4 ran with 0 errors. `b12_b6/team09.py` is the same as our router | **done 18.12:** `base/` and `b12/` deleted (in git commit 92c1fea); `b12_b6/` kept |
| `docs/stage2/our_stage2/README.md` line 33 | says `b12_b6/` holds `team09_b_b5_b8_b4_b15.py`; it is in `stage2/experiments/b15/` | done: the file was removed on 27.12 (rejected) |
| `stage2/experiments/b16/` | rejected on 17.12, now saved in git | delete; the rejected list says where to find it |
| `SUMMARY_before_reset.md` | still correct: the only record of the 4,678 runs before 15.12 | **done 18.12:** moved to `docs/`, the links in the logs and the README point there |
| `measurements/` 5 loose files (`proto_*`, `baseline_*`) | raw runs behind the predictions of 05.12, but no document links to them | **done 18.12:** moved to `measurements/predictions_05_12/`, linked from `PREDICTIONS_NOTES.md` |
| `measurements/` folders | every folder is linked from the log or the notes | keep |
| `results/` | **done 18.12:** replaced with the run of the current version | `results_baseline_public.json` (lecturer's plan) can still go |

## E. What each function does *(updated 30.12 to the final version)*

### `team09.py` (router)

| Function | What it does |
|---|---|
| `_read_campus` | Reads all roads, compares them with the kept map, and rebuilds the map if the campus changed |
| `_energy_share` | Decides if low-energy routes are used on this map: only with a small battery or chargers close by |
| `_distance_to` | Dijkstra from the goal backwards: the least time or energy from every building to the goal |
| `_guess_tables` | The three backward tables for a goal (time, energy, time + charging), made once per goal |
| `solve` | A* over (building, battery): drive or charge one unit; returns the best list of actions, or None |
| `guess` inside `solve` | The A* guess: the lower bound on the time left, from the three tables; never too high |
| `_plan_to` | Follows the links back from the goal and returns the actions in driving order |

### `team09_b.py` (scheduler)

| Function | What it does |
|---|---|
| `known_orders` | The orders known at the start of the day |
| `_start_robots` / `_free_robots` | Where each robot is, with which battery and when it is free: at the start of the day / during it |
| `_has_charge_stop` | Does the router's route charge on the way? |
| `_route` | Asks the router, but reuses a route already found with more battery when it needs no charging stop |
| `Evaluator` | Works out the best way for a robot to do one order (route + charging), and remembers it |
| `.set_avail` / `.copy_avail_to` | Dynamic days: estimates how often new orders arrive, for the price of being busy; gives it to another Evaluator |
| `.avail_cost` | The price for a robot that is busy until a given time |
| `.reserve` / `.reserve2` | Battery needed to reach the nearest charger / to go from a charger to the nearest other charger |
| `._nearest_charger_energy`, `._least_battery_to_charger` | Energy of the fastest way to a charger; the least battery that reaches one at all |
| `._safe_stop` | Does arriving at this charger keep enough battery to reach another one? |
| `._enough` | For partial charging: how much battery is needed to finish the next stops |
| `._options` / `._options_with` | All ways to do one order: charge before, between, both, fully or partly |
| `._blocked_by_reserve` | Is the normal reserve so high that no robot could ever do this order? Only then the least reserve is used |
| `.best` | The cheapest of the options for a robot at a given place, battery and time |
| `RobotTrack` | One robot's list with its state and score after each order |
| `waiting_cost` | Fast orders first: the small price of orders that still wait, higher close to the deadline |
| `decode_robot` | Scores one robot's list; reuses the unchanged start of the list |
| `plan_from_seqs` | Turns the order lists into the task list the simulator wants |
| `plan_wait` | Total waiting at pickups, for the final choice on dynamic days |
| `estimate` | Our fast estimate of a whole plan |
| `queue_cost` | Extra lateness from robots waiting for each other at chargers |
| `greedy_seqs` | First plan: orders by deadline, each to the robot where it is cheapest |
| `_warm_start` | For replan: the previous plan with the new orders put where they are cheapest |
| `_greedy_plan` | The safe fallback plan when something fails |
| `_propose` | One random change: move, swap, reverse a piece, move a block, or swap list ends |
| `anneal` | Simulated annealing: tries changes, keeps better ones, sometimes worse ones early on |
| `_variants` | The three charging styles for the final choice |
| `_simulated_cost` | The real cost of a plan from the course simulator |
| `search` | Runs the restarts, then simulates every candidate and keeps the best |
| `_schedule` / `schedule` | Plans the day at the start; `schedule` catches any error |
| `_replan` / `replan` | Plans the remaining orders after every event; `replan` never crashes |
