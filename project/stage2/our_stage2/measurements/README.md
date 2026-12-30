# Raw results of stage 2

What each run says is in the logs: [`LOG_B.md`](../../../../docs/logs/LOG_B.md) by theme, [`LOG_A.md`](../../../../docs/logs/LOG_A.md) as handed in.

## The final version on three computers, in `three_computers/`

| folder | what is inside | report |
|---|---|---|
| [`DPC/`](three_computers/DPC/DPC_SUMMARY.md) | Dima's PC, public-size dynamic days 7000-8499 | [`DPCRES.md`](../../../../docs/stage2/our_stage2/final_results/DPCRES.md) |
| [`IPC/`](three_computers/IPC/IPC_README.md) | Igal's PC, the same days | [`IPCRES.md`](../../../../docs/stage2/our_stage2/final_results/IPCRES.md) |
| [`DNB/`](three_computers/DNB/README.md) | the notebook, hidden-size days 8000-8499, static and dynamic | [`DNBRES.md`](../../../../docs/stage2/our_stage2/final_results/DNBRES.md) |
| `DNB_first_check/` | the notebook, 18 day-runs of the grader, 3 times (28.12) | the same |
| `loss_reasons/` | script and table behind the reasons for the lost days | [`LOSS_REASONS.md`](../../../../docs/stage2/our_stage2/final_results/LOSS_REASONS.md) |

## Behind the papers

| folder | what is inside |
|---|---|
| `test_log_27_12/`, `test_log_19_12/` | the tests of `LOG_A.md` with the final version, and with the version of 19.12 |
| `bench_16_12/` | cost per day of the version of 16.12 and the baseline on 140 days |
| `bug_hunt/` | runs of the faulty and the fixed scheduler |
| `predictions_05_12/`, `predictions_final/` | runs behind the predictions, and the run that checked them |

## Plans and checks, by date

| folder | what is inside |
|---|---|
| `plans_d_27_12/` | plans d1 to d17 and router2 (log 5.8) |
| [`plans_b15_c_27_12/`](plans_b15_c_27_12/README.md) | the rejected plans B15, C1 and C2 |
| `safety_16_12/` | unexpected events and harsh days |
| `v2/`, `diag/`, `replan_reliability/`, `oracle_tiny_days/`, `spread_stress_breakit/`, `promise/` | steps 2 to 8 of the first version (5-12.12); notes in [`docs/stage2/our_stage2/measurements/`](../../../../docs/stage2/our_stage2/measurements/) |
