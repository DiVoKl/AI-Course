# Predictions vs measurements (team 09, part B)

- **Predictions:** `predictions_b.json`, submitted on 09.12.2026, before the final scheduler.
- **Measurement:** the final `team09_b.py`, official grader run of 27.12.2026:

```
py grader_b.py team09_b.py --seeds 1 2 3 --predictions predictions_b.json
```

## The result

| day | predicted | measured | measured / predicted | verdict |
|---|---|---|---|---|
| 1 static | 2,200 | 1,466 | **0.67** | **off by more than 30%** |
| 2 static | 2,500 | 2,280 | 0.91 | within 30% |
| 3 static | 1,000 | 926 | 0.93 | within 30% |
| 1 dynamic | 13,000 | 10,075 | 0.78 | within 30% |
| 2 dynamic | 13,000 | 12,397 | 0.95 | within 30% |
| 3 dynamic | 27,000 | 8,828 | **0.33** | **off by more than 30%** |

Every day is cheaper than we predicted. **The reason is updates in the code:** we predicted from the prototype (05.12), and the
scheduler was improved after that.

## Where the predictions came from

From 3 runs of the prototype (static means 2,170 / 3,061 / 1,430, best runs 2,039 / 2,495 / 962; dynamic means 14,036 / 13,144 /
28,458). We expected the final version to be "about as good as the prototype, a little better after fixing `replan()`".

## The gap on day 1 static (2,200 -> 1,466)

- **The wrong assumption:** that the router is finished. We predicted from the prototype (mean 2,170) and expected only the search to improve.
- **What it really was:** the fastest route is not always the best one, because the battery it uses must be charged again. On this map the
  chargers are close, so our router now takes routes that need less battery (27.12).
- **How we know:** the same final code with these routes switched off (`LOW_ENERGY_ROUTES = False`) costs 1,744, within 30% of the prediction; with them 1,466.

## The gap on day 3 dynamic (27,000 -> 8,828)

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
fitted the code we had then, and this one update explains the gap.

## Why a single dynamic day still moves

Later updates were chosen on 100-200 days, not on these three. They are better or equal in total, but move single days both ways:

| day | 15.12, before B12 + B6 | B12 + B6 | + B5 + B8 + B4 (19.12) | final (27.12) |
|---|---|---|---|---|
| 1 dynamic | 7,995 | 11,816 | 7,019 | 10,075 |
| 2 dynamic | 9,808 | 15,649 | 11,551 | 12,397 |
| 3 dynamic | 5,922 | 5,004 | 8,537 | 8,828 |

Day 1 dynamic shows it best. Without our last update (fast orders first) it costs 5,365, with it 10,075, although that update saves 5% over 200 public days. And even
the same final code moves: 4,711 to 10,075 over 5 runs with other random numbers (test log, section 2). So "day 1 dynamic is within 30%" is partly luck.
What we learned: a prediction for one dynamic day needs a range, not one number.

## The older draft

`PREDICTIONS_NOTES.md` (05.12) explains an earlier draft with 2,900 / 1,300 / 12,000 for 2 static, 3 static and 1 dynamic. The
submitted file has 2,500 / 1,000 / 13,000. The team confirmed on 17.12: the numbers were changed because the code was updated in between.
