# Lost days of the big collection

Final version on the notebook, hidden-size days. **Lost** = dearer than the lecturer's baseline on the same day, by any amount.
This file is written by `watch/report.py` on the notebook (now in `project/stage2/our_stage2/measurements/three_computers/DNB/run_folder/`); the numbers are from the finished collection, days 8000-8499 (30.12). Each lost day was then run 4 more times.

## Count

| computer | days | compared | lost | of them more than 10% dearer | our cost / baseline |
|---|---|---|---|---|---|
| DNB | static | 500 | **1** | 0 | 28.4% |
| DNB | dynamic | 500 | **6** | 2 | 32.3% |

## Problems to fix

**DNB** = notebook, **DPC** = PC, **IPC** = collaborator's computer; – = no runs yet. Each counter is the number of lost days with that cause. A day can have more than one. The computer is where the day was lost; it does not mean that the computer is the reason.

| | problem | what happens | total | DNB | DPC | IPC | days |
|---|---|---|---|---|---|---|---|
| P2 | Orders pushed back again and again | each replan() puts other orders first | **5** | 5 | – | – | 8090 dynamic (DNB), 8178 dynamic (DNB), 8198 dynamic (DNB), 8259 dynamic (DNB), 8317 dynamic (DNB) |
| P3 | Plan breaks after a robot breakdown | tight plans leave no spare time | **5** | 5 | – | – | 8090 dynamic (DNB), 8114 dynamic (DNB), 8178 dynamic (DNB), 8259 dynamic (DNB), 8317 dynamic (DNB) |
| P5 | Search ran out of time or luck | a rerun of the same day gives a clearly different cost | **5** | 5 | – | – | 8090 dynamic (DNB), 8198 dynamic (DNB), 8259 dynamic (DNB), 8317 dynamic (DNB), 8438 static (DNB) |
| P1 | Slow reaction to new orders | every robot is booked when an order arrives, so it waits | **0** | 0 | – | – | – |
| P4 | Long waits at chargers | several robots need the same charger | **0** | 0 | – | – | – |
| P6 | Missed order, stranded robot or error | reliability, always counts even if the day is not lost | **0** | 0 | – | – | – |

## Each day, and why

### 8090 dynamic, DNB: 33,141 against 26,605 (+25%)

**Causes:** P3, P2, P5

**Main cause, 5,835 of 6,500 extra lateness: priority order 10.** It arrived at 3270 and was due at 6300, but was still not delivered when its robot 3 broke down (5880-7870). It came at 8245, 1,945 s late, times 3. The baseline delivered it at 4695, before the breakdown.

**Second cause:** normal orders 12 and 19, which arrived during the day, were left behind other orders: 2,839 s late (baseline on time) and 4,131 s late (baseline 644).

**Better than the baseline:** priority orders 25, 33, 21 and 5, together about 7,200.

**4 reruns (30.12):** +7%, -34%, -5%, -35% against the baseline, so lost 2 of 5 times in total. Mostly luck: the mean of the 5 runs is 8% cheaper than the baseline.

### 8114 dynamic, DNB: 5,884 against 5,104 (+15%)

**Causes:** P3

**One order decides the day: priority order 12.** It arrived at 2610 (due 4830) and our robot 0 took it after its delivery at 2965. Robot 0 broke down at 3490 and again at 4350, until 5980. The order came at 6118, 1,288 s late, times 3 = 3,864. That is more than the whole difference. The baseline gave order 12 to robot 1, on time.

**The same breakdown hit the baseline too,** but there robot 0 had a normal order (9): 2,445 late, counted once.

**All other orders:** ours only 215 of lateness together, the baseline 659.

**Could we save it after the breakdown?** Most likely not: an order is locked as soon as the robot starts the task, even before it is loaded. See idea 5 in `docs/CURRENT_PLAN.md` (ideas from the lectures).

**4 reruns (30.12):** +28%, +24%, +40%, +2%. **Lost 5 of 5 times, a real weakness**, mean +22%.

### 8178 dynamic, DNB: 14,391 against 14,130 (+2%)

**Causes:** P3, P2

Almost equal (+261). Two normal orders cost us the day:

