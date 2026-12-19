# Bench summary before the reset (2026-12-15)

Everything measured with `bench.py` until 15.12, kept here before `results.db` was erased. Runs used 4 days at a
time unless noted. Columns: days, total cost vs the current solution on the same days (averaged over repeats),
win / tie / loss vs the lecturer's baseline (tie = within 10%), longest schedule() / replan() in seconds.
Current solution = A4 + WAIT_PENALTY 0.05 (static reference: tag `static_only`, same static logic).

## Public static (seeds 8001-8100)

| tag | what | days | runs/day | vs current | W / T / L vs lecturer | schedule() max | replan() max |
|---|---|---|---|---|---|---|---|
| `old` | team09_scheduler.py before the static upgrade (commit 00fde7e) | 100 | 1 | +3.1% | 87 / 11 / 2 | 22.3 | 0.00 |
| `v3b` | test copy: no-margin variant on both modes | 100 | 1 | -0.1% | 87 / 13 / 0 | 25.2 | 0.00 |
| `static_only` | team09_scheduler.py with the static upgrade only (before A4) | 100 | 2 | +0.0% | 88 / 12 / 0 | 22.8 | 0.00 |
| `a1` | A1: future-order scorer, dynamic only | 20 | 1 | +2.6% | 18 / 2 / 0 | 25.0 | 0.00 |
| `b12` | plan B12: campus map + relaxed A* guess in the router, higher-battery route reuse | 100 | 1 | -0.3% | 88 / 12 / 0 | 17.5 | 0.00 |
| `b14` | plan B14: ruin-and-recreate move (1%) on the current solution | 100 | 1 | -0.2% | 89 / 11 / 0 | 25.1 | 0.00 |
| `b12_b14` | plans B12 + B14 | 100 | 1 | +0.6% | 88 / 12 / 0 | 25.1 | 0.00 |

Lecturer total on these days: 786467 (100 days).

## Public dynamic (seeds 8001-8100)

| tag | what | days | runs/day | vs current | W / T / L vs lecturer | schedule() max | replan() max |
|---|---|---|---|---|---|---|---|
| `old` | team09_scheduler.py before the static upgrade (commit 00fde7e) | 100 | 1 | +8.2% | 88 / 6 / 6 | 12.7 | 3.02 |
| `v3b` | test copy: no-margin variant on both modes | 100 | 1 | +1.5% | 89 / 7 / 4 | 15.0 | 3.08 |
| `static_only` | team09_scheduler.py with the static upgrade only (before A4) | 100 | 2 | +8.4% | 86 / 6 / 8 | 12.0 | 3.01 |
| `a1` | A1: future-order scorer, dynamic only | 100 | 2 | +11.9% | 87 / 4 / 9 | 24.7 | 5.36 |
| `a1b` | A1 fixed: time stop, 2-SE switch rule, drop unfittable scenarios, real pairs, scenarios by time | 100 | 1 | +9.0% | 89 / 4 / 7 | 22.4 | 3.98 |
| `testrun` | testrun 1: A4 (no-margin candidates on dynamic) judged by A1-fixed | 100 | 1 | +4.1% | 92 / 4 / 4 | 27.2 | 3.99 |
| `testrun` | testrun 2: A4 + R1 (no switch at the start of a dynamic day) | 100 | 1 | +4.2% | 90 / 4 / 6 | 11.4 | 2.59 |
| `current` | solution with A4 | 100 | 2 | +2.9% | 92 / 4 / 4 | 14.4 | 3.07 |
| `a6_wp000` | A6: WAIT_PENALTY = 0 | 100 | 1 | +59.7% | 74 / 11 / 15 | 11.5 | 2.89 |
| `a6_wp005` | A6: WAIT_PENALTY = 0.05 | 100 | 2 | +0.0% | 92 / 4 / 4 | 13.8 | 3.21 |
| `a6_wp020` | A6: WAIT_PENALTY = 0.2 | 100 | 1 | +1.2% | 91 / 4 / 5 | 12.7 | 3.05 |
| `a6_wp030` | A6: WAIT_PENALTY = 0.3 | 100 | 1 | +2.4% | 93 / 3 / 4 | 12.6 | 3.06 |
| `a6_rp2250` | A6: REPLAN_ITERS_PER_ORDER 2250 (with WAIT_PENALTY 0.05) | 100 | 1 | +0.8% | 93 / 3 / 4 | 12.4 | 3.05 |
| `a6_rp3000` | A6: REPLAN_ITERS_PER_ORDER 3000 (with WAIT_PENALTY 0.05) | 100 | 1 | +0.1% | 93 / 3 / 4 | 12.4 | 3.07 |
| `a2_spare10` | A2: spare time, share 0.1 of (deadline - release), dynamic only | 100 | 1 | -1.0% | 91 / 3 / 6 | 12.0 | 3.03 |
| `a2_spare20` | A2: spare time, share 0.2 | 100 | 1 | +4.7% | 92 / 3 / 5 | 11.9 | 2.76 |
| `a2_spare30` | A2: spare time, share 0.3 | 100 | 1 | +6.4% | 94 / 3 / 3 | 12.8 | 2.88 |
| `a3_fair05` | A3: fairness k=0.5, dynamic only | 24 | 1 | +1.7% | 21 / 1 / 2 | 9.9 | 2.39 |
| `a3_fair10` | A3: fairness k=1 on the current solution | 100 | 1 | +8.0% | 89 / 5 / 6 | 13.3 | 3.05 |
| `a3_on_a2` | A3 k=1 on A2 share 0.1 | 100 | 1 | +7.3% | 88 / 5 / 7 | 13.4 | 3.00 |
| `b3` | plan B3: 3x schedule() search on dynamic days | 100 | 1 | +0.3% | 91 / 5 / 4 | 19.3 | 2.92 |
| `b12` | plan B12: campus map + relaxed A* guess in the router, higher-battery route reuse | 100 | 2 | +1.4% | 91 / 3 / 6 | 12.7 | 3.00 |
| `b12_a2` | B12 + A2 (spare share 0.3) | 100 | 1 | +9.9% | 91 / 2 / 7 | 11.8 | 3.04 |
| `b14` | plan B14: ruin-and-recreate move (1%) on the current solution | 100 | 1 | +3.0% | 89 / 7 / 4 | 14.2 | 3.06 |
| `b12_b14` | plans B12 + B14 | 100 | 1 | +4.0% | 91 / 4 / 5 | 11.8 | 3.10 |
| `b6_p100` | plan B6 p=100% on the current solution | 100 | 1 | +1.6% | 90 / 5 / 5 | 13.4 | 3.07 |
| `b12_b6_p100` | plans B12 + B6 p=100% | 100 | 2 | -1.9% | 89 / 8 / 3 | 12.4 | 3.04 |
| `b12_b6_p050` | plans B12 + B6 p=50% | 100 | 1 | +1.1% | 92 / 3 / 5 | 13.6 | 3.14 |
| `b12_b6_p200` | plans B12 + B6 p=200% | 100 | 1 | -1.0% | 92 / 4 / 4 | 12.1 | 3.05 |
| `b6_p050` | plan B6 p=50% on the current solution | 100 | 1 | +0.4% | 92 / 3 / 5 | 13.2 | 3.03 |
| `b6_p200` | plan B6 p=200% on the current solution | 100 | 1 | +1.5% | 95 / 3 / 2 | 14.6 | 3.03 |

