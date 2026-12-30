# Chat log 3 – 27.12.2026 (team 10's break, the reserve fix, plans B15 / C1 / C2, plans d1 to d17, router2)

Written on 27.12.2026 from the work session of that day. Only facts, decisions and the team's requests are kept. Earlier logs:
[`CHATLOG_2.md`](CHATLOG_2.md) (19.12), [`CHATLOG_1.md`](CHATLOG_1.md) (5-16.12). By theme, with the reasons:
[`TEST_LOG_BY_THEME.md`](../stage2/our_stage2/TEST_LOG_BY_THEME.md), 3.9 and 5.7.

**Names:** *baseline* = the lecturer's `baseline_b.py` with our router. *Submitted* = the version of 19.12. *Current* = submitted + the
reserve fix. From section 8 on, *current* also has router2. Cost: lower is better. One run per day unless it says otherwise.

## 1. Team 10's break on us

**Request (team):** sum up the new folder `docs/stage2/team10break/`.

- **Two dynamic days where we never deliver one order**, both of public size with
  `{"robots": 2, "orders": 18, "tightness": 1.0, "downs": 1, "campus": {"cap": 40, "charger_frac": 0.05, "one_way_frac": 0.3}}`:
  day **7173 misses order 17**, day **7337 misses order 15**. Team 10 delivers all orders on both (20,015.6 and 23,259.8).
- **The break is valid:** we repeated it with the same missed orders and costs. No crash, rule violation, time failure or stranded
  robot. Our router is not the cause: team 10's scheduler with our `team09.py` delivers everything on 7173.
- **These are not official days and not ours:** team 10 found them with settings made to be hard.
- **The baseline misses an order on both days too** (63,275 and 45,418).
- **The folder is mixed up:** file names do not match their contents. `Team10_Break_Team09.pdf` is a Python script (`reproduce.py`),
  `route_check.txt` is their diagnostic, three `.json` files are HTML replays. The written report is missing: ask team 10 for it.

**Cause.** The reserve at a dropoff was the energy of the fastest route to a charger with a full battery, not the least energy. It was
higher than any robot could have on arrival, so no plan was accepted (0 options).

| day | our reserve | most a robot can arrive with | really needed | fast route | battery-saving route |
|---|---|---|---|---|---|
| 7173 | 22 | 19 | 14 | 278 s | 295 s |
| 7337 | 19 | 18 | 15 | 223 s | 239 s |

## 2. The reserve fix

Three versions were built, in this order:

| version | rule | result |
|---|---|---|
| 1 | least battery for every order | both days solved (19,191 / 17,567), but **+1.8%** over 159 runs: rejected |
| 2 | least battery when one robot position has no plan | both solved; replaced by version 3, because it also acted on orders that can be done from elsewhere |
| **3** | least battery only if the order cannot be done even from a full charge at any charger | both solved (**18,361 / 25,239**): **adopted** |

**Version 3 against the submitted version:**

| dynamic and static days | submitted | with the fix | change | runs where the fix was used |
|---|---|---|---|---|
| public static 1001-1040 | 112,023 | 111,116 | -0.8% | 0 |
| public dynamic 1001-1040 | 426,380 | 414,264 | -2.8% | 0 |
| hidden-size static 1-10 | 59,018 | 60,680 | +2.8% | 0 |
| hidden-size dynamic 1-10 | 241,737 | 226,915 | -6.1% | 0 |
| battery 30, dynamic 1001-1020 | 128,492 | 127,426 | -0.8% | 0 |
| team 10's settings, 7150-7189 (7170 cannot be built) | 495,973, 1 missed | 489,835, 0 missed | -1.2% | 1 (7173) |

- **Where the fix is not used, the differences are only timing**, because the search stops on the clock. Example: day 1010 cost 24,110 in
  one run of the submitted version and 13,564 in two others.
- **A charger that disappears** (24 runs): 14 robots stranded against 17, 9 missed orders against 11: noise.
- **The fix is a general rule:** no seed, building or order number is in the code. Functions in `team09_b.py`: `_options`,
  `_blocked_by_reserve`, `_least_battery_to_charger`.
- **Why reserves differ:** each building has its own distance to a charger. On the course map, time depends on road length, slowness and
  waiting; energy on length and uphill. So the fastest route is not always the one with the least energy.

## 3. Our losing days

The 100 public dynamic days 8001-8100 with the current version: **97 better / 3 worse** than the baseline. With the 10% rule: 95 wins, 3
ties (8016 -9.9%, 8057 -1.8%, 8082 +8.2%), 2 losses (8036, 8080).

