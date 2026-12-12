# Team 09 – part B working folder

| file | what it is |
|---|---|
| `team09_b.py` | our scheduler (simulated annealing over each robot's order list) – the submission file |
| `team09.py` | our part A router (stage 1 solution + returns `None` when there is no route, so part B sees "no route", not an invalid plan) |
| `my_oracle_b.py` | exact oracle for tiny days (every split x every order, template charging rule) |
| `proto_b.py` | the earlier prototype used for the predictions. History only: it imports `try_order`/`greedy` from the template-based `team09_b.py`, which the current file no longer has |
| `predictions_b.json` | the predictions we submitted on 09.12 (2,200 / 2,500 / 1,000 / 13,000 / 13,000 / 27,000) |
| `predictions_b_v1.json` | an older draft (2,900 / 1,300 / 12,000) – matches the table in the notes, NOT what we submitted |
| `PREDICTIONS_NOTES.md` | our notes from 05.12 explaining the draft numbers |
| `results_*.json`, `replay_*.html` (this folder) | grader runs from 12.12 (Dmitry) |
| `measurements/*.txt`, `measurements/results_proto_b.json` | prototype-era logs (before the current scheduler) |
| `measurements/v2/` | step 2: current scheduler, public days x3 runs, hidden-size static days |
| `measurements/diag/` | diagnosis of hidden day 3 (static) – see `hidden3_diagnosis.md` |
| `measurements/step4/` | step 4: replan reliability and cost |
| `tools/diag_day.py` | test tool: rebuilds a static day, compares our estimate with the simulator per order |
| `tools/event_test.py` | test tool: injects events the grader does not generate (unknown kind, world_change ...) |

The official course files stay untouched in `../teachers_stage2/`. There is no need to copy them: run the grader
from there, with this folder as the current directory (the grader finds `team09.py` next to `team09_b.py`):

```
cd stage2/our_stage2
python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3                       # public days 1-3, static + dynamic
python ../teachers_stage2/grader_b.py team09_b.py --size hidden --mode static --seeds 77
python ../teachers_stage2/grader_b.py team09_b.py --seeds 1 --show                   # + visual replay in the browser
python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios all --baseline
```

(Windows: `py` instead of `python` also works.)