- **Order 8** (due 5040) was on robot 2 when it broke down (4810-7030): 2,538 s late, the baseline 524.
- **Order 22** arrived at 6340 (due 7630) and robot 3 delivered orders 21, 18 and 23 before it: 2,697 s late, the baseline 513.

**Better than the baseline:** no priority order late (baseline 4,458 of weighted lateness), 12 late orders against 20.

**4 reruns (30.12):** +15%, -14%, +18%, +27%. **Lost 4 of 5 times, a real weakness**, mean +10%.

### 8198 dynamic, DNB: 9,127 against 8,627 (+6%)

**Causes:** P2, P5

**Normal orders left behind others,** both known from the start and on time in the baseline:

- **Order 25** (due 8690): robot 1 delivered orders 23 and 30 first, 1,840 s late.
- **Order 9** (due 4140): robot 3 delivered orders 5 and 13 first, although both were due later: 1,432 s late.

**Not the breakdown:** robot 2 was down from 3690 to 6830, but had just finished an order, and no late order was stuck on it.

**Better than the baseline:** priority lateness 354 against 3,198, and 7 late orders against 12.

**Possible reason, not checked:** the rule *fast orders first* (d17v6) puts short orders before a long one.

**4 reruns (30.12):** -20%, -8%, -28%, -0.4%. All won, so the lost run was mostly luck.

### 8259 dynamic, DNB: 24,885 against 23,148 (+8%)

**Causes:** P3, P2, P5

**Main cause, 6,978: priority order 20.** It arrived at 5210 (due 6730). Robot 1 took it only after finishing order 14 at 6020, and broke down at 7090, until 8780, before delivering it. It came at 9056, 2,326 s late, times 3. The baseline delivered it at 6281. It was already late when the robot broke down, but only by about 360 s.

**Second cause:** normal orders 19 and 24, which arrived during the day, were left behind others: 2,358 and 1,867 s late (baseline 0 and 207).

**Better than the baseline:** priority orders 25, 26 and 23 on time, together 8,157; 15 late orders against 20.

**4 reruns (30.12):** -50%, -61%, -34%, -40%. All clearly won, so the lost run was luck.

### 8317 dynamic, DNB: 65,820 against 60,152 (+9%)

**Causes:** P2, P3, P5

**Main cause: normal orders already late were left until the end of the day.** Five of them (6, 13, 17, 12 and 25) came 3,300-5,700 s later than in the baseline each, together 21,550. The clearest is order 6: it arrived at 1930 (due 4350), but robot 2 delivered five other orders first, one of them due only at 10170. It came at 12004; the baseline delivered it at 6344.

**Second cause:** robot 3 was down from 2730 to 5150 and robot 1 from 3320 to 5810. Order 5 (due 3460) came with robot 3 at 6475, after its repair: 3,015 s late, on time in the baseline.

**Better than the baseline:** priority lateness 8,382 against 11,166, and 24 late orders against 27. Most of the extra lateness comes from a few very late orders.

**4 reruns (30.12):** -16%, -53%, -41%, -37%. All clearly won, so the lost run was luck.

### 8438 static, DNB: 1,711 against 1,709 (+0%)

**Causes:** P5

**Practically a tie: 2.7 dearer.** No order is late in either plan. Our robots only spent slightly more on driving (work 34,228 against 34,174).

**4 reruns (30.12):** +1.5%, -0.7%, 0.0% (0.7 cheaper), +1.5%. Always about equal.

## Lost in the first runs, one at a time (28.12)

Not in the counters. The collection was started again with two runs at a time; these days are run again there.

### 8048 dynamic, DNB

**Causes:** P3, P5

Our cost 6,248, baseline 5,092 (+23%). Robot 0 broke down twice, 2260-4410 and 4050-5360. Order 4 (due 3540) was delivered by robot 0 in both runs, so both were very late: ours at 6337, the baseline at 5482, right after the repair. That is 855 of our 1,158 extra lateness. Order 17 (known from the start, due 6170) came 696 late in our run and on time in the baseline: robot 3 delivered orders 10 and 12 first. We won 633 back on priority order 14.

**Second run, two at a time:** 5,031, just under the baseline. So luck in the search decides whether this day is lost.
