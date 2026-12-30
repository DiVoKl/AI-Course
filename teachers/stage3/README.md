# Delivery robots - project part C: will this order be late? (student package)

Your robots now work on REAL days: at some times and places they are slower than the map says, it sometimes
rains, and some buildings have slow elevators. Nobody gives you these rules - you have the history of 50 past
days on your own campus. You build a model that predicts, when an order arrives, whether it will be late, and
you use it in your scheduler. The full instructions are in the project document (Hebrew).

## Quick start (10 minutes)

1. Unzip this folder. Copy your part A file (e.g. `team07.py`) into it.
2. `copy team_c_template.py team07_c.py`, open it and set `PART_A_FILE = "team07.py"`.
3. Run it:

        py grader_c.py team07_c.py
        py grader_c.py team07_c.py --part system --show       (with a visual replay)
        py grader_c.py team07_c.py --part tools                (tests YOUR split_by_day and choose_threshold)

   The template works but is weak on purpose: its model is a simple rule, its threshold is not chosen, and its
   split_by_day / choose_threshold are placeholders that FAIL the tools test. Writing those two is your job.
4. For the models you need scikit-learn:   `py -m pip install scikit-learn numpy`
   (The grader and the template do NOT need it.)

## Files

| file / folder | what it is |
| --- | --- |
| `team_c_template.py` | START HERE: model + threshold + monitor + scheduler, all working and simple |
| `grader_c.py` | checks your model, your system (with/without the model) and your monitor, on practice data |
| `faulty_model.py` | a model that looks excellent in its own validation and fails for real (bug hunt) |
| `history/history_<campus>.csv` | 50 past days of your campus: features of every order + what happened |
| `realdays/<campus>_<day>.json` | delay tables of 6 practice real days - for the GRADER only (to test your system) |
| `monitor/monitor_<campus>_normal.csv`, `..._drift.csv` | feature rows of a normal week and of a week with drift |
| `features_c.py` | the list and definition of the features (read it!) |
| `world_c.py`, `runner_c.py`, `engine.py`, `fleet.py`, `campus.py`, `validate_b.py`, `replay.py`, `baseline_b.py` | the real day, the separate process for your code, the simulator, the checker, the viewer, the part B baseline. Do not edit. |
| `predictions_c_example.json` | the format of the predictions file |

Your code (`teamNN_c.py`) may not read the data folders itself: it gets all its data from the grader
(`train(rows)`, `predict_proba(model, row)`, `monitor(model, rows)`). The grader runs your code in a copy of your
folder WITHOUT `history/`, `realdays/` and `monitor/` - here and in the hidden grading. Your own analysis scripts
and `tests_c.py` may read them.

Your campus is 1000 + your team number (team 7 -> `history_1007.csv`). Public campuses 1, 2, 3 are there too.
Requires Python 3.8+. Runs on Windows (`py`), macOS and Linux (`python3`).
