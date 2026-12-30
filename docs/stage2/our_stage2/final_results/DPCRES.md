# DPCRES: results of the PC (Dima)

| | |
|---|---|
| **Computer** | desktop PC, Gigabyte B760M GAMING X DDR4 GEN5 board |
| **Processor** | i7-14700, 8 fast and 12 slow cores / 28 threads |
| **RAM** | 32 GB DDR4 |
| **System** | Windows 11 Home |
| **Python** | 3.14.0 |
| **Power** | desktop, always plugged in; Balanced plan (read on 30.12) |
| **Version tested** | final version, commit `3d76e9c`, `team09_b.py` hash `e0574c53a030` |
| **Collection finished 28.12** | **public-size** 7000-8499, dynamic only, **eight runs at a time**, one per fast core, tag `DPC` |
| **Collection of the plan** | hidden-size 8000-8499, static and dynamic, two runs at a time, tag `DPCRESULTS`: **not started** |

**Not the same days as in [`DNBRES.md`](DNBRES.md).** The notebook ran hidden-size days. The same seed is a different day there, so the costs cannot be compared.

## Public-size days 7000-8499 (28.12)

- **What:** 1,500 public-size dynamic days (18 orders each), 1 run each. No static days.
- **Per day:** `project/stage2/our_stage2/measurements/three_computers/DPC/data/DPC_results.csv`. All orders and replans: `project/stage2/bench/results.db`, tag `DPC` (not in git).

| | dynamic |
|---|---|
| days, finished without error | 1,500 of 1,500 |
| **mean cost** (95% range) | **10,707** (10,231-11,183) |
| median cost | 7,870 |
| standard deviation | 9,408 |
| cheapest day | 709 (day 7285) |
| dearest day | 61,643 (day 8137) |
| mean cost of the baseline | 29,505 |
| **our cost / baseline** (95% range) | **36.3%** (35.1-37.5%) |
| **days won** (cheaper by any amount) | **1,418 of 1,500 (94.5%)** |
| lost days (dearer by any amount, as in `DNBRES.md`) | 82 (5.5%) |
| of them more than 10% / 25% dearer | 60 (4.0%) / 41 (2.7%) |
| days without a late order | 26 |
| late orders per day (of 18) | 6.6 |
| longest `schedule()`, limit 30 s | 10.8 s |
| longest `replan()`, limit 5 s | 3.1 s |
| missed orders, stranded robots, router errors | 0 |
| mean time per run | 12 s |

- **With the 10% rule** of `bench.py`: 1,383 wins, 57 ties, 60 losses.
- **Total time:** 36 min 19 s (16:33-17:09).
- **Failures:** none, so no run had to be repeated.

### Where the cost comes from

- **Lateness is 88% of the cost,** driving, charging and waiting at chargers 12%.
- **Orders that arrive during the day make 67% of the lateness.** 46% of them are late (6,200 of 13,555), against 27% of the orders known from the start (3,689 of 13,445).
- **Priority orders** are 25% of the orders and 22% of the lateness, already counted with their weight of 3. The rest comes from normal orders.
- **A few days carry the cost:** the dearest 10% of the days hold 30% of the total.

### Days lost by the most

| day | our cost | baseline | |
|---|---|---|---|
| 7017 | 5,453 | 1,427 | +282% |
| 7015 | 8,260 | 3,036 | +172% |
| 7974 | 6,322 | 2,414 | +162% |
| 8162 | 17,036 | 6,644 | +156% |
| 7236 | 20,020 | 9,268 | +116% |
| 7065 | 2,855 | 1,411 | +102% |

- **7017 and 7015 are not bad luck:** they were also in the 13 runs of the test below. 7017 cost the same every time. 7015 cost 8,260 in 10 of the 13 and 4,937 in the
  other 3, so it was always lost.
- **Reasons:** [`LOSS_REASONS.md`](LOSS_REASONS.md) (30.12).

## How many runs at a time? (28.12, days 7000-7019)

| runs at a time | time | mean cost | days with another cost than one at a time |
|---|---|---|---|
| 1 | 165 s | 9,810 | - |
| 1, repeated | 163 s | 9,810 | 0 |
| **8, one per fast core, chosen** | **35 s** | **9,830** | **2** |
| 10 | 31 s | 9,712 | 3 |
| 19 | 26 s | 9,715 | 6 |
| 28 | 24 s | 9,814 | 5 |

- **Reading:** one at a time gives the same result every time. More runs at a time change more days, because the search stops on the clock. All settings tested:
  `project/stage2/our_stage2/measurements/three_computers/DPC/DPC_SUMMARY.md`.
- **Limit of the search time:** in the whole collection `replan()` reached 2.9 s or more in 18 of 14,993 calls, on 13 days. Its search stops at about 3 s, so these days can
  change from run to run.

## Against the runs of 27.12, same days

| days | earlier version | mean then | mean now | change (95% range) | same cost / cheaper / dearer |
|---|---|---|---|---|---|
| 8001-8100 | d17v6r2, the final version | 10,037 | 10,085 | +0.5% (-3.1 to +4.5) | 73 / 15 / 12 |
| 8101-8200 | d17v4r2, the same rule with 3 or more robots | 10,751 | 10,717 | -0.3% (-1.1 to +0.4) | 77 / 11 / 12 |

Neither change is larger than the noise.
