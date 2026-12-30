# Comparison: notebook against PC
*Date: PC runs 27.12, notebook runs 28.12*

- **Why:** to see whether the final version gives the same results on another computer.
- **How:** the notebook runs in [`DNBRES.md`](DNBRES.md) against the PC runs of 27.12 (`project/stage2/our_stage2/results/final_27_12/`). Same code, days and random
  numbers. The PC has 1 run of each day, the notebook 3.

| | CPU | RAM | Python |
|---|---|---|---|
| PC | i7-14700 | 32 GB DDR4 | 3.14.0 (checked on the PC 30.12) |
| notebook | i7-12700H (Asus Vivobook TP3402ZA) | 16 GB | 3.13.17 |

**Public days 1-3 and day 1009:** the same cost as on the PC in 23 of 24 notebook runs. The exception is 1009 dynamic:
5,344.80 / 3,794.80 / 5,344.80, PC 5,344.80.

**Hidden-size days:**

| day | PC | notebook, 3 runs | notebook mean against PC | PC inside the notebook's range |
|---|---|---|---|---|
| 1 static | 2,043 | 2,014 / 2,013 / 2,016 | -1.4% | no, dearer |
| 2 static | 18,608 | 15,762 / 16,388 / 19,470 | -7.5% | yes |
| 3 static | 1,877 | 1,894 / 1,865 / 1,885 | +0.2% | yes |
| 4 static | 1,858 | 1,954 / 1,876 / 1,927 | +3.3% | no, cheaper |
| 5 static | 11,765 | 11,514 / 12,944 / 14,205 | +9.5% | yes |
| 77 static | 4,784 | 5,824 / 4,216 / 5,103 | +5.5% | yes |
| 78 static | 2,672 | 2,910 / 2,662 / 3,540 | +13.7% | yes |
| **static total** | **43,606** | 41,872 / 41,964 / 48,148 | **+0.9%** | yes |
| 1 dynamic | 11,283 | 11,486 / 8,748 / 12,432 | -3.5% | yes |
| 2 dynamic | 37,349 | 38,438 / 55,461 / 48,358 | +27.0% | no, cheaper |
| 3 dynamic | 6,750 | 10,112 / 9,316 / 6,223 | +26.7% | yes |
| **dynamic total** | **55,382** | 60,036 / 73,525 / 67,014 | **+20.7%** | no, cheaper |

- **Reliability:** no missed orders, stranded robots, router errors or late answers on either machine. Longest `replan()`:
  3.36 s on the notebook, 3.09 s on the PC (limit 5 s).
- **Promise 90%:** met in every run. Hidden static: PC 109%, notebook 111 / 111 / 102%.
- **Reading, static:** no difference between the machines can be seen. The notebook differs from itself by up to 38% on one day.
- **Reading, dynamic:** the PC looks better on hidden-size days, but this is not proven: 3 days, one PC run, and
  the notebook differs from itself by 42-63%. If the machines were equal, the PC would still beat all 3
  notebook totals 1 time in 4.
- **Likely reason for the changes:** the search stops on the CPU clock. On hidden static days `schedule()` reached the 25 s guard in all
  21 notebook runs, but on 2 of 7 days on the PC. When the clock decides, the search takes another path.
- **Python differs too** (3.14.0 and 3.13.17), so a difference in speed is not only the processor.
- **Not known:** what else ran on the PC on 27.12.
- **Decision:** none changed. Settling it needs many hidden-size days on both machines.

## 20 more hidden-size dynamic days *(30.12)*

- **What:** final version, days 8011-8030. PC: 2 runs each from the plan tests of 27.12 (`plans_d_27_12/results_hidden_new2.json`, d17v6r2). Notebook: 1 run
  each from the big collection. The baseline costs are the same in both.

| | total cost |
|---|---|
| PC, run 1 / run 2 | 476,052 / 513,846 |
| PC, mean | 494,949 |
| notebook | 462,101 (-6.6%) |

- **Per day:** the notebook is cheaper on 13 days and dearer on 7.
- **Reading:** no sign that the notebook is worse; the two PC runs differ from each other by 8%. This does not support the +20.7% from only 3 dynamic days above.
- **Not known:** how many runs at a time the PC used. A real answer needs days 8000-8499 on the PC.
