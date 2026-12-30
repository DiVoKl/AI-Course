# IPC (Igal PC): final stage 2 version on 1,500 days, 28.12.2026

`team09_b.py` (hash e0574c53a030) + `team09.py`, unchanged. Seeds 7000-8499, public size, dynamic, one run per day,
`bench.py` tag `IPC`, 7 parallel workers on a Ryzen 7 7800X3D (8 cores / 16 threads). Lower cost is better.

| | |
|---|---|
| days finished | 1,500 of 1,500, no gaps, no duplicates, 0 failures, 0 retries |
| mean cost (95% CI) | 10,699 (10,223 to 11,175) |
| median / standard deviation | 7,842 / 9,400 |
| min / max | 709 (seed 7285) / 61,643 (seed 8137) |
| against the lecturer | total -63.7%; 1,383 wins, 54 ties, 63 losses (+-10% rule) |
| missed orders, stranded robots, rule violations, time limits exceeded | 0 |
| slowest schedule() / replan() | 13.0 s (limit 30) / 3.11 s (limit 5) |
| runtime | 47 min 30 s, plus 3 min 46 s for the lecturer's baseline |

Against the earlier results in `../../plans_d_27_12/`, same seeds:

| seeds | earlier version | earlier mean | IPC mean | change | identical days |
|---|---|---|---|---|---|
| 8001-8100 | d17v6r2 (the final version) | 10,037 | 10,104 | +0.7% | 73 of 100 |
| 8101-8200 | d17v4r2 (the log: same as d17v6 with 3 robots) | 10,751 | 10,678 | -0.7% | 76 of 100 |

Neither difference is larger than the noise. replan() ran for 2.9 s or more (its search stops at about 3 s) in 95 of 14,993
calls, on 65 days; the cost of those days can change from run to run.

Files, in `data/`: `IPC_per_seed.csv` (every day), `IPC_summary.json`, `IPC_bench_report.txt` (bench.py report), `IPC_run.log`,
`IPC_calibration.txt` (choice of the worker count). The database is `project/stage2/bench/results.db` (not in git), where the
calibration runs have the tags `IPC_cal_*`.
