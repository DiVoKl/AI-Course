# DNBRES: results of the notebook

| | |
|---|---|
| **Computer** | Asus Vivobook TP3402ZA |
| **Processor** | i7-12700H |
| **RAM** | 16 GB |
| **System** | Windows 11 Home |
| **Python** | 3.13.17 |
| **Power** | plugged in, Balanced plan |
| **Version tested** | final version, commit `3d76e9c` |
| **Tag in `results.db`** | `DNBRES` |
| **Days of the big collection** | hidden-size 8000-8499, static and dynamic, **two runs at a time** |
| **Status** | **finished 30.12** |

## Big collection, days 8000-8499 (finished 30.12)

- **What:** 500 hidden-size days, static and dynamic, 1 run each: 1,000 runs, two at a time, one core each.
- **Per day:** `project/stage2/our_stage2/measurements/three_computers/DNB/DNBRES_per_seed.csv`, summary in `DNBRES_summary.json` next to it.

| | static | dynamic |
|---|---|---|
| days, finished without error | 500 of 500 | 500 of 500 |
| **mean cost** (95% range) | **6,389** (5,754-7,024) | **22,684** (21,468-23,899) |
| median cost | 3,434 | 19,266 |
| standard deviation | 7,226 | 13,833 |
| cheapest day | 1,350 (day 8310) | 2,332 (day 8380) |
| dearest day | 51,623 (day 8339) | 85,938 (day 8277) |
| mean cost of the baseline | 22,497 | 70,233 |
| **our cost / baseline** (95% range) | **28.4%** (27.4-29.4%) | **32.3%** (31.1-33.5%) |
| **days won** | **499 of 500 (99.8%)** | **494 of 500 (98.8%)** |
| lost days | 1: 8438 (+0.2%) | 6: 8090 (+24.6%), 8114 (+15.3%), 8178 (+1.8%), 8198 (+5.8%), 8259 (+7.5%), 8317 (+9.4%) |
| days without a late order | 106 | 0 |
| late orders per day (of 35) | 5.6 | 14.7 |
| longest `schedule()`, limit 30 s | 26.2 s | 25.6 s |
| longest `replan()`, limit 5 s | - | 3.6 s |
| missed orders, stranded robots, router errors | 0 | 0 |
| mean time per run | 26 s | 67 s |

- **Total time:** about 7 hours, in two parts: 28.12 11:41-15:04 (494 runs) and 30.12 13:52-17:20 (506 runs, with 3 rests of 5 minutes).
- **Failures:** none, so no run had to be repeated.
- **The two parts agree:** cost / baseline 28.6% and 28.2% static, 32.1% and 32.5% dynamic.
- **Lost days, each run 4 more times:** two are lost again and again: **8114** (5 of 5 runs, mean +22%) and **8178** (4 of 5, mean +10%). 8090 was lost
  2 of 5 times, 8198, 8259 and 8317 only the first time, 8438 is a tie (+0.2%). Reasons in [`LOST_DAYS.md`](LOST_DAYS.md).

## First check, 28.12

- **What:** 18 day-runs, 3 times each with the same random numbers. Normal grader, one process at a time.
- **Raw results:** `project/stage2/our_stage2/measurements/three_computers/DNB_first_check/`.

| day | cost, run 1 | run 2 | run 3 | mean | spread (max / min) | late orders | `schedule()`, s |
|---|---|---|---|---|---|---|---|
| public 1 static | 1,466.40 | 1,466.40 | 1,466.40 | 1,466.40 | 0.0% | 1 / 1 / 1 | 12.9 / 18.1 / 17.4 |
| public 1 dynamic | 10,075.05 | 10,075.05 | 10,075.05 | 10,075.05 | 0.0% | 7 / 7 / 7 | 3.9 / 5.9 / 5.4 |
| public 2 static | 2,280.20 | 2,280.20 | 2,280.20 | 2,280.20 | 0.0% | 3 / 3 / 3 | 11.3 / 14.5 / 14.0 |
| public 2 dynamic | 12,396.50 | 12,396.50 | 12,396.50 | 12,396.50 | 0.0% | 9 / 9 / 9 | 3.8 / 4.7 / 5.7 |
| public 3 static | 926.40 | 926.40 | 926.40 | 926.40 | 0.0% | 0 / 0 / 0 | 13.1 / 19.2 / 17.8 |
| public 3 dynamic | 8,828.35 | 8,828.35 | 8,828.35 | 8,828.35 | 0.0% | 6 / 6 / 6 | 3.7 / 5.4 / 4.6 |
| personal 1009 static | 707.50 | 707.50 | 707.50 | 707.50 | 0.0% | 0 / 0 / 0 | 14.9 / 16.1 / 18.5 |
| personal 1009 dynamic | 5,344.80 | 3,794.80 | 5,344.80 | 4,828.13 | 40.8% | 9 / 3 / 9 | 6.0 / 5.9 / 7.2 |
| hidden 1 static | 2,013.60 | 2,012.50 | 2,016.30 | 2,014.13 | 0.2% | 1 / 0 / 0 | 25.2 / 25.2 / 25.3 |
| hidden 2 static | 15,762.30 | 16,388.35 | 19,469.85 | 17,206.83 | 23.5% | 9 / 7 / 12 | 25.2 / 25.2 / 25.2 |
| hidden 3 static | 1,893.70 | 1,864.80 | 1,885.45 | 1,881.32 | 1.5% | 0 / 0 / 0 | 25.2 / 25.2 / 25.2 |
| hidden 4 static | 1,954.20 | 1,875.50 | 1,927.30 | 1,919.00 | 4.2% | 0 / 0 / 0 | 25.2 / 25.2 / 25.2 |
| hidden 5 static | 11,514.30 | 12,943.95 | 14,205.35 | 12,887.87 | 23.4% | 14 / 13 / 14 | 25.2 / 25.2 / 25.2 |
| hidden 77 static | 5,823.85 | 4,216.20 | 5,102.90 | 5,047.65 | 38.1% | 11 / 9 / 8 | 25.2 / 25.1 / 25.3 |
| hidden 78 static | 2,910.25 | 2,662.40 | 3,540.40 | 3,037.68 | 33.0% | 1 / 2 / 6 | 25.2 / 25.2 / 25.3 |
| hidden 1 dynamic | 11,486.10 | 8,747.75 | 12,432.25 | 10,888.70 | 42.1% | 7 / 11 / 16 | 8.9 / 8.4 / 8.8 |
| hidden 2 dynamic | 38,437.85 | 55,461.25 | 48,358.45 | 47,419.18 | 44.3% | 14 / 21 / 21 | 13.1 / 11.9 / 13.4 |
| hidden 3 dynamic | 10,112.05 | 9,315.85 | 6,223.05 | 8,550.32 | 62.5% | 9 / 10 / 6 | 8.8 / 11.5 / 11.4 |

- **Reliability:** no missed orders, stranded robots, router errors or late answers. Longest `replan()` 3.36 s of 5 s.
- **Promise 90%:** met in every run. Public 109% three times, day 1009 100%, hidden static 111 / 111 / 102%.
- **Noise:** public days 1-3 gave the same cost 3 times; 1009 dynamic changed by 41%. Hidden-size days changed by up to 38% (static) and 63% (dynamic).
- **Time limit:** all 21 hidden static runs reached the 25 s guard of `schedule()`.
- **Not known:** why runs 2 and 3 were slower (public static `schedule()` 37 s in total in run 1, then 52 and 49 s). Heat, slower
  cores or background programs are possible; none was measured.
