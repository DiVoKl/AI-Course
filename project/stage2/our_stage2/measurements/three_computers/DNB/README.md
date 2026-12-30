# DNBRES: the notebook's runs, days 8000-8499 (28.12 and 30.12.2026)

Final version, **hidden-size** days, static and dynamic, 1,000 runs, two at a time. Added from two zips named `DNBRES_30_12.zip` on 30.12.
Report: [`DNBRES.md`](../../../../../../docs/stage2/our_stage2/final_results/DNBRES.md). Lost days: [`LOST_DAYS.md`](../../../../../../docs/stage2/our_stage2/final_results/LOST_DAYS.md).

**Not the same kind of days as `DPC/` and `IPC/`:** those are **public-size**, dynamic only. The same seed is a different day there, so costs cannot be
compared day by day. *Lost* here means dearer than the baseline by any amount; in DPC and IPC it means by more than 10%.

| where | what |
|---|---|
| [`SUMMARY.md`](SUMMARY.md) | results and main lessons on one page |
| `DNBRES_per_seed.csv`, `DNBRES_summary.json` | one row per run, and the summary |
| `DNBRES_lost_days_reruns.csv` | the 7 lost days, 4 more times each |
| `DNBRES_worker_test.csv` | test with 1, 4, 7, 13 and 20 runs at a time |
| `run_folder/DNBRES/results.db` | all 1,000 runs with orders, replans and events |
| `run_folder/DNBRES_lost/`, `DNBRES_test/`, `archive_1job/`, `test2/` | databases of the reruns and tests |
| `run_folder/watch/` | comparison with the baseline, reasons of the lost days |
| `../DNB_first_check/` | first check, 18 day-runs, 3 times |

**Left out of the zip's `run_folder/`:** `our_stage2/`, `teachers_stage2/` and three copies of `bench.py`. They are the same as in this project. The scripts
expect the notebook's folder `stage2/check/dnb_run/`, so they do not run from here without changing paths.
