# Promise (CONTRACT) measurements

Commands (from `project/stage2/our_stage2/measurements/promise`):
```
python ../../../../../teachers/stage2/grader_b.py ../../team09_b.py --size hidden --mode static --seeds 1 2 3 4 5 77 78 --runs 3
python ../../../../../teachers/stage2/grader_b.py team09_b_slow_copy.py --router ../../team09.py --size hidden --mode static --seeds 1 2 3 4 5 77 78 --runs 3
```
`team09_b_slow_copy.py` (removed 16.12, in git commit d063e0c) = the final file with `SCHEDULE_MIN_LEFT = 17.5`: the search stops after ~12.5 s instead of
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

## After the slow-machine fix (time-aware cooling + fair time split, team09_b.py change 10)

Fast-machine check: public days 1-3 give exactly the same costs as before (`timefix_public.txt`).

| machine | run 0 | run 1 | run 2 | mean |
|---|---|---|---|---|
| ours | 101% | 106% | 104% | 103% (before: 102%) |
| 2x slower | 75% | 73% | 63% | 70% (before: 61%) |

Slow machine per day: 1: 76-99%, 2: 85-106%, 3: 67-98%, 4: 88-94%, 5: 11-62%, 77: 26-66%, 78: 65-87%.
Days 5 and 77 still need more search time than half the budget gives them.

## Decision

Rule agreed before measuring: promise 0.75 only if the 2x-slower result is clearly above 75%, otherwise 0.5.
Slow machine 63-75% -> **CONTRACT = {"improve": 0.5}**. Expected points (of 25): 0.5 gives 18 at either speed;
0.75 gives 22 on a machine like ours but about a coin flip between 22 and 10 on a 2x slower one; 0.9 gives 25 or 10.
