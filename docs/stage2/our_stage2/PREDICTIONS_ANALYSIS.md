# Predictions vs measurements (team 09, part B)

- **Predictions:** `predictions_b.json`, submitted on 09.12.2026, before the final scheduler.
- **Measurement:** the final `team09_b.py`, official grader run of 19.12.2026 (the handed-in `results/` files;
  the same numbers as the runs of 17.12 and 18.12, except day 1 dynamic: 9,455 then):

```
py grader_b.py team09_b.py --seeds 1 2 3 --predictions predictions_b.json
```

## The result

| day | predicted | measured | measured / predicted | verdict |
|---|---|---|---|---|
| 1 static | 2,200 | 1,978 | 0.90 | within 30% |
| 2 static | 2,500 | 2,313 | 0.93 | within 30% |
| 3 static | 1,000 | 940 | 0.94 | within 30% |
| 1 dynamic | 13,000 | 7,019 | **0.54** | **off by more than 30%** |
| 2 dynamic | 13,000 | 11,551 | 0.89 | within 30% |
| 3 dynamic | 27,000 | 8,537 | **0.32** | **off by more than 30%** |

Every day is cheaper than we predicted. **The reason is updates in the code:** we predicted from the prototype (05.12), and the
scheduler was improved after that.

## Where the predictions came from

From 3 runs of the prototype (static means 2,170 / 3,061 / 1,430, best runs 2,039 / 2,495 / 962; dynamic means 14,036 / 13,144 /
28,458). We expected the final version to be "about as good as the prototype, a little better after fixing `replan()`".

## The gaps over 30%: day 3 dynamic (27,000 -> 8,537) and day 1 dynamic (13,000 -> 7,019)

- **The wrong assumption:** that lateness on dynamic days mostly cannot be avoided, because orders arrive late and robots break
  down. So we expected only a small gain from a better `replan()`.
- **What it really was:** robots committed too early. The plan sent a robot to a pickup long before the release, and it waited
  there. `replan()` cannot change the task a robot is doing, so the waiting robot could not take an urgent order.
- **How we found out:** on day 1 dynamic we compared every order with the baseline. Robot 0 stood at building 46 from t = 0 to
  t = 4,080, 68 minutes, waiting for order 9, while orders 5 and 7 needed a robot nearby
  (`measurements/replan_reliability/day1_dynamic_ours_vs_baseline.txt`).
- **The update in the code:** a penalty for every second a robot would wait at a pickup. The same code with and without it
  (`measurements/replan_reliability/tune_wait_penalty.txt`, 12.12):

| day | without the penalty | with it (0.1) |
|---|---|---|
| 1 dynamic | 14,036 | 6,997 |
| 3 dynamic | **28,458** | **5,641** |

Without the penalty, day 3 costs 28,458, within 6% of our prediction, and day 1 costs 14,036, within 8% of it. So the predictions
fitted the code we had then, and this one update explains both gaps.

## Why a single dynamic day still moves

Later updates were chosen on 100-140 days, not on these three. They are better or equal in total, but move single days both ways:

| day | 15.12, before B12 + B6 | B12 + B6 | final (+ B5 + B8 + B4) |
|---|---|---|---|
| 1 dynamic | 7,995 | 11,816 | 9,455 (17-18.12), 7,019 (19.12) |
| 2 dynamic | 9,808 | 15,649 | 11,551 |
| 3 dynamic | 5,922 | 5,004 | 8,537 |

Even the same final code moves: day 1 dynamic gave 9,455 in four runs and 7,019 in two (19.12), and 3,361 to 7,019 over 5 runs with
other random numbers (test log, section 2), because `replan()` stops on the clock. So "day 2 dynamic is within 30%" is partly luck. What we learned: a prediction for one dynamic day needs a range, not one number.

## The older draft

`PREDICTIONS_NOTES.md` (05.12) explains an earlier draft with 2,900 / 1,300 / 12,000 for 2 static, 3 static and 1 dynamic. The
submitted file has 2,500 / 1,000 / 13,000. The team confirmed on 17.12: the numbers were changed because the code was updated in between.
