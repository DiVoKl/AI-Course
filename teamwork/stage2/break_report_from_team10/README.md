# Team 10's break of our scheduler

Two dynamic days on which we never delivered one order: day 7173 (order 17) and day 7337 (order 15). Fixed on 27.12: [log, 3.9](../../../docs/logs/LOG_B.md). Our answer: [`answer_to_team10/`](../answer_to_team10/).

| file | what it is | name until 30.12 |
|---|---|---|
| `break_report_7173.json`, `break_report_7337.json` | the problem that was found | `replay_team09_b_public_7173_custom.html`, `replay_team10_b_public_7337_custom.html` |
| `break_log_7173.txt`, `break_log_7337.txt` | output of `break_it_b.py` | `break_report_b.json`, `replay_team09_b_public_7337_custom.html` |
| `results_team09_7173.json`, `results_team09_7337.json` | grader results of our scheduler | `results_team09_b.json`, `check_reserve.py` |
| `results_team09_7173_repeat.json` | a second result of ours on day 7173 | `results_team10_b.json` |
| `results_team10_7173.json`, `results_team10_7337.json` | grader results of team 10's scheduler | `break (1).log`, `reproduce.py` |
| `results_team10_with_our_router_7173.json` | team 10's scheduler with our router: the router is not the reason | `results_repeat_team09_b.json` |
| `replay_team09_7173.html`, `replay_team09_7337.html` | replays of our days | `replay_team10_b_public_7173_custom.html`, `results_team09_b (3).json` |
| `replay_team10_7173.html`, `replay_team10_7337.html` | replays of their days | `results_control.json`, `results_team10_b (4).json` |
| `reproduce.py` | script that repeats the comparison | `Team10_Break_Team09.pdf` |
| `check_reserve.py` | script that checks the battery reserve | `route_check.txt` |

The files arrived with mixed-up names, so on 30.12 each one was named after its content. The contents are unchanged. **Missing:** team 10's report itself (PDF); the file with that name was a script.
