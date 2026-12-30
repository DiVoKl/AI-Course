# Oracle on tiny days (2 robots, 5 orders)

Oracle: `my_oracle_b.py` (Dmitry). It tries every permutation of the 5 orders cut at every place into the 2
robots' lists (5! x 6 = 720 plans) and scores each with `ctx.simulate` (real cost, including charger queues).
**Assumption:** one fixed charging rule – the template's `try_order`, which for each order picks the charging option
that is cheapest *for that order alone* (greedy). So the oracle is exact over assignments and orders, not over charging.

Commands (from `project/stage2/our_stage2`):
```
python ../../../teachers/stage2/grader_b.py team09_b.py --tiny --seeds 1 2 3 4 5 6 7 8 9 10 --oracle my_oracle_b.py
python ../../../teachers/stage2/grader_b.py <copy with CHARGER_MARGIN = False> --router team09.py --tiny --seeds 1 ... 10 --oracle my_oracle_b.py
```

| tiny day | oracle | ours (final, margin on) | ratio | ours, margin off | ratio |
|---|---|---|---|---|---|
| 1 | 353.65 | 351.80 | **0.995 (beats)** | 353.65 | 1.000 |
| 2 | 256.75 | 256.75 | 1.000 | 256.75 | 1.000 |
| 3 | 345.45 | 345.45 | 1.000 | 345.45 | 1.000 |
| 4 | 360.70 | 387.25 | 1.074 | 360.70 | 1.000 |
| 5 | 366.30 | 366.90 | 1.002 | 378.80 | **1.034** |
| 6 | 288.75 | 288.75 | 1.000 | 288.75 | 1.000 |
| 7 | 272.10 | 282.85 | 1.040 | 272.10 | 1.000 |
| 8 | 330.30 | 339.45 | 1.028 | 330.30 | 1.000 |
| 9 | 370.80 | 373.45 | 1.007 | 370.80 | 1.000 |
| 10 | 265.90 | 274.05 | 1.031 | 265.90 | 1.000 |
| total | 3,210.7 | 3,266.7 | +1.7% | 3,223.2 | +0.4% |

## What we learn (`tiny_explain.txt`)

1. **The search itself is (almost) exact on tiny days**: with the oracle's charging rule (margin off) it finds the
   oracle's optimum on 9 of 10 days.
2. **Why we beat the oracle on day 1:** CHARGER_MARGIN forbids some of the template's charging choices, which forces
   other ones (e.g. robot 1 charges at 2 and 24 first, then stops at 49 and 26). Lateness is 0 in both plans, but
   ours does 37 s less work (7,036 vs 7,073). The oracle never tries a charging choice that is worse for one order
   but better for the whole sequence – this is the assumption it does not cover.
3. **Why the margin costs on days 4, 7, 8, 10:** the same restriction removes the charging option that the best plan
   needs. On tiny days (2 robots, few chargers) this costs +1.3% in total; on the 26 full-size days of step 4 the
   margin was within noise (-1.3% static, +1.9% dynamic). We keep the margin (decided in step 4); the grading days
   are full-size.
4. **Day 5 (margin off, x1.034) is a search failure, not an estimate problem:** our plan is the oracle's plan with
   the two robots' lists swapped. Our own estimate rates the oracle's plan better (366.30 vs 378.80, exact here –
   no queues), but reaching it needs 2-3 single-order moves through worse plans, which the annealing does not make.
   Proposed fix for step 3: a "cross-exchange" move (swap the tails of two robots' lists; cut at 0 = swap whole lists).

## Follow-up: cross-exchange move (step 3 change, triggered by day 5)

Tiny day 5: 378.80 -> 366.30 (= oracle) with margin off; 366.90 -> 366.30 with margin on; the other 9 tiny days are
unchanged (`tiny_oracle_cross.txt`). On full days it helps static days (-4.6% / -6.1% over 13 days, 2 rng runs) and
hurts dynamic days (+14% / +3.7%, 3 rng runs), so it is used on static days only (`cross_*.txt`, `final_public.txt`).
