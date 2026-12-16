# Predictions vs measurements (team 09, part B)

Predictions: `predictions_b.json`, submitted on 09.12.2026 (before the final scheduler).
Measurement: the final `team09_b.py`, one grader run per day, as the course measures it:

```
python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3 --predictions predictions_b.json
```
Output: `measurements/step9/predictions_run.txt`. Spread over 5 runs: `measurements/step6/runs5.txt`.

| day | predicted | measured | measured / predicted | 5-run spread (mean) | verdict |
|---|---|---|---|---|---|
| 1 static | 2,200 | 1,746 | 0.79 | 1,746-1,889 (1,775) | within 30% |
| 2 static | 2,500 | 2,686 | 1.07 | 2,686 every run | within 30% |
| 3 static | 1,000 | 962 | 0.96 | 962 every run | within 30% |
| 1 dynamic | 13,000 | 8,030 | **0.62** | 6,664-9,115 (7,946) | off by > 30% |
| 2 dynamic | 13,000 | 7,815 | **0.60** | 7,815-13,857 (10,905) | off by > 30% |
| 3 dynamic | 27,000 | 5,331 | **0.20** | 5,331 every run | off by > 30% |

All three gaps are in the same direction: the final scheduler is much better on dynamic days than we predicted.

## Where the predictions came from

The predictions were grounded on the prototype (`proto_b.py`, logs in `measurements/proto_*.txt`): static days
1-3 mean 2,170 / 3,061 / 1,430; dynamic days 14,036 / 13,144 / 28,458, with baseline 13,200 / 33,247 / 55,308.
For dynamic days we assumed the final version would be "about as good as the prototype, a little better after
fixing replan()". The main stated assumption (`PREDICTIONS_NOTES.md`): *lateness is most of the cost, and most
of the improvement comes from reordering orders*; dynamic days are less predictable because the simulator does not
know future orders.

## The gaps over 30%

### 1 dynamic (0.62) and 3 dynamic (0.20): a wrong assumption about where the dynamic cost comes from

- **Wrong assumption:** that the lateness on dynamic days was mostly unavoidable – caused by orders arriving late
  and by break-downs – so a better replan() could only shave a little off it.
- **What it really was:** robots *committed too early*. A plan that is perfect on paper sends a robot to a pickup
  long before the release, and the robot waits there. In the engine a robot's current task cannot be changed by
  replan(), so while it waits it cannot take an urgent order that arrives meanwhile.
- **How we found out (step 4, `measurements/step4/day1_dynamic_ours_vs_baseline.txt`):** we compared every order
  of day 1 with the baseline. Orders 5, 7 and 10 cost ~5,900 lateness more than in the baseline. Robot 0's log
  showed it standing at building 46, the pickup of order 9, from t = 0 to t = 4,080 (the release) – 68 minutes
  locked into that task – while orders 5 and 7 (deadline 4,850) needed a free robot nearby.
- **What changed:** a waiting penalty on dynamic days (each second a robot would wait at a pickup costs 0.1 in the
  estimate). Tuning on 13 dynamic days (`measurements/step4/tune_wait_penalty.txt`, same rng seed as the grader):

  | day | penalty 0 (= prototype-like behaviour) | penalty 0.1 | final (+ charger margin) |
  |---|---|---|---|
  | 1 dynamic | 14,036 | 6,997 | 8,030 |
  | 3 dynamic | 28,458 | 5,641 | 5,331 |

  The prediction was right for the scheduler we had when we predicted (14,036 vs 13,000 and 28,458 vs 27,000 are
  within 8%); the gap is the effect of a design change we only discovered by measuring.

### 2 dynamic (0.60): the same change, plus run-to-run spread

- The waiting penalty is the main reason here too, but day 2 is very sensitive to the random seed: over 5 runs the
  final version costs 7,815-13,857 (mean 10,905). The one official run happened to be the best of the five; the
  mean would be 0.84 of the prediction, inside 30%.
- **How we found out:** `--runs 5` (step 6). With penalty 0.1 and no charger margin the same seed gave 15,017, with
  the margin 7,815 (`measurements/step4/margin_cost_dynamic.txt`) – a change that is cost-neutral over 13 days
  moves this single day by a factor 2, which is what "dynamic days are less predictable" means in numbers.

## Within 30%, but worth a sentence