| day | baseline | current | least battery for every order | B16 (rejected 17.12) |
|---|---|---|---|---|
| 8036 | 10,956 | 15,796 (14,900 in another run) | 13,378 | 6,345 |
| 8080 | 1,240 | 2,237 | 1,779 | 1,371 |
| 8082 | 3,970 | 4,296 | 4,305 | 4,296 |
| battery 30, day 3 | 543 | 571 | 571 | – |
| 6 robots, 5% chargers, day 1 | 885 | 1,453 | 2,004 | – |
| hidden-size day 3 | 11,053 | 8,684 to 14,641 | 10,615 to 18,883 | – |

- **The reserve fix does not change them:** no order is missed there, we lose on late orders. On 8036 our robots also wait 595 s at
  chargers, against 30 s.

## 4. Plans B15, C1 and C2

**Request (team), plan C1:** B15, and when a new order arrives, all orders that are not started are shared out again between all robots
by "work time" (the way to the pickup + the delivery + the rest, as weights). The current task cannot be given away. The responder may have only one task at a
time. **C2:** the same, but no robot is the responder. Also test B15 + C1 and B15 + C2, on the submitted and the fixed version.

**100 public dynamic days (8001-8100) and 10 hidden-size dynamic days (1-10):**

| version | public | change | worse than the baseline | hidden, with fix | hidden, without fix | hidden, change (both runs) |
|---|---|---|---|---|---|---|
| **current** | **1,074,486** | – | **3** | 254,071 | 221,250 | – |
| B15 + C2 | 1,140,911 | +6.2% | 7 | 251,372 | 269,452 | +9.6% |
| B15 | 1,146,636 | +6.7% | 7 | 237,768 | 259,120 | +4.5% |
| B15 + C1 | 1,517,204 | +41% | 18 | 331,097 | 314,934 | +36% |
| C2 | 1,889,903 | +76% | 32 | 557,631 | 568,427 | +137% |
| C1 | 2,281,794 | +112% | 42 | 587,475 | 558,948 | +141% |
| baseline | 2,835,237 | | | 637,501 | 637,501 | |

- The fix was never used on these days, so "with" and "without" are two runs of the same plan: **the current version alone differs by
  15% between them**.
- **The hard days, with the fix:**

| version | 8036 | 8080 | 8082 | 7173 | 7337 |
|---|---|---|---|---|---|
| current | 15,796 | 2,237 | 4,296 | 18,361 | 25,239 |
| B15 | 13,476 | 1,595 | 4,965 | 45,604 | 22,393 |
| C1 | 21,221 | 3,978 | 3,752 | 59,346 | 71,663 |
| C2 | 21,815 | 2,660 | 6,621 | 41,899 | 52,593 |
| B15 + C1 | 8,046 | 1,988 | 4,580 | 49,874 | 49,580 |
| B15 + C2 | 12,249 | 2,475 | 4,965 | 45,604 | 22,393 |

- Without the fix, every one of these versions misses order 17 and order 15.
- **Five other settings of B15** on 8036 / 8080 / 8082 only: two known orders 14,315 / 1,698 / 7,817; one fixed robot 14,315 / 1,595 / 4,296;
  orders up to 600 s 15,628 / 1,207 / 4,399; up to 900 s 15,628 / 1,571 / 4,360; the shortest third 13,476 / 1,595 / 4,287.
- **For B15:** on hidden-size day 3 it cost 7,884 and 8,364, against 14,641 and 14,372. One day only.
- **C1 and C2 are one rule** with and without a responder. Merging them would not help: the shared rule is the weak part.

**Decision (team, 27.12): we use the submitted version + the reserve fix.** B15, C1, C2 and the combinations are rejected.

## 5. Clean-up

**Requests (team):** remove the rejected code, with explanations in the right places; empty the submission folder, it will be used later.

| removed | how to get it back |
|---|---|
| `stage2/experiments/b15/` | `git checkout b22dc05 -- stage2/experiments/b15` |
| `stage2/experiments/c1_c2/` (never in git) | rule and steps in [`rejected/C1_C2.md`](../stage2/rejected/C1_C2.md) |
| the 15 files of `docs/stage2/submission/` | `git checkout b22dc05 -- docs/stage2/submission` |

- **Raw results kept:** `stage2/our_stage2/measurements/plans_b15_c_27_12/`.
- **`docs/VERSION_MAP.pdf` updated** with the fix, B15, C1, C2 and the combinations; script: `stage2/our_stage2/tools/update_version_map.py`.
- `make_plan_files.py` now writes only the backup file, and still writes it byte for byte the same.

