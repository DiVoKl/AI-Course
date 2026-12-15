# Rejected experiments (part B) – kept as evidence, NOT part of the solution

Each folder holds a test copy of `team09_b.py` that was measured with `stage2/bench/bench.py` (results in
`stage2/bench/results.db`, tags below) on seeds 8001-8100 and rejected. Details and numbers: `our_stage2/TEST_LOG.md`.
To run a copy directly with the grader, copy `../our_stage2/team09.py` (our part A router) next to it first; `bench.py` does not need that.

| folder | file | idea | result (100 public dynamic days, vs the solution before it) | why rejected |
|---|---|---|---|---|
| `f1_future_orders/` | `team09_b_f1.py` (tag `f1`) | F1: final choice also scored against made-up future orders | +2.0% worse, 3 replans over 5 s | time overruns; switched plans on scenario noise; one unfittable made-up order (7,200 x weight) decided the choice |
| `f1_future_orders/` | `team09_b_f1b.py` (tag `f1b`) | F1 fixed: hard time stop, switch only if gain > 2 standard errors, drop unfittable scenarios, up to 40 scenarios | +0.2% (no gain) | the made-up futures are scored with our fast estimate, which cannot predict the real future well enough: 20 days better, 23 worse |
| `f4_judges_and_spike_rules/` | `team09_b_testrun.py` (tag `testrun`, version 1) | F4 judged by F1-fixed | -4.3%, but +2.6% worse than F4 alone | F1 fixed some F4 spike days and created new ones |
| `f4_judges_and_spike_rules/` | `team09_b_testrun.py` (tag `testrun`, version 2) | F4 + R1: no no-margin switch at the start of a dynamic day | -4.2%, +2.6% worse than F4 alone | removed 1 of 4 spike days, lost big wins (8045, 8051, 8064) |
| `f4_judges_and_spike_rules/` | `team09_b_f4.py` + `rules_test.py` | F4 with switchable rules R1 / R2 (gain must exceed one service time) / R1+R2, debug output | 12 test days: R2 and R1+R2 worse than the solution before F4 | rules move the spikes around instead of removing them |
| `v3_no_wait_penalty/` | `team09_b_v3.py` | final choice also tries plans without the waiting penalty | dynamic days swing both ways (8038 +24%, 8080 +63%) | the waiting penalty protects dynamic days; kept only the no-margin variant (= v3b, adopted as the static upgrade and F4) |
| `f6_tuning/` | `team09_b_wp000.py`, `_wp020`, `_wp030` (tags `f6_wp000/020/030`) | WAIT_PENALTY 0 / 0.2 / 0.3 instead of the adopted 0.05 | +56% / -1.4% / -0.2% vs 0.1 (1 run each); 0.05 gave -2.9% on 2 runs | 0.05 was best; 0 shows the penalty is essential |
| `f6_tuning/` | `team09_b_rp2250.py`, `_rp3000` (tags `f6_rp2250/3000`) | more replan() search: 2,250 / 3,000 steps per order instead of 1,500 | +0.8% / +0.1% vs the solution | no gain: on hard events the 2 s time guard stops the search first (replan max stays 3.1 s); easy events are already solved with 1,500 |

