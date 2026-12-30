# Chat log 2 – 19.12.2026 (end of the stage 2 work session)

Pasted by the team on 19.12.2026 (`New Text Document.txt`: the start of the session and its end), then cleaned: progress
messages, file cards, change counts, temporary paths and repeated lists removed; facts, decisions and the team's answers
kept. Chat log 1: [`CHATLOG_1.md`](CHATLOG_1.md).

## 0. Start of the session: what was open (state of 15.12)

**Request (team):** open the project in VS Code (`C:\HW\AI-Course`, team 09, delivery robots), learn its documents, and
show the plans that were neither rejected nor done.

- **Branches:** the local `main` was out of date. The 15.12 work (B12 + B6 in the scheduler, test log entries B22-B30 and
  `PLANNING.md`) existed only on `origin/partB-static-upgrade`; the open `TEST_LOG.md` stopped at B21. `main` had two commits
  the branch lacked (among them the move of the docs into `docs/`), so the two needed merging. Recommendation: merge first,
  because B15 builds on B12 + B6.
- **Open plan B15, "responder" robot** (added 15.12, not started, no code yet): on dynamic days one robot mainly serves
  orders that arrive during the day, taking only one short known order at a time in between.
  - Why: late-arriving orders cause 56% of the dynamic cost, and in 89% of arrivals no robot is idle.
  - Risk: the other robots carry more of the known orders, which are already 33% of the cost.
  - Test: 6 variants on 120 dynamic days each (about 1.5 h to build, 3 h of runs).
  - Accept if: cheaper than the current version, at most 3 losses to the baseline, no errors, `replan()` under 3.5 s, static
    results identical.
- **Ideas never built or formally rejected:**

| Idea | Where it stood |
|---|---|
| Keep the best 20-30 plans and let the simulator choose | "not applied yet" in the hidden day 3 notes |
| Make the search's estimate count charger queues | same notes; harder, because it breaks the fast evaluation |
| B5: partial charging | only measured; 6% of charging unused, so it could help only through timing |
| B2 / A5: move idle robots ahead of time | not built; B2's measurement found "almost nothing to work with" |
| A1 with a better model of future orders | the tested versions were rejected; this one "kept for later" |

- **Loose ends:** the team still had to confirm why the submitted predictions differ from the draft; public dynamic days 1 and
  2 got worse with B12 + B6 (7,995 -> 11,816 and 9,808 -> 15,649), a known weak spot with no fix planned; the log mentions
  "plans B1-B14" but B4 and B7-B11 had no description.

**Next request (team):** take all the data from the log, remove everything unneeded and repeated, and separate it by themes –
while still showing why each thing was decided, with the calculations and the information. (This became
`docs/logs/LOG_B.md`.) Later on, B5 was built and adopted (16.12), and charger queues in the estimate
became B8.

## 1. Readiness check with the lecturer's grader (before the final run)

The code only uses the standard library (heapq, math) and only ctx and the router, as the rules require. The code was ready,
the papers not yet; nothing failed on any kind of day the submission uses.

| Days | Result |
|---|---|
| Public 1–3, static | 103%, 103%, 102% of the gap; 58–73% cheaper than the lecturer's plan |
| Public 1–3, dynamic | 28%, 65%, 85% cheaper than the lecturer's plan |
| Personal day 1009 | static 100% (equal to the best known), dynamic 91% cheaper |
| Hidden static, 7 days | 110% together, so the 90% promise is met. Weakest day: 98% |
| Hidden dynamic, days 1–3 | 68%, 44%, 10% cheaper than the lecturer's plan |
| Tiny days with our oracle | we beat the oracle on 4 of 5 days and tie on 1 |

- 0 errors, 0 missed orders and 0 stranded robots on every day. Longest schedule() 22.4 s of 30 s, longest replan() 2.28 s of 5 s.
- The grader flagged: prediction for day 3 dynamic more than 30% off (27,000 predicted, 8,537 measured; explained in
  PREDICTIONS_ANALYSIS.md), and "your scheduler beats your oracle (explain!)" on 4 tiny days (the old oracle always charged
  to full).