## 6. Ideas not tried yet (27.12)

1. **Both reserves:** plan with the normal and the lower reserve and let the simulator pick. Chosen by the team as the next test, see 7.
2. C2's reshuffle as one more start of our normal search, without a responder.
3. A better responder: only with 4 or more working robots, limited by booked time instead of by orders, off when few orders are still
   expected.
4. In `replan()`, place the order that loses most by waiting first.
5. Low-energy routes that avoid a charging stop (needs a router change).
6. Restart the search until the time is used, instead of a fixed number of restarts.
7. Simulate a pool of 20-30 plans at the end.

## 7. Plans d1 to d17

**Requests (team):** test "both reserves"; build the six untried ideas; improve the rejected plans that can be improved; name combinations by their codes (d2d7); if
a version fails, improve it or reject it; show every result when it is ready. Plans of the team itself: **d12** (the responder takes one easy task from the other
robots) and **d17** (fast tasks first, urgency counts, look at the next 3 tasks).

Against current with the normal router:

| plan | from | idea | public dynamic (100) | worse days (current: 3) | hidden dynamic (10) | public static (40) | hidden static (10) | team 10's settings (40) | decision |
|---|---|---|---|---|---|---|---|---|---|
| d1 | – | simulate a pool of 24 good plans at the end | -2.2% | 5 | +4.6% | -1.6% | +5.6% | +0.3% | rejected |
| d2 | C2 | three reshuffled lists as extra starts of `replan()` | +1.4% | 5 | +4.1% | – | – | -0.7% | rejected |
| d3 | B15 | responder: 4+ robots, free again in 10 min | – | – | +17.3% | – | – | – | rejected |
| d4 | – | start that first places the order that loses most by waiting | +0.2% | 4 | +4.9% | – | – | +0.5% | rejected |
| d5 | – | restart the search until the time is used | test stopped early: 33 days, cheaper on most of them, all known days | | | | | | rejected: far more computing time, and d2, d4, d9 did not gain |
| d6 | – | router that also counts the charging time of the used battery | +0.5% | 4 | -4.0% | -0.3% | +4.7% | **-4.7%** | replaced by router2 |
| d7 | B16 | safe charging as one more choice at the end | +1.0% | 4 | +10.2% | – | – | -0.7% | rejected |
| d8 | A2 | spare time for priority orders only | +2.0% | 6 | +4.8% | – | – | +5.1% | rejected |
| d9 | B14 | ruin and recreate only when the search is stuck | -0.7% | 4 | -1.1% | -0.4% | +1.1% | +1.1% | rejected |
| d10 | – | both reserves: every list also planned with the least reserve | +0.1% | 4 | +5.5% | +0.1% | +7.1% | -0.8% | rejected |
| d11 | d10 | + 2 search runs with the least reserve | +1.2% | 5 | -5.8% | -0.5% | +7.7% | -0.2% | replaced by d11v2 |
| d12 | d3 | helper (team): the responder takes one easy known order | – | – | +7.1% | – | – | – | rejected |
| d13 | B16 | safe charging where chargers are far away | -0.4% | 3 | +11.9% | – | – | +21.3% | rejected |
| d15 | – | of plans within 2%, the one whose robots are ready first | +1.3% | 6 | +6.2% | – | – | +1.6% | rejected |
| d16 | B6 | price for busy robots looks at the next task only | -2.5% | 5 | +11.9% | – | – | +1.0% | rejected |
| d17 | team | fast first: a small price while an order waits, next 3 orders | -2.0% | 6 | -4.6% | – | – | +10.6% | rejected: not repeated on unseen days |
| d17v2 | d17 | 3x higher price | -1.6% | 7 | +6.0% | – | – | +5.6% | rejected |

- d10 = both reserves at the end only (first called both_final), d11 = also in the search (both_search).
- d14 (d6 only on some maps) was taken out of the list and became router2. Pairs were built, but almost none was tested: only d11v2d17v6. The pairs of d1v3 were rejected with it, and the triple d1v3d11v2d17v6 was stopped.
- **d7v2 and d10v2** are rejected without a test; the test of **d5** was stopped early (33 days).

## 8. router2

