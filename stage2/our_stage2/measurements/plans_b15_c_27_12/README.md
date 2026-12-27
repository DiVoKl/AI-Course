# Raw results of plans B15, C1 and C2 (27.12)

Each row: version, day, cost, the baseline's cost, late / missed / stranded, longest `replan()`, and a log (`fix N` = order N used the
reserve fix). `_sub` = without the reserve fix, `_fix` = with it. `main` = our scheduler without any of these plans.

| file | days (dynamic) |
|---|---|
| `results_public.json` | public 8001-8100, `_fix` |
| `results_hidden.json`, `results_hidden_sub.json` | hidden-size 1-10, `_fix` and `_sub` |
| `results_hard.json` | public 8036, 8080, 8082 and team 10's days 7173, 7337, both versions |

Conclusions: `docs/stage2/our_stage2/TEST_LOG_BY_THEME.md`, 5.7.