- Not ready then: design document (about 5 pages, limit 3), oracle explanation, result files (from 15.12), test log,
  peer-breaking report (waiting for the other team's file), commit.

## 2. Final names, test log, official run

- **Names back to `team09_b.py` (scheduler) and `team09.py` (router)** everywhere: code, tools, bench, backups and all
  documents. `PART_A_FILE = "team09.py"`.
- **Test log written** in the format the task asks for (what, why, exact command, result, what we did): the new oracle and
  what it assumes (we are 3.3% above it, never below); the 5-run spread; low battery, busy chargers and late orders against
  the baseline (0 stranded and 0 missed in 30 runs, cheaper on 13 of 15 days); the tests that found bugs. Raw outputs:
  `project/stage2/our_stage2/measurements/test_log_19_12/`.
- **Bug hunt:** two baseline numbers corrected (33,072 and 116,886).
- **Official run as `team09_b.py`:** 0 errors, 0 missed, 0 stranded, promise MET at 110%. Longest schedule() 25.4 s, longest
  replan() 3.16 s. Clock noise moved two things against us compared with the morning's identical-code run:

| | Morning (same code) | Official run |
|---|---|---|
| public day 1 dynamic | 9,455 | 7,019: cheaper, but 0.54 of the prediction, a second "OFF by more than 30%" |
| hidden day 3 dynamic | 10,900 (baseline 11,053) | 11,100, 0.4% dearer than the baseline |
| hidden static share | 111% | 110% |
| hidden day 2 dynamic | 53,588 | 41,025 |

  These days stop on the clock, so they vary run to run; hidden day 3 dynamic was always close to the baseline (8,529 /
  9,910 / 10,900 / 11,100 across runs).

**Decision (team): keep this run** as the official one – our own rule is that the first run counts; running again and
handing in the nicer run would be choosing by luck.

## 3. Papers updated to the kept run

- **Design document:** results table with this run (public day 1 dynamic 7,019, hidden static 110%, hidden dynamic
  14,532 / 41,025 / 11,100, longest schedule() 25.4 s, replan() 3.16 s; promise table "official grader run 110%, weakest
  single day 97%"), and a 2-line note that hidden-size day 3 dynamic is 0.4% above the baseline in this run.
- **Predictions analysis:** two gaps over 30% explained, day 3 and day 1 dynamic, with the same measured reason: without the
  waiting penalty day 1 cost 14,036, within 8% of the prediction of 13,000. The same code gave day 1 dynamic 9,455 in four
  runs and 7,019 in two.
- **Log:** this run recorded as the official one, with both consequences.

## 4. The team's edits to the design document

The team sent an edited design PDF; only its changes were taken over, on top of the current file:
- top line: the router as "our part A file, improved – see d", and the definitions of **13 days** and **140 days**;
- question a: rewritten variables, hard constraints (with "our own hard rule") and soft constraints (heuristics vs graded
  cost), the new "why only the order lists" reason, the new oracle description, the 10-day oracle table with totals, and the
  paragraph explaining the 3.3% gap;
- question b, time: "on an earlier version 61% → 70%; the final version reaches 111–113%", and "stops by the clock, not a
  fixed iteration count";
- question c: new "Known weakness – a charger that disappears during the day";
- question d: "– not for stops the router adds" in the table;
- question f: "190 replans on the 13 days", "fake stranded-robot event", "never None…", new "Why 5 s is enough" wording.

Kept from the current file: the final file names and the official run's numbers (the edited PDF was made from an older
version). Correction: `ctx.left_time()` → `ctx.time_left()`, the real function name.

Carried into the other papers: the test log explains the 3.3% oracle gap the same way (the search finds the best order, so
the gap is in the charging choices, partly the margin, +1.3% on tiny days) and has a new section 4 "a charger that
disappears" (commands, 19 of 24 runs, why the fix was rejected); the bug hunt [g] says the margin does not cover stops the
router adds. The design document is exactly 3 full pages; the new parts in b and c run 4–6 lines.

## 5. Hand-in layout and state

`docs/stage2/submission/` holds only the four PDFs to hand in: `DESIGN.pdf` (3 pages), `TEST_LOG.pdf` (3), `BUG_HUNT.pdf` (4),
`PREDICTIONS_ANALYSIS.pdf` (2). Their sources, `SUBMISSION_CHECKLIST.md` (was `submission/README.md`), `DECISIONS.md` and
`CODE_REVIEW.md` are in `docs/stage2/our_stage2/`. After editing a source, its PDF is built again and replaced. All links
checked, 0 broken.

| Item | File |
|---|---|
| solution + part A file | `project/stage2/our_stage2/team09_b.py`, `team09.py` |
| design document | `docs/stage2/submission/DESIGN.pdf` |
| predictions + comparison | `project/stage2/our_stage2/predictions_b.json`, `docs/stage2/submission/PREDICTIONS_ANALYSIS.pdf` |
| test log | `docs/stage2/submission/TEST_LOG.pdf` |
| bug hunt | `docs/stage2/submission/BUG_HUNT.pdf`, `project/stage2/our_stage2/faulty_scheduler_fixed.py` |
| grader results | `project/stage2/our_stage2/results/` (19.12) |
| peer breaking | waiting |

**Committed and pushed by the team** (branch `docs/test-log-by-theme`, level with origin; not yet on `main`).

**Left:** the team reads the four PDFs once; peer breaking (waiting for the other team's file); the defence – prepare the live
change. Optional: the promise sentence in g, the rest of the code review, B15, less computing time.

## 6. Chat logs

- The team's pasted chat is kept as `docs/logs/CHATLOG_2.md`; the old date-ordered log (entries B1-B31, was
  `archive/TEST_LOG.md`) was moved to `docs/logs/CHATLOG_1.md` with `git mv`, and every reference was updated (0 broken links).
- Chat logs are cleaned of progress messages, file cards, change counts, temporary paths and repeats; facts, decisions and
  the team's answers stay.

