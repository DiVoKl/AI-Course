# Part B submission (due 23.12.2026)

**State 27.12:** the folder has everything below. The PDFs are built from
the sources with `python stage2/our_stage2/tools/build_pdfs.py` ([what is in it](../submission/README.md)).

Everything to hand in goes into [`docs/stage2/submission/`](../submission/): the four PDFs and copies of the code and result files. Their
sources (`.md`) are in this folder. The plan for finishing is in [`docs/CURRENT_PLAN.md`](../../CURRENT_PLAN.md).

## What we hand in (from the project document)

| Item | File handed in | Source / state |
|---|---|---|
| Solution + router | [`submission/team09_b.py`](../submission/team09_b.py), [`submission/team09.py`](../submission/team09.py) | done 27.12: reserve fix, low-energy routes, fast orders first; promise 90% |
| Design document, at most 3 pages, 7 questions | [`submission/DESIGN.pdf`](../submission/DESIGN.pdf) | [`DESIGN.md`](DESIGN.md); updated 27.12, 3 pages |
| Predictions + comparison | `stage2/our_stage2/predictions_b.json`, [`submission/PREDICTIONS_ANALYSIS.pdf`](../submission/PREDICTIONS_ANALYSIS.pdf) | [`PREDICTIONS_ANALYSIS.md`](PREDICTIONS_ANALYSIS.md); updated 27.12, two gaps over 30% explained (1 static, 3 dynamic) |
| Test log | [`submission/TEST_LOG.pdf`](../submission/TEST_LOG.pdf) | [`TEST_LOG.md`](TEST_LOG.md); all tests run again 27.12 |
| Bug-hunt report | [`submission/BUG_HUNT.pdf`](../submission/BUG_HUNT.pdf), + `stage2/our_stage2/faulty_scheduler_fixed.py` | [`BUG_HUNT.md`](BUG_HUNT.md); updated 27.12: [j] team 10's break, [k], [l] |
| Peer-breaking report | [`submission/team09_break_report_on_team08.pdf`](../submission/team09_break_report_on_team08.pdf) + our answer to team 10 | done 27.12: [the answer](../answer_to_team10/team09_response_to_team10.md) accepts the bug; [PDF](../submission/team09_response_to_team10.pdf) |
| Grader result files | [`submission/results/`](../submission/results/), copies of `stage2/our_stage2/results/final_27_12/` | done 27.12 with the final code: 0 errors, promise met (109%) |

After editing a source `.md`, build its PDF again and replace the one in `submission/`.

**The submission folder also holds copies of the files to hand in** (19.12): `team09_b.py`, `team09.py`,
`faulty_scheduler_fixed.py`, `my_oracle_b.py`, `predictions_b.json` and `results/results_*.json`. The working originals stay
in `stage2/our_stage2/`; if one of them changes, copy it into `submission/` again. Checked: the grader runs the copies from
the submission folder (public day 1 static 1,977.85, 0 errors).

## Other preparation files (not handed in)

| File | What |
|---|---|
| [`DECISIONS.md`](DECISIONS.md) | every decision in the solution in plain words: what, why, and the measurement |
| [`CODE_REVIEW.md`](CODE_REVIEW.md) | review of 18.12: checks that ran and proposed changes; done items marked |
