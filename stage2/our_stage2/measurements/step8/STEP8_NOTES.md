# Step 8 – CONTRACT measurements

Commands (from `stage2/our_stage2/measurements/step8`):
```
python ../../../teachers_stage2/grader_b.py ../../team09_b.py --size hidden --mode static --seeds 1 2 3 4 5 77 78 --runs 3
python ../../../teachers_stage2/grader_b.py team09_b_slow_copy.py --router ../../team09.py --size hidden --mode static --seeds 1 2 3 4 5 77 78 --runs 3
```
`team09_b_slow_copy.py` = the final file with `SCHEDULE_MIN_LEFT = 17.5`: the search stops after ~12.5 s instead of
~25 s, i.e. a grader machine about 2x slower than ours.

Share of the way baseline -> best known, 7 hidden static days together (grader formula), per run:

| machine | run 0 | run 1 | run 2 | mean |
|---|---|---|---|---|
| ours (search ~20-25 s) | 106% | 103% | 97% | 102% |
| 2x slower (search ~12.5 s) | 58% | 60% | 66% | 61% |

Per day (normal): 1: 90-98%, 2: 99-112%, 3: 60-76%, 4: 94-100%, 5: 83-105%, 77: 102-130%, 78: 102-107%.
Per day (slow): 2: 7-60% and 5: 20-64% collapse; 3: 21-93%.
0 stranded / missed / warnings / violations in all 42 runs.

Why the slow machine hurts so much: the annealing temperature falls with the iteration number; when the CPU guard
stops a restart early it stops "hot" (no low-temperature refinement), and the last restarts do not run at all.
