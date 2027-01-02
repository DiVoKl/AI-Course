# Team 09 - part C working folder

| file | what it is |
|---|---|
| `predictions_c_team09.json` | the predictions to hand in by 31.12.2026 |
| `team09_predictions_c.pdf` (source `PREDICTIONS_NOTES.html`) | how we got the three numbers |
| `team09_c.py`, `team09.py` | our part C file and the router it uses; `monitor()` is not written yet |
| `baseline_b.py`, `features_c.py`, `world_c.py` | unchanged copies of the course files that `team09_c.py` or our tools need |
| `tools/` | our measuring scripts (they read the course data; `team09_c.py` does not) |
| `measurements/` | their raw output, and the grader run of 28.12 |

Run, from this folder (`py` on Windows): `py ../../../teachers/stage3/grader_c.py team09_c.py`

Tools: `compare_models.py`, `choose_final.py own 60`, `set_threshold.py`, `system_test.py <out.json> 1009`,
`more_days.py <days.json> <orders.json>`, `system_report.py <days.json>`.

Left for 10.01.2027: `monitor()`, `tests_c.py`, the design document and the bug-hunt report. All tasks: [`TASKS.md`](../../../docs/stage3/our_stage3/TASKS.md).
