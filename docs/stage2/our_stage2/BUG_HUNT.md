# Bug hunt – `faulty_scheduler.py` (team 09)

Raw outputs: `measurements/step7/`. All commands run from `stage2/our_stage2`, robots drive with our router `team09.py`.

## 1. How we searched

We ran the faulty scheduler on every day we had a baseline for, both modes, and compared with the baseline on the
same day – before opening the code:

```
python ../teachers_stage2/grader_b.py ../teachers_stage2/faulty_scheduler.py --router team09.py --seeds 1 2 3 4 5 1009
python ../teachers_stage2/grader_b.py ../teachers_stage2/faulty_scheduler.py --router team09.py --size hidden --seeds 1 2 3 77 78
```

| day | faulty | baseline | missed |
|---|---|---|---|
| public 1 static / dynamic | 80,393 / 90,790 | 4,687 / 13,200 | 0 / 0 |
| public 2 static / dynamic | 28,243 / 96,882 | 8,558 / 33,247 | 0 / 0 |
| public 3 static / dynamic | 67,507 / 88,390 | 2,645 / 55,308 | 5 / 4 |
| public 4 static / dynamic | 5,220 / 9,847 | same | 0 / 0 |
| public 5 static / dynamic | 50,375 / 84,678 | 42,686 / 76,628 | 0 / 0 |
| public 1009 static / dynamic | 822 / 52,823 | 828 / 39,070 | 0 / 0 |
| hidden 1 static / dynamic | 32,803 / 70,544 | 5,658 / 41,690 | 0 / 0 |
| hidden 2 static / dynamic | 196,991 / 209,395 | 41,024 / 86,232 | 20 / 15 |
| hidden 3 static / dynamic | 3,760 / 11,053 | same | 0 / 0 |
| hidden 77 static / dynamic | 265,385 / 255,334 | 14,547 / 117,090 | 8 / 8 |
| hidden 78 static / dynamic | 153,625 / 187,233 | 16,277 / 54,160 | 6 / 6 |

Observations before reading code: **"stranded robots 0" on every day**, yet costs up to 17x the baseline and missed
orders on 4 days; on some days (public 4, hidden 3) the result is identical to the baseline.

## 2. The failing day we studied

**Public day 1, static** (0 missed, 0 stranded – and still 80,393 vs 4,687):

```
python ../teachers_stage2/grader_b.py ../teachers_stage2/faulty_scheduler.py --router team09.py --seeds 1 --mode static --show
```

## 3. The symptom (`day1_static_symptom.txt`)

- Orders 0-4 are delivered exactly as by the baseline.
- **Robot 2** drops order 4 at building 40 at t = 3,051 and is left with **3** battery units. The nearest charger
  needs **15**. **Robot 0** drops order 3 at building 43 at t = 3,235 with **7** units; the nearest charger needs **12**.
- Neither can ever reach a charger again, so neither gets another task: both stand idle for the rest of the day.
  They are not "stranded" in the engine's sense, because nobody asks them to move.
- **Robot 1** gets every remaining order (5-17): its plan has 23 tasks against 4 and 3. It works until t = 20,270
  (the day is 4 h = 14,400 s). Orders 6-17 are 1,675 to 22,476 weighted seconds late.
- On days where every robot ends up trapped like this, orders are missed (public 3, hidden 2, 77, 78). On days where
  no robot happens to end in that situation (public 4, hidden 3), nothing goes wrong.

## 4. The bug and the chain of causes

The only code difference from the baseline is `reserve()`, **lines 55-62** of `faulty_scheduler.py`:

```python
x, y = ctx.campus.pos[building]
for c in ctx.campus.chargers:                    # cheap: no router calls needed
    cx, cy = ctx.campus.pos[c]
    need = math.ceil(math.hypot(x - cx, y - cy) * ctx.campus.min_energy_per_meter)
```

`reserve(b)` should be the battery a robot must still have at building `b` to reach a charger. The faulty version uses
straight-line distance x the minimum energy per metre. That is a **lower bound** of the real energy: roads are longer
than the straight line, uphill roads cost 1.5x, and each road's energy is rounded up separately. (The same formula
is fine as an A* heuristic, which must never overestimate – but a safety reserve must never *underestimate*.)

Numbers (`reserve_numbers.txt`): building 43: faulty reserve 7, real 12; building 40: faulty 3, real 15. On day 1 the
faulty reserve is too low for 48 of the 53 non-charger buildings, on average 1.61x too low.

Chain from the line to the symptom:
1. `reserve(dropoff)` is too low (7 instead of 12 at building 43).
2. `try_order` accepts "drive straight to the dropoff" if the robot arrives with at least `reserve(dropoff)` – so it
   accepts arriving with 7 (robot 0 was left with exactly 7, robot 2 with exactly 3).
3. At the dropoff the robot really needs 12 (15) to reach any charger, so it cannot reach one.
4. From then on `try_order` finds no safe way for that robot for any order, so the greedy never assigns it again.
5. All later orders go to the robots that are still free – here only robot 1 – and lateness piles up; if every robot
   is trapped, the remaining orders are missed (7,200 x weight each).

## 5. The fix and before/after

`faulty_scheduler_fixed.py`: `reserve()` asks the router for the real energy to the nearest charger (as the baseline).

```
python ../teachers_stage2/grader_b.py faulty_scheduler_fixed.py --router team09.py --seeds 1 2 3 4 5 1009
python ../teachers_stage2/grader_b.py faulty_scheduler_fixed.py --router team09.py --size hidden --seeds 1 2 3 77 78
```

| day (static / dynamic) | faulty | fixed |
|---|---|---|
| public 1 | 80,393 / 90,790 | 4,687 / 13,200 |
| public 3 | 67,507 (5 missed) / 88,390 (4 missed) | 2,645 / 55,308 (0 missed) |
| hidden 2 | 196,991 (20 missed) / 209,395 (15 missed) | 41,024 / 86,232 (0 missed) |
| hidden 77 | 265,385 (8 missed) / 255,334 (8 missed) | 14,547 / 117,090 (0 missed) |
| all 22 day runs | – | **identical to the baseline on every one** (0 stranded / missed / warnings) |

Identical to the baseline everywhere means `reserve()` was the only bug. One detail: on public day 1009 static the
faulty version is slightly *cheaper* than the baseline (822 vs 828) – the too-small reserve let a robot skip a charge
and that day it happened not to get trapped: a lower cost bought with a risk that luckily did not hit.
