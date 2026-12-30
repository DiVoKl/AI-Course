# DPC (Dima PC): final stage 2 version, days 7000-8499

28.12.2026. `team09_b.py` (hash e0574c53a030) + `team09.py`, dynamic, public size, one run per day, `bench.py` tag `DPC`, env f621ba54d9e0.

| measure | value |
|---|---|
| days | 1,500 of 1,500; no gaps, duplicates, failures or retries |
| mean cost | 10,706.6 (95% interval 10,230.5 to 11,182.8) |
| median / standard deviation | 7,870.4 / 9,408.2 |
| min / max | 709.05 (day 7285) / 61,642.75 (day 8137) |
| against the baseline (total cost) | -63.7% |
| win / tie / loss (more than 10% cheaper / within / dearer) | 1,383 / 57 / 60 (92.2% / 3.8% / 4.0%) |
| missed orders, stranded robots, rule violations, router errors | 0 |
| longest schedule() / replan() | 10.84 s of 30 / 3.06 s of 5 |
| workers / total time | 8, pinned to the 8 fast cores / 36 min 19 s |

## Worker count (days 7000-7019)

| workers | time, s | days different from one at a time | mean cost | mean replan(), s |
|---|---|---|---|---|
| 1 | 164.8 | - | 9,810 | 0.523 |
| 1, repeated | 162.8 | 0 | 9,810 | 0.517 |
| 10 | 31.3 | 3 | 9,712 | 0.854 |
| 19 | 25.9 | 6 | 9,715 | 1.063 |
| 28 | 24.2 | 5 | 9,814 | 1.107 |
| 6, not pinned | 40.3 | 2 | 9,882 | 0.674 |
| 3 / 4 / 5, pinned | 61.8 / 49.6 / 43.0 | 2 / 1 / 2 | 9,811 / 9,816 / 9,811 | 0.547 / 0.581 / 0.598 |
| 6 / 7, pinned | 38.6 / 36.3 | 2 / 1 | 9,868 / 9,805 | 0.646 / 0.683 |
| **8, pinned** | **34.6** | **2** | **9,830** | **0.707** |
| 8 on the fast cores, sharing allowed | 36.5 | 3 | 9,664 | 0.755 |

Pinned = one worker per fast core. Search steps are not logged. No time failures at any setting.

## Against the runs of 27.12, same days

| days | earlier version | mean then | mean now | change (95% interval) | same cost / cheaper / dearer |
|---|---|---|---|---|---|
| 8001-8100 | d17v6r2 | 10,036.5 | 10,085.3 | +0.5% (-3.1 to +4.5) | 73 / 15 / 12 |
| 8101-8200 | d17v4r2 (same rule with 3+ robots; all these days have 3+) | 10,751.3 | 10,716.9 | -0.3% (-1.1 to +0.4) | 77 / 11 / 12 |

Files, in `data/`: `DPC_results.csv`, `DPC_results.json` (format of `plans_d_27_12`), `DPC_summary.json`, `DPC_report.txt` (bench report), `DPC_run.log`,
`DPC_calibration.db` and logs. All rows are also in `project/stage2/bench/results.db`. The copy from before the run is only in the git history (commit f5077bf, `stage2/bench/results_backup_before_DPC.db`).
