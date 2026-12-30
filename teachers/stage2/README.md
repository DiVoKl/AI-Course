# Delivery robots - project part B (student package)

A whole fleet of robots, a whole day of orders. Your part A router drives every robot.
The full instructions are in the project document (Hebrew). This page is the quick start.

## Quick start (10 minutes)

1. Unzip this folder and copy your **part A solution** (for example `team07.py`) into it.
2. Make your part B file from the template, and tell it the name of your part A file:

        copy team_b_template.py team07_b.py          (macOS/Linux: cp team_b_template.py team07_b.py)
        open team07_b.py and change   PART_A_FILE = "team00.py"   to   PART_A_FILE = "team07.py"

3. Run it and WATCH it:

        py grader_b.py team07_b.py --seeds 1 --show

   A replay opens in your browser: robots driving, batteries, chargers, orders, and the numbers of your AI part.
   The template already works - it is a simple greedy scheduler (the "baseline"). Your job is to beat it.

4. Look at your own part A router searching (optional, but fun):

        py show_route.py team07.py --seed 1007 --query 0

## What the output means

The project document has a section that explains every line the grader prints and every symbol in the replay
("how to read the results"). Read it once before you start changing code.

## All commands

    py grader_b.py team07_b.py                          public days 1 2 3, static and dynamic
    py grader_b.py team07_b.py --seeds 1007 --show      your personal day (team 7) + replay
    py grader_b.py team07_b.py --size hidden --seeds 77 bigger days, like the grading days
    py grader_b.py team07_b.py --mode static            only static days
    py grader_b.py team07_b.py --runs 5                 5 runs, different random seeds: mean and spread
    py grader_b.py team07_b.py --predictions predictions_b.json
    py grader_b.py team07_b.py --tiny --seeds 1 2 3 --oracle my_oracle_b.py
    py grader_b.py faulty_scheduler.py --router team07.py --seeds 1 2 3 --show     (bug hunt)
    py break_it_b.py other_team_b.py --tries 30                                    (peer breaking)

## Files

| file | what it is |
| --- | --- |
| `team_b_template.py` | START HERE: a working baseline scheduler. Copy it and improve it. |
| `grader_b.py` | runs your scheduler on days, checks it, reports, and (`--show`) makes the replay |
| `show_route.py` | replay of ONE part A route, including what your search looked at |
| `faulty_scheduler.py` | the baseline with one hidden bug (bug hunt) |
| `oracle_b_template.py` | start of your exact oracle for tiny days |
| `break_it_b.py` | tries to break another team's scheduler |
| `predictions_b_example.json` | the format of the predictions file |
| `campus.py`, `fleet.py`, `engine.py`, `validate_b.py`, `replay.py`, `baseline_b.py` | the world, the day, the simulator, the checker, the viewer, the official baseline. Do not edit. |
| `reference_b.json`, `part_a_reference.json` | best-known costs (part B) and part A queries. Do not edit. |

Requires Python 3.8+. No packages to install. Runs on Windows, macOS and Linux (`py` on Windows, `python3` elsewhere).
The replay is a single .html file: double-click it to open it again later.