- **The course's grader lets the scheduler name its router file,** so this is our own second router, not a change of the course files.
- Rule and results: [test log, 5.8](../stage2/our_stage2/TEST_LOG_BY_THEME.md#58-plans-d1-to-d17-and-router2). Submitted + router2 delivers orders 17 and 15 without the reserve fix.
- **Decision (team): current moves to router2.** Its code is in `team09.py`; 3,760 routes compared: the same as router2, and with
  `LOW_ENERGY_ROUTES = False` the same as router1. Router1: that switch, or `git show b22dc05:stage2/our_stage2/team09.py`.
- **Question whether the part B router may return a route that is not the fastest:** allowed (answer given by the team on 27.12).

## 9. The open plans with router2, and unseen days

| plan (with router2) | public dynamic (100) | worse days (current: 4) | hidden dynamic (runs per day) | public static | hidden static | team 10's settings | decision |
|---|---|---|---|---|---|---|---|
| d1 | -0.8% | 4 | +1.1% (4) | -1.5% | +7.1% | +4.5% | rejected |
| d1v2: pool on static days only | – | – | – | -1.7% | +9.0% (1 run) | – | replaced by d1v3 |
| d1v3: d1v2, but no work on days short of time | – | – | – | -1.7%; **+1.3%** on 60 new days | +2.5% (3 runs) | – | rejected |
| d10 | +0.6% | 4 | +2.0% (4) | -0.1% | +7.3% | -0.1% | rejected |
| d11 | -0.2% | 3 | -2.8% (4) | -0.8% | +9.1% | -1.3% | replaced by d11v2 |
| d11v2: d11 with a 5% rule, 1 run, none on static days | +0.7% | 4 | -5.3% (2) | -0.6% | +1.1% | -1.1% | rejected: +2.3% on unseen days |
| d17 | -1.9% | 5 | -4.4% (4) | – | – | +13.9% | rejected |
| d17v2 | -0.2% | 8 | +0.9% (4) | – | – | +1.0% | rejected |
| d17v3: off when the robots are overloaded | -1.1% | 6 | -4.1% (2) | – | – | +14.1% | rejected: the switch rarely acts |
| d17v4: + a price in the last 10 minutes before a deadline | **-5.5%** | 5 | -7.7% (4) | – | – | +18.5% | replaced by d17v6 |
| d17v5: d17 with 4+ robots | = current | 4 | +1.3% (2) | – | – | = current | rejected |
| **d17v6: d17v4 with 3+ robots** | **-5.4%** | 3 | -4.2% (2) | – | – | 0.0% | **adopted** |
| d11v2d17v6 | -4.9% | 5 | -8.4% (2) | -0.1% | -0.4% | -1.1% | tested; no better than d17v6 alone |

| unseen dynamic days | version | change against current + router2 | 90% range | better / worse | days worse than the baseline |
|---|---|---|---|---|---|
| public 8101-8200 | d17v4 (= d17v6 with 3 robots) | **-4.7%** | -9.2 to -0.1 | 51 / 41 | 6 (current: 8) |
| hidden-size 8001-8030, 2 runs per day | **d17v6** (8001-8010: d17v4) | **-1.7%** | -5.2 to +2.0 | 17 / 13 | 0 (current: 0) |
| hidden-size 8001-8030, 2 runs per day | d11v2 | +2.3% | -3.1 to +7.7 | 12 / 18 | 1 |
| hidden-size 8001-8030, 2 runs per day | d11v2d17v6 | -2.3% | -6.9 to +3.1 | 19 / 11 | 0 |
| hidden-size 8001-8010, 2 runs per day | d17v5 | +4.2% | -2.0 to +10.9 | 5 / 5 | 0 |

Over all 200 public days d17v4 / d17v6 is 5.1% cheaper (90% range -8.1 to -2.0). The rule set before the hidden-size check (at least 3% cheaper) was **not** met by
d17v6; it is better or equal on every kind of day, but on hidden-size days the gain is not proven.
**Decision (team): d17v6 is the final version.** Built into `team09_b.py` without the leftovers of the test file; with the clock switched off both plan
identically on 31 of 31 days.

- **d17's gain was overrated at first:** -4.4% after 4 runs per day, -2.5% after 6, and none on unseen days.
- **d17v4 was scrapped by the team in favour of d17v6,** which became the final version.
- **d1v3's gain of -1.7% was found four times, but always on the same 40 days.** On 60 new static days it was +1.3%.

## 10. The promise

The 90% promise is kept: on hidden-size static days 1-5 current reached 103% and current + router2 102% (official run of 19.12 on 7 days: 110%). "Fast first"
does not touch static days.

## 11. State at the end of the session

**Official grader run of the final version** *(27.12, `stage2/our_stage2/results/final_27_12/`)*

| days | final version | 19.12 (submitted) | baseline |
|---|---|---|---|
| public static 1 / 2 / 3 | 1,466 / 2,280 / 926 (share 109%) | 1,978 / 2,313 / 940 | 4,496 / 8,438 / 2,645 |
| public dynamic 1 / 2 / 3 | 10,075 / 12,397 / 8,828 | 7,019 / 11,551 / 8,537 | 15,345 / 32,914 / 55,308 |
| **hidden-size static 1-5, 77, 78** | share 100 / 100 / 100 / 100 / 108 / 126 / 123%: **109% together, 90% promise met** | 110% | – |
| hidden-size dynamic 1 / 2 / 3 | 11,283 / 37,349 / **6,750** | 14,532 / 41,025 / 11,100 | 41,690 / 86,232 / 11,053 |
| personal day 1009 static / dynamic | 707.5 (= best known) / 5,345 | 707.5 / 3,411 | 828 / 38,470 |
| team 10's days 7173 / 7337 | 18,122 / 20,194, all orders delivered | 1 order missed on each | – |

0 missed orders, 0 stranded robots, 0 router errors; longest `schedule()` 25.2 s of 30 s. The public dynamic days 1-3 and day 1009 dynamic are dearer than on
19.12; single dynamic days differ much between versions, the comparison is the 200 public days above. The baseline uses our router, so router2 changes
its cost on some maps.

- **Final version (team):** submitted + reserve fix + router2 + d17v6, in `stage2/our_stage2/team09_b.py` + `team09.py`.
- **Cleaned up (27.12):** all test files of the d plans, `both_reserves/` the separate copy of d17v6, and the scripts that wrote and ran them. The results are kept.
- **Backup:** the version without d17v6, in `stage2/backups/fix_router2/`.
- **Papers:** design document, bug hunt, short test log and predictions updated, their tests run again with the final version. The answer to team 10 is in
  `docs/stage2/answer_to_team10/`: it accepts the bug and explains cause, lessons, decisions and proof.
- **PDFs:** built with `tools/build_pdfs.py` into `docs/stage2/submission/`; the design document has exactly 3 pages. Its section e had named public day 2 without saying
  that the test used 35 orders; repeated with the final version and corrected.
- **Result files:** the grader's `results_*.json` of 27.12 are copied into `docs/stage2/submission/results/`. The team makes the commits.

## 12. The papers and the submission folder (evening of 27.12)

**The papers' tests, run again with the final version.** Raw results: `stage2/our_stage2/measurements/test_log_27_12/`; tables: `docs/stage2/our_stage2/TEST_LOG.md`.

| test | result |
|---|---|
| tiny days 1-10 against the oracle | +3.4% (19.12: +3.3%), never below the oracle |
| 5 runs of public days 1-3 | static almost no spread; day 1 dynamic 4,711 to 10,075 |
| low battery, busy chargers, late orders | cheaper than the baseline on 14 of 15 days, nothing missed or stranded |
| busiest charger removed, 24 runs | 16 robots stranded (version of 16.12: 19) |
| `break_it_b.py` with team 10's settings, 40 days | 0 broken (submitted version: 2) |
| faulty scheduler with router2, 22 runs | same symptom; the fixed file equals the baseline in all 22 |

**Corrected while reading the PDFs**
- **Section e of the design document** (very late orders) came from public day 2 with 35 orders, not from the normal day. Repeated: 3 and 4 orders over 2 h late
  in two runs, dropping them would save 9% and 5%.
- **"Unseen" days:** hidden-size 8001-8030 had helped to choose versions up to 19.12. They were only not used to find the changes of 27.12. Public
  8101-8200 are really new. Older sections of this log say "unseen" for both.

**Open, not examined:** with 35 orders, static public days 1-3 cost 6-32% more than with the version of 12.12 (39,357 / 64,224 / 27,546 then; 41,566-43,223 /
69,947-75,871 / 34,933-36,484 now). Router2 is not the reason (43,105 / 70,664 / 33,796 without it). Several runs shared the computer and these days stop on the
clock, which may explain a part. The normal grader days are not affected.

**Submission folder:** the final code, four papers, the report on team 08, the answer to team 10 and the grader's result files. `predictions_b.json`,
`faulty_scheduler_fixed.py` and `my_oracle_b.py` are only in `stage2/our_stage2/`; copy them if only the folder is handed in.

**The answer to team 10:** the PDF in the submission folder was rewritten on 27.12 at 21:06. Its source `docs/stage2/answer_to_team10/team09_response_to_team10.md`
was brought to the same text on 28.12 (checked word by word), so `tools/build_pdfs.py` builds the valid version.
