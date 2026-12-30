# IPCRES: results of the collaborator's computer (Igal)

| | |
|---|---|
| **Computer** | Igal's PC, model **to fill in** |
| **Processor** | AMD Ryzen 7 7800X3D, 8 cores / 16 threads |
| **RAM** | 32 GB DDR5 |
| **System** | Windows, version **to fill in** |
| **Python** | **to fill in** |
| **Power** | **to fill in** |
| **Version tested** | final version, commit `3d76e9c`, `team09_b.py` hash `e0574c53a030` |
| **Collection finished 28.12** | **public-size** 7000-8499, dynamic only, **seven runs at a time**, tag `IPC` |
| **Collection of the plan** | hidden-size 8000-8499, static and dynamic, two runs at a time, tag `COLLABRESULTS`: **not started** |

**Not the same days as in [`DNBRES.md`](DNBRES.md).** The notebook ran hidden-size days. The same seed is a different day there, so the costs cannot be compared.

## Public-size days 7000-8499 (28.12)

- **What:** 1,500 public-size dynamic days (18 orders each), 1 run each. No static days.
- **Per day:** `project/stage2/our_stage2/measurements/three_computers/IPC/data/IPC_per_seed.csv`. All orders and replans: `IPC_results.db` next to it.

| | dynamic |
|---|---|
| days, finished without error | 1,500 of 1,500 |
| **mean cost** (95% range) | **10,699** (10,223-11,175) |
| median cost | 7,842 |
| standard deviation | 9,400 |
| cheapest day | 709 (day 7285) |
| dearest day | 61,643 (day 8137) |
| mean cost of the baseline | 29,505 |
| **our cost / baseline** (95% range) | **36.3%** (35.1-37.5%) |
| **days won** (cheaper by any amount) | **1,414 of 1,500 (94.3%)** |
| lost days (dearer by any amount, as in `DNBRES.md`) | 86 (5.7%) |
| of them more than 10% / 25% dearer | 63 (4.2%) / 41 (2.7%) |
| days without a late order | 20 |
| late orders per day (of 18) | 6.6 |
| longest `schedule()`, limit 30 s | 13.0 s |
| longest `replan()`, limit 5 s | 3.1 s |
| missed orders, stranded robots, router errors | 0 |
| mean time per run | 13 s |

- **With the 10% rule** of `bench.py`: 1,383 wins, 54 ties, 63 losses.
- **Total time:** 47 min 30 s (14:46-15:33), then 3 min 46 s for the baseline.
- **Failures:** none, so no run had to be repeated.

### Where the cost comes from

- **Lateness is 88% of the cost,** driving, charging and waiting at chargers 12%.
- **Orders that arrive during the day make 67% of the lateness.** 46% of them are late (6,204 of 13,555), against 28% of the orders known from the start (3,710 of 13,445).
- **Priority orders** are 25% of the orders and 23% of the lateness, already counted with their weight of 3. The rest comes from normal orders.
- **A few days carry the cost:** the dearest 10% of the days hold 30% of the total.

### Days lost by the most

| day | our cost | baseline | |
|---|---|---|---|
| 7017 | 5,453 | 1,427 | +282% |
| 7015 | 8,260 | 3,036 | +172% |
| 8162 | 17,442 | 6,644 | +163% |
| 7974 | 6,322 | 2,414 | +162% |
| 7236 | 20,020 | 9,268 | +116% |
| 7065 | 2,855 | 1,411 | +102% |

- **7017 and 7015 are not bad luck:** they were also in the test below. 7017 cost the same in all 6 runs, 7015 in 5 of 6 (4,937 in the other, also lost).
- **Reasons:** [`LOSS_REASONS.md`](LOSS_REASONS.md) (30.12).

## How many runs at a time? (28.12, days 7000-7019)

| runs at a time | time | mean cost | days with another cost than the first test | `schedule()` time against the first test | `replan()` calls of 2.9 s or more |
|---|---|---|---|---|---|
| 1 | 245 s | 9,830 | - | - | 0 of 196 |
| 1, repeated | 233 s | 9,804 | 1 | +1% | 0 |
| 4 | 68 s | 9,804 | 1 | +1% | 0 |
| **7, chosen** | **45 s** | **9,805** | **1** | **+8%** | **1** |
| 16 | 33 s | 9,665 | 4 | +76% | 7 |

- **Reading:** up to 7 at a time only day 7001 changed, and it also changed between the two tests with one at a time. With 16, `schedule()` got much slower and 4 days changed.
- **Limit of the search time:** in the whole collection `replan()` reached 2.9 s or more in 95 of 14,993 calls, on 65 days. Its search stops at about 3 s, so these days can
  change from run to run.

## Against the runs of 27.12, same days

| days | earlier version | mean then | mean now | change | same cost / cheaper / dearer |
|---|---|---|---|---|---|
| 8001-8100 | d17v6r2, the final version | 10,037 | 10,104 | +0.7% | 73 / 15 / 12 |
| 8101-8200 | d17v4r2, the same rule with 3 or more robots | 10,751 | 10,678 | -0.7% | 76 / 10 / 14 |

Neither change is larger than the noise.
