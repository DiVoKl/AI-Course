# AI course project – Team 09

A delivery-robot project in three stages:

- **Stage 1, the router:** finds the fastest route for one robot with a limited battery (A*).
- **Stage 2, the scheduler:** decides which robot delivers which order, and when it charges (simulated annealing).
- **Stage 3, the prediction:** learns from past days which orders will be late, and helps the scheduler with it.

## Status (30.12.2026)

| part | state |
|---|---|
| stage 1 | handed in, break reports done |
| stage 2 solution | final version since 27.12: reserve fix, low-energy routes, fast orders first; promise 90% (`CONTRACT`) |
| stage 2 grader results | run 27.12 with the final code: 0 errors, nothing missed or stranded, promise met (109% on the hidden days); `project/stage2/our_stage2/results/final_27_12/` |
| stage 2 papers | updated 27.12; sources in [`docs/`](docs/README.md#stage-2). The submission folder with the PDFs was deleted on 30.12; to get it back: `git checkout af2b0a9 -- docs/stage2/submission` |
| stage 2 on many days | 4,000 day-runs on three computers, 0 failures: [results](docs/stage2/our_stage2/final_results/) |
| stage 3 | in progress, final hand-in 10.01.2027: [tasks](docs/stage3/our_stage3/TASKS.md), [`project/stage3/our_stage3/`](project/stage3/our_stage3/README.md) |

## Where to start

| you want | go to |
|---|---|
| the solutions | stage 1 [`team09.py`](project/stage1/our_stage1/team09.py) · stage 2 [`team09_b.py`](project/stage2/our_stage2/team09_b.py) with its router [`team09.py`](project/stage2/our_stage2/team09.py) · stage 3 [`team09_c.py`](project/stage3/our_stage3/team09_c.py) |
| how it works | [stage 1 design](docs/stage1/our_stage1/DESIGN.md), [stage 2 design](docs/stage2/our_stage2/DESIGN.md) |
| what is left to do | [`CURRENT_PLAN.md`](docs/CURRENT_PLAN.md) |
| every decision in plain words | [`DECISIONS.md`](docs/stage2/our_stage2/DECISIONS.md) |
| what we tested and why we decided it | [`LOG_B.md`](docs/logs/LOG_B.md) |
| all documents | [`docs/README.md`](docs/README.md) |

## Folders

| folder | what is inside |
|---|---|
| [`docs/`](docs/README.md) | our documents: plan, logs, and the papers of each stage |
| [`teamwork/`](teamwork/README.md) | our work with teams 08 and 10: break reports and answers, by stage |
| [`teachers/`](teachers/README.md) | the lecturer's files, by stage; do not change them |
| `project/stage1/our_stage1/` | our router, its tests and oracle |
| `project/stage2/our_stage2/` | our scheduler; `results/` grader results and replays, `tools/` test tools, [`measurements/`](project/stage2/our_stage2/measurements/README.md) raw output |
| `project/stage2/bench/` | test bench: runs any version on many days and compares the costs |
| `project/stage2/backups/` | `fix_router2/`: the final version without fast orders first; `b12_b6/`: the version before 16.12 |
| `project/stage2/experiments/` | the script that wrote our December backup |
| [`project/stage3/our_stage3/`](project/stage3/our_stage3/README.md) | our late-order prediction, its tools and measurements |

## Run it

On Windows, with Python 3:

```
cd project/stage2/our_stage2
py ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3 --out results/results_team09_b_public.json
```

More commands are in the [stage 2 README](docs/stage2/our_stage2/README.md).
