# Candidate: current solution + plan B12 + plan B6 (p = 100%)

A complete, runnable version (NOT the submitted one). Same as `our_stage2/team09_b.py` plus:
- **B12** – `team09.py` is the fast exact router (campus map kept across requests, exact "relaxed" A* guess per goal);
  `team09_b.py` reuses a route computed with a higher battery when it has no charging stop and fits (exact).
- **B6** – dynamic days only: availability cost AVAIL_P x 680 x (1 - exp(-lam x D)) per robot, in the search and in
  the final choice (AVAIL_P = 1.0).

Run like the official files:  `python ../../teachers_stage2/grader_b.py team09_b.py --seeds 1 2 3`
Bench results (tag `b12_b6_p100`): public dynamic -1.9% vs the solution (2 runs), hidden dynamic 30 days -0.9%,
static = B12 (hidden static -34.5% with 4 days at once, contract 102% each day alone). See `our_stage2/TEST_LOG.md`.
ADOPTED 15.12: both files were copied over `our_stage2/team09_b.py` and `our_stage2/team09.py` (only the comments changed); see TEST_LOG B30.