- **1 static (0.79)** is close to the limit. The prediction followed the prototype's mean (2,170). Two later changes
  lowered the cost: the charger margin (2,432 -> 1,770 on the grader's seed; it forces different charging stops) and
  the cross-exchange move (1,770 -> 1,746).
- **2 static (1.07):** slightly above the prediction. 2,500 was the prototype's best run (2,495 = best known); the
  final version gives 2,686 on every run – the charger margin removes a charging choice the best plan uses (the
  same effect we measured on tiny days, `measurements/step5/STEP5_NOTES.md`).

## Note on our own files

`PREDICTIONS_NOTES.md` (written 05.12) explains a draft with 2,900 / 1,300 / 12,000 for 2 static, 3 static and
1 dynamic (`predictions_b_v1.json`); the submitted file has 2,500 / 1,000 / 13,000. TO CONFIRM BY THE TEAM – our
reading of the change: 2,500 and 1,000 follow the prototype's best runs (2,495 and 962, both at the best known), and
13,000 for day 1 dynamic was set just below the baseline (13,200) because the prototype was still 6% worse there.

## Update 15.12 – the same measurement with the code we submit

After this analysis the scheduler changed in two places (`archive/TEST_LOG.md` B15, B18, B20): the final choice also tries
every candidate plan without the charger margin (static and dynamic days), and the waiting penalty went from 0.1 to
0.05. `predictions_b.json` stays as submitted on 09.12. Same command, final code
(`results/results_team09_b_public.json`; all commands in `archive/TEST_LOG.md` B24):

| day | predicted (09.12) | measured 12.12 | **measured 15.12 (final)** | final / predicted | verdict |
|---|---|---|---|---|---|
| 1 static | 2,200 | 1,746 | **1,652** | 0.75 | within 30% |
| 2 static | 2,500 | 2,686 | **2,489** | 1.00 | within 30% |
| 3 static | 1,000 | 962 | **962** | 0.96 | within 30% |
| 1 dynamic | 13,000 | 8,030 | **7,995** | 0.61 | off by > 30% |
| 2 dynamic | 13,000 | 7,815 | **9,808** | 0.75 | within 30% |
| 3 dynamic | 27,000 | 5,331 | **5,922** | 0.22 | off by > 30% |

- **2 static (2,686 -> 2,489):** exactly the effect described above – the charger margin removed a charging choice
  the best plan uses. The final choice now also tries the plan without the margin, and the result is at the best
  known (2,495).
- **1 and 3 dynamic** are still off by more than 30% for the reason explained above (the waiting penalty, found
  after the predictions); the final changes did not move them much.
- **2 dynamic (7,815 -> 9,808)** is now inside 30%, but that is the run-to-run spread of this day (7,815-13,857 over
  5 runs on 12.12), not a real change: on 100 dynamic days (seeds 8001-8100, 2 runs each) the final code is 7.6%
  cheaper than the 12.12 code (1,063,649 vs 1,150,711).

## Update 15.12 (evening) – after adopting plans B12 + B6

The scheduler now uses the fast router (B12) and, on dynamic days, the availability cost (B6) (`archive/TEST_LOG.md` B30).
Static days are unchanged; the dynamic days moved. Same command, `results/results_team09_b_public.json`:

| day | predicted (09.12) | measured 15.12 (before) | **measured 15.12 (B12 + B6)** | final / predicted | verdict |
|---|---|---|---|---|---|
| 1 static | 2,200 | 1,652 | **1,652** | 0.75 | within 30% |
| 2 static | 2,500 | 2,489 | **2,489** | 1.00 | within 30% |
| 3 static | 1,000 | 962 | **962** | 0.96 | within 30% |
| 1 dynamic | 13,000 | 7,995 | **11,816** | 0.91 | within 30% |
| 2 dynamic | 13,000 | 9,808 | **15,649** | 1.20 | within 30% |
| 3 dynamic | 27,000 | 5,922 | **5,004** | 0.19 | off by > 30% |

- **1 and 2 dynamic** are now inside 30%, but not because the predictions were good: these two days got worse with
  B6 (the availability cost keeps robots free for orders that, on these two days, do not need them). Over 100 public
  dynamic days the new code is 5.1% cheaper (1,036,072 vs 1,091,611), so we accept the loss on these two days.
- **3 dynamic** is still far below the prediction, for the reason given above (the waiting penalty).