Lecturer total on these days: 2835651 (100 days).

## Hidden-size static (seeds 8001-8010, 4 days at a time)

| tag | what | days | runs/day | vs current | W / T / L vs lecturer | schedule() max | replan() max |
|---|---|---|---|---|---|---|---|
| `old` | team09_scheduler.py before the static upgrade (commit 00fde7e) | 10 | 1 | +9.8% | 8 / 2 / 0 | 25.4 | 0.00 |
| `current` | solution with A4 | 10 | 1 | +0.0% | 10 / 0 / 0 | 25.4 | 0.00 |
| `b12` | plan B12: campus map + relaxed A* guess in the router, higher-battery route reuse | 10 | 1 | -34.5% | 10 / 0 / 0 | 25.3 | 0.00 |
| `b14` | plan B14: ruin-and-recreate move (1%) on the current solution | 10 | 1 | +3.5% | 9 / 1 / 0 | 26.1 | 0.00 |
| `b12_b14` | plans B12 + B14 | 10 | 1 | -28.9% | 9 / 1 / 0 | 25.4 | 0.00 |

Lecturer total on these days: 177465 (10 days).

## Hidden-size dynamic (seeds 8001-8030)

| tag | what | days | runs/day | vs current | W / T / L vs lecturer | schedule() max | replan() max |
|---|---|---|---|---|---|---|---|
| `old` | team09_scheduler.py before the static upgrade (commit 00fde7e) | 10 | 1 | +2.7% | 10 / 0 / 0 | 24.7 | 3.06 |
| `current` | solution with A4 | 10 | 1 | -2.1% | 10 / 0 / 0 | 23.5 | 3.12 |
| `a6_wp005` | A6: WAIT_PENALTY = 0.05 | 30 | 1 | +0.0% | 29 / 1 / 0 | 24.3 | 3.12 |
| `a6_wp010` | A6: WAIT_PENALTY = 0.1 (hidden check) | 30 | 1 | +1.4% | 29 / 1 / 0 | 24.3 | 3.11 |
| `b12` | plan B12: campus map + relaxed A* guess in the router, higher-battery route reuse | 30 | 1 | -5.1% | 29 / 0 / 1 | 19.2 | 3.24 |
| `b12_a2` | B12 + A2 (spare share 0.3) | 10 | 1 | +8.3% | 10 / 0 / 0 | 23.8 | 3.19 |
| `b14` | plan B14: ruin-and-recreate move (1%) on the current solution | 10 | 1 | -5.1% | 10 / 0 / 0 | 25.2 | 3.18 |
| `b12_b14` | plans B12 + B14 | 10 | 1 | +2.0% | 10 / 0 / 0 | 25.2 | 3.26 |
| `b6_p100` | plan B6 p=100% on the current solution | 10 | 1 | +1.0% | 10 / 0 / 0 | 25.2 | 3.11 |
| `b12_b6_p100` | plans B12 + B6 p=100% | 30 | 1 | -0.9% | 29 / 1 / 0 | 22.0 | 3.22 |

Lecturer total on these days: 1939474 (30 days).

## Kept after the reset

- current solution: `our_stage2/team09_scheduler.py` + `our_stage2/team09_router.py`
- candidate B12 + B6: `backups/b12_b6/` (public dynamic -1.9%, hidden static -34.5% with 4 days at a time,
  hidden dynamic 30 days -0.9%, contract 102% each day alone)
- everything else: `rejected/` (see its README) and `our_stage2/archive/CHATLOG_1.md` B13-B29
