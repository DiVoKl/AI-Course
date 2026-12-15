# Diagnosis: why v2 got only 62% of the way on hidden day 3 (static)

Tool: `tools/diag_day.py` (rebuilds the day like the grader, runs `team09_b.schedule`, compares our estimate
with the simulator order by order, and splits the work). Outputs in this folder.

| run | rng seed | estimate of chosen plan | simulated cost | lateness | work×0.05 | charger queues |
|---|---|---|---|---|---|---|
| grader run 0 (step 2) | 3000 | – | 2,579 | – | – | 1,533 s |
| diag run 0 | 3000 | 1,990 | 2,416 | 449 | 1,967 | 1,255 s |
| diag run 1 | 3001 | 1,861 | 1,882 | 24 | 1,858 | 1,209 s |
| diag run 2 | 3002 | 1,869 | 1,890 | 21 | 1,869 | 1,472 s |
| diag run 0, 3x budget (66 s) | 3000 | 1,870 | 1,912 | 42 | 1,870 | 454 s |

Best known: 1,869. Baseline: 3,760.

Per-restart view of the bad run (`hidden3_run0_restarts.txt`):

| candidate | estimate | simulated |
|---|---|---|
| greedy start | – | 3,760 |
| restart 0 | 1,896 | 2,711 |
| restart 1 | 1,901 | 3,273 |
| restart 2 | 1,927 | 3,142 |
| restart 3 (cut by the 25 s guard after 16,384 iterations) | 1,990 | 2,416 ← chosen |

## Findings

1. The day is not hard: two other seeds reach 1,882 and 1,890, essentially the best known.
2. The cause is the estimate's blind spot: it ignores charger queues (robots compete for the same chargers).
   On the bad seed three restarts converged to plans whose estimate is excellent (1,896-1,927) but whose real
   cost is 815-1,372 higher, because several robots arrive at the same charger at the same time.
3. The final `ctx.simulate` choice protects us only among 5 candidates; when most of them are queue-heavy,
   the best of the 5 can still be poor.
4. Charging itself is not wasteful: ~30% of the work is charging, but the battery left at the end of the day
   is only 94-124 units (564-744 s, ~2% of the cost). Charging "to full" is not the problem.
5. Not reproducible at hidden size: the search stops on the clock (25 s guard), so the same seed gave 2,579 in
   the grader and 2,416 in this tool.

## Possible remedies (step 3 - not applied yet)

- (a) Keep a pool of the best ~20-30 *different* plans seen during the search (by estimate) and choose among
  them with `ctx.simulate`. Cheap, keeps the approach; needs the cost of one simulate at hidden size.
- (b) Make the estimate aware of charger conflicts (e.g. a penalty when two robots' charging intervals at the
  same charger overlap). Attacks the cause, but breaks the "each robot independent" delta evaluation.
