# AI course project – Team 09

A delivery-robot project in two stages:

- **Stage 1, the router:** finds the fastest route for one robot with a limited battery (A*).
- **Stage 2, the scheduler:** decides which robot delivers which order, and when it charges (simulated annealing).

## Status (27.12.2026)

| part | state |
|---|---|
| stage 1 | handed in, break reports done |
| stage 2 solution | final version since 27.12: reserve fix, low-energy routes, fast orders first; promise 90% (`CONTRACT`) |
| stage 2 grader results | run 27.12 with the final code: 0 errors, nothing missed or stranded, promise met (109% on the hidden days); `stage2/our_stage2/results/final_27_12/` |
| stage 2 papers | sources updated 27.12, **PDFs still to be built**; the final code and the break reports are in [`docs/stage2/submission/`](docs/stage2/submission/); checklist: [`SUBMISSION_CHECKLIST.md`](docs/stage2/our_stage2/SUBMISSION_CHECKLIST.md) |

## Where to start

| you want | go to |
|---|---|
| the stage 1 solution | [`stage1/our_stage1/team09.py`](stage1/our_stage1/team09.py) |
| the stage 2 solution | [`stage2/our_stage2/team09_b.py`](stage2/our_stage2/team09_b.py), with its router [`team09.py`](stage2/our_stage2/team09.py) |
| how it works | [stage 1 design](docs/stage1/our_stage1/DESIGN.md), [stage 2 design](docs/stage2/our_stage2/DESIGN.md) |
| what is left to do | [`docs/CURRENT_PLAN.md`](docs/CURRENT_PLAN.md) |
| what we hand in, and every decision in plain words | [`SUBMISSION_CHECKLIST.md`](docs/stage2/our_stage2/SUBMISSION_CHECKLIST.md), [`DECISIONS.md`](docs/stage2/our_stage2/DECISIONS.md) |
| what we tested and why we decided it | [`TEST_LOG_BY_THEME.md`](docs/stage2/our_stage2/TEST_LOG_BY_THEME.md) |

## Folders

| folder | what is inside |
|---|---|
| `docs/` | all documents, in the same folders as the code |
| `stage1/our_stage1/` | our router, its tests and oracle |
| `stage1/break_report_on_team10/` | our attempt to break team 10's router |
| `stage1/break_report_from_team08/`, `stage1/answer_to_team08/` | team 08's report on our router, and our answer |
| `stage2/our_stage2/` | our scheduler; `results/` grader results and replays, `tools/` test tools, `measurements/` raw output |
| `stage2/bench/` | test bench: runs any version on many days and compares the costs |
| `stage2/backups/` | `fix_router2/`: the final version without fast orders first; `b12_b6/`: the version before 16.12 |
| `stage2/experiments/` | the script that wrote our December backup; the test files of the rejected plans were deleted on 27.12 |
| `stage1/teachers_stage1/`, `stage2/teachers_stage2/` | the lecturer's files; do not change them |

## Run it

On Windows, with Python 3:

```
cd stage2/our_stage2
py ../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3 --out results/results_team09_b_public.json
```

More commands are in the [stage 2 README](docs/stage2/our_stage2/README.md).
