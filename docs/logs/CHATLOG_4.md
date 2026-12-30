# Chat log 4 – 24-25.12.2026 (our break of team 08, our run on days 7001-7100, grade estimate)

Written on 28.12.2026 from the work session of 24-25.12, so it is **older than** [`CHATLOG_3.md`](CHATLOG_3.md) (27.12). Only facts,
decisions and the team's requests are kept.

**"Ours" here is the version submitted on 19.12**, without the reserve fix, router2 and d17v6. Nothing here was repeated with the final
version of 27.12. *Baseline* = the lecturer's `baseline_b.py` with our router. Cost: lower is better.

## 1. The task and the team's rules

- **Request (team):** break team 08 the way the task describes, in two files: one compared with us and one without. Show every problem, its
  reason and its day, and check where they miss their promise.
- **The lecturer's rule:** a break counts only if our scheduler or another one does better on the same day.
- **Team's decisions:** do not fix team 08's code (at most suggest); our result on the day is the proof; no overall "who is better" comparison in the PDFs;
  the file with our results also shows the baseline.
- **A first report was dropped** at the team's request and the work was done again from the start.
- **Result:** two Hebrew PDFs in [`teamwork/stage2/break_report_on_team08/`](../../teamwork/stage2/break_report_on_team08/). Team 08's code is unchanged in
  `teamwork/stage2/break_report_on_team08/`.

## 2. What breaks team 08

All breaks: 110 buildings, battery 50, 5 robots and many chargers (`charger_frac` 0.3 = 33 chargers, 0.4 = 44), at most two runs at once.

| day | team 08 | ours | baseline |
|---|---|---|---|
| 7301 dynamic, 33 chargers | 17 of 19 `replan()` late (up to 10.1 s), 5 orders lost, 122,321 | 8,456 (4.16 s) | 39,832 |
| 7302 dynamic, 33 | 14 of 18 late (13.6 s), 164,062 | 27,617 (3.81 s) | 46,421 |
| 7303 dynamic, 33 | 19 of 22 late (10.7 s), 1 order lost, 61,106 | 18,651 (3.67 s) | 48,178 |
| 7302 static, 33 chargers, 35 orders | `schedule()` 248.6 s, the day does not count | 3,217 (26.9 s) | 5,253 |
| 7302 static, 33, 45 orders | stopped after 295 s | 57,692 (27.5 s) | 63,523 |
| 7301 static, 44, 35 orders | stopped after 295 s | 7,430 (28.4 s) | 8,901 |
| 7302 static, 44, 35 orders | stopped after 295 s | 2,387 (28.7 s) | 4,543 |

The lecturer's own `break_it_b.py` also prints BROKEN on day 7301, with the same 5 lost orders (28, 29, 32, 33, 34).

**Causes:**
- `_complete()` calls `try_order()` with no time check, and `try_order()` tries every charger before the pickup and again on the way. One call takes
  0.19 / 1.65 / 6.69 s with 8 / 22 / 33 chargers.
- The grader throws a late `replan()` away and keeps the old plan, so the new order is in no plan and is never delivered.
- Static day 7302: the search ends in a `KeyError`, the plan stays empty, and `_complete()` rebuilds everything (227.5 of 257.2 s).

**Only just over the limit:** 7455 dynamic (27 chargers, 2 of 15 late, 5.91 s; team 08 is cheaper than us there, 6,515 against 8,652) and
7205 dynamic (22 chargers, 5.23 s).

**No break:** 119 random `break_it_b` days (7000-7059, 8000-8059, one skipped), 49 static days with a known best cost, 14 normal dynamic days, 30
hidden-size runs (101-115). Hidden-size days have 8 chargers, so the break needs unusual settings.

**Their promise (50%) is kept:** 88% on 7 hidden-size static days (weakest day 77, 63%), 99% on 42 public and personal days.

**Lesson about timing:** several "breaks" from parallel runs disappeared on a quiet PC. Count a time failure only when it repeats with at most two runs at
once.

## 3. What this showed about our own scheduler

- **With 33-44 chargers `schedule()` comes close to its limit:** up to 28.7 s of 30 s, once 29.6 s. No failure, but this is our smallest time margin.
- **Day 7301 static, 33 chargers, 45 orders:** we cost slightly more than the baseline, 31,704 against 30,771.
- **Day 7103 dynamic (22 chargers):** one `replan()` took 5.3 s under heavy load, 3.72 s when run alone.
- **A disappearing charger on day 1009** (removed at 50 / 35 / 25% of the day) stranded one robot in 2 of 3 runs. No order was missed: 3,404 / 5,349 / 13,505 against the baseline's
  50,791 / 39,584 / 39,584.

## 4. Our run on days 7001-7100

**Request (team):** run days 7001 to 7100 with our own tools. From `project/stage2/our_stage2`, in two halves at the same time:

```
python tools/break_safe.py team09_b.py --start-seed 7001 --tries 50
python tools/break_safe.py team09_b.py --start-seed 7001 --tries 100 --from-try 50
```

- **100 of 100 days ok:** no crash, late call, rule violation, stranded robot or missed order. Longest `schedule()` 25.4 s of 30 s (day 7015), longest
  `replan()` 3.36 s of 5 s (days 7015, 7022).
- **It checks failures, not quality:** the baseline was not run. The dearest day is 7098 (350,674; 2 robots, 35 orders).
- **It does not contradict team 10's break** on days 7173 and 7337: those are other days, with fixed hard settings. A clean random run does not prove that no
  break exists.
- **The settings of a day depend on `--start-seed`**, not only on its number: day 7001 here is not day 7001 of the run on team 08 (start 7000).

## 5. Grade estimate (25.12)

An estimate from the lecturer's weights; only the static days have published scoring. **About 90 of 100**, realistic range 78-97, about 75 if the
promise is missed.

| part | weight | estimate |
|---|---|---|
| hidden static days + CONTRACT | 25 | 25 (10 if the 90% promise is missed) |
| hidden dynamic days | 20 | 18.5 |
| computing time | 5 | 3 – `schedule()` uses ~25 of 30 s |
| design document | 15 | 13 |
| predictions | 10 | 9 |
| bug hunt | 10 | 9.5 |
| defence and live change | 10 | 7.5 – least certain |
| testing and peer breaking | 5 | 4 |

Made before the work of 27.12, which corrected section e of the design document and answered team 10.

## 6. Found and still open on 28.12

- *(Fixed 30.12.)* `docs/stage2/our_stage2/DECISIONS.md` line 16 still says we match the exact oracle on 9 of 10 tiny days. That was the old oracle (order only);
  against the extended one we match 2 of 10 and are 3.3% above it in total. Not in the submission.
- *(Fixed 30.12: the original imports are back, files now in `teachers/stage1/`.)* `stage1/teachers_stage1/grader.py` and `break_it.py` import `stage1.teachers_stage1...` since commit `67a8341` (5.12), so they fail when run from their own
  folder. The originals are `import campus` and `import grader, campus`. Lecturer's files: not touched. Not in the submission.
