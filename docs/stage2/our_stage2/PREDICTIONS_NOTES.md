# Team 09 – Part B predictions (written 05.12.2026, before the final solution)

**This is the draft of 05.12.** The submitted file `predictions_b.json` (09.12) has 2,500 / 1,000 / 13,000 for 2 static, 3 static
and 1 dynamic, because the code was updated in between. All numbers are the **official cost** we expect our *final* scheduler to get
on public days 1–3 (one grader run, default seed). Lower is better.

## What we measured before predicting

| Day | Baseline (template + our router) | Best known | Prototype (`proto_b.py`), 3 runs: mean (min–max) | **Prediction** |
|---|---|---|---|---|
| 1 static  | 4,687  | 2,070 | 2,170 (2,039–2,432)   | **2,200** |
| 2 static  | 8,558  | 2,495 | 3,061 (2,495–3,370)   | **2,900** |
| 3 static  | 2,645  | 976   | 1,430 (962–2,302)     | **1,300** |
| 1 dynamic | 13,200 | –     | 14,036 (no spread)    | **12,000** |
| 2 dynamic | 33,247 | –     | 13,144 (11,991–13,734)| **13,000** |
| 3 dynamic | 55,308 | –     | 28,458 (no spread)    | **27,000** |

Extra check at grading size (hidden day 77, static): baseline 14,547, prototype 8,600, best known 6,790
→ prototype got 77% of the way, using 24 s of the 30 s limit.

Logs (exact grader output): [`project/stage2/our_stage2/measurements/predictions_05_12/`](../../../project/stage2/our_stage2/measurements/predictions_05_12/):
`baseline_public.txt` and `baseline_hidden77_static.txt` (baseline), `proto_static_runs3.txt`, `proto_dynamic_runs3.txt` and
`proto_hidden77_static.txt` (prototype). Commands used:

```
py grader_b.py ../ourstage/team09_b.py                                   # baseline, public days 1-3
py grader_b.py proto_b.py --mode static  --runs 3                        # prototype, spread
py grader_b.py proto_b.py --mode dynamic --runs 3
py grader_b.py proto_b.py --size hidden --mode static --seeds 77
```

## Where each number comes from (one sentence each)

- **1:static = 2,200** – the prototype's 3-run mean was 2,170; we expect the final search to be about as good but
  more stable, so we round up slightly instead of betting on the best run (2,039).
- **2:static = 2,900** – the prototype's mean was 3,061 but one run hit the best known (2,495), so with restarts and
  a better evaluation we expect to land between the two.
- **3:static = 1,300** – the prototype's mean was 1,430 with a large spread (962–2,302); one bad run drives the mean,
  and making the search more stable should remove most of it.
- **1:dynamic = 12,000** – the prototype was 6% *worse* than the baseline here (14,036 vs 13,200), because replan
  only re-runs the static search; we plan to fix that, so we predict ~10% better than the baseline.
- **2:dynamic = 13,000** – the prototype was already 60% better than the baseline (mean 13,144), so we predict
  about the same.
- **3:dynamic = 27,000** – the prototype was 48% better than the baseline (28,458); we expect a small extra gain
  from better replan, since lateness of urgent orders is most of the cost.

## Main assumptions (to check against the measurements at the end)

1. Lateness is most of the cost: on the baseline, day 1 static was 3,433 lateness + 1,254 work. Most of the
   improvement comes from reordering orders, not from saving driving.
2. The final static search will be at least as good as the prototype (simulated annealing over per-robot order
   lists, charging derived by `try_order`).
3. Dynamic days are less predictable: the simulator does not know future orders or breakdowns, so `ctx.simulate`
   is optimistic during the day. These are the predictions most likely to be more than 30% off.

## Found on the way

- Our Part A router returned `[]` for "no route" (Part A required it never return None). In Part B that counts as
  an invalid plan: **215–295 router ERRORS per day**. Fixed in `stage2/ourstage/team09.py` by returning `None` for
  unreachable goals (`[]` stays for start == goal). After the fix: 0 ERRORS on every day.
