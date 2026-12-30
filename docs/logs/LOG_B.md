# Team 09 – part B test log, by theme

The same information as [`docs/logs/CHATLOG_1.md`](CHATLOG_1.md) (entries B1-B31, in date order), grouped by theme. **Since 16.12 this is the only
log we add to.** Every decision
keeps its reason, calculation and result. Repeats are removed, and numbers replaced by a later run are dropped unless a
decision rested on them. The old log is `CHATLOG_1.md`.

**Themes:** [1 Decisions](#1-all-decisions-on-one-page) · [2 How we measure](#2-how-we-measure) ·
[3 Safety](#3-safety-and-reliability) · [4 Static days](#4-static-days) · [5 Dynamic days](#5-dynamic-days) ·
[6 Speed](#6-speed) · [7 Final results](#7-final-results) · [8 Design decisions](#8-design-decisions-not-in-the-test-log) · [9 Still open](#9-still-open) ·
[10 Versions](#10-every-finished-version-and-the-files-removed)

**How to read it**
- **[log B7]** = the entry in `docs/logs/CHATLOG_1.md`. **plan B6** = the name of an idea. They are different numberings:
  log B6 is the waiting penalty, plan B6 is the availability cost.
- **[chat]** = from the work conversation of 14-16.12, not written in `docs/logs/CHATLOG_1.md`.
- **Old plan names:** until 15.12 the A plans were called F (F1 = A1 ... F6 = A6, F0 = the test bench) and the B plans U
  (U1 = B1, U5 = B5, U8 = B8, U12 = B12). Numbers B7, B9, B10 and B11 were never used, so no plan is missing there.
- **Baseline** = the lecturer's `baseline_b.py` with our router. **Best known** = `reference_b.json`.
- **Share** = part of the way from the baseline to the best known cost. Lower cost is better.
- **Win / tie / loss** = against the baseline; a tie is within 10%.
- Percentages are (new - old) / old. "The solution" changed over time, so each result names what it is compared with.
- **Dates** are in 2026, day.month: the day the test and decision were recorded in the log or in git. A test may have
  been run slightly earlier.
- Commands run from `project/stage2/our_stage2`; `bench.py` commands run from `project/stage2/bench`. Raw outputs: `measurements/` there.

---

## 1. All decisions on one page

| date | decision | main reason | measured effect | details |
|---|---|---|---|---|
| 05.12 | Router returns `None` for "no route" | `[]` counts as an invalid plan | 215-295 router errors per day -> 0 | [3.1](#31-router-errors-log-b1) |
| 12.12 | **Adopted:** charger margin | a removed charger stranded robots | 2 of 3 strandings removed; dynamic +1.9%, static -1.3% (noise) | [3.2](#32-charger-margin-adopted-log-b5-b7-b11) |
| 12.12 | **Adopted:** cross-exchange move, static only | the oracle showed a plan our moves could not reach | static -4.6% / -6.1%; dynamic got worse | [4.2](#42-cross-exchange-move-adopted-on-static-days-log-b8-b9) |
| 14.12 | **Adopted:** final choice with and without the margin, static | plain greedy beat us on 2 days | -3.0%, losses 2 -> 0 | [4.3](#43-final-choice-with-and-without-the-margin-adopted-log-b15) |
| 12.12 | **Adopted:** waiting penalty, dynamic | a robot waited 68 min, locked into one task | 294,881 -> ~203,000 on 13 days | [5.2](#52-waiting-penalty-adopted-log-b6-b20) |
| 14.12 | **Adopted:** plan A4, the same final choice on dynamic days | it worked on static days | -5.0%, losses 8 -> 4 | [5.3](#53-plan-a4--final-choice-with-and-without-the-margin-adopted-log-b18) |
| 14.12 | **Adopted:** waiting penalty 0.1 -> 0.05 | first tuned on only 13 days | -2.9% | [5.2](#52-waiting-penalty-adopted-log-b6-b20) |
| 15.12 | **Adopted:** plans B12 + B6, fast router + availability cost | search short of time; no robot free for new orders | -2.7% over 240 runs | [5.4](#54-plan-b6--availability-cost-adopted-together-with-b12-log-b28-b30), [6.2](#62-plan-b12--faster-router-adopted-together-with-b6-log-b26-b29-b30) |
| 18.12 | **Adopted:** promise raised to `{"improve": 0.9}` | the current version stays far above 90%, even 3x slower | 109-113% alone; 102-106% 3x slower; 0 of 10,000 sets below 90% | [7.2](#72-contract-log-b19-b24-b30) |
| 12.12, re-checked 14.12 and 15.12 | Contract stays `{"improve": 0.5}` (until 18.12) | the hidden search depends on machine speed | share 108% alone; 81% on a busy machine (earlier version) | [7.2](#72-contract-log-b19-b24-b30) |
| 14.12 | Rejected: A1 future orders | the estimate cannot predict the future | +2.0%, fixed version +0.2% | [5.5](#55-rejected-ideas) |
| 14.12 | Rejected: spike rules R1 / R2 | they move the bad days around | +2.6% vs A4 alone | [5.3](#53-plan-a4--final-choice-with-and-without-the-margin-adopted-log-b18) |
| 15.12 | Rejected: A2 spare time | robots get booked, new orders wait | -1.0% / +4.7% / +6.4% | [5.5](#55-rejected-ideas) |
| 15.12 | Rejected: A3 fairness | priority orders paid for it | +8.0% | [5.5](#55-rejected-ideas) |
| 14.12 | Rejected: more `replan()` search | the time guard stops it first | +0.8% / +0.1% | [5.5](#55-rejected-ideas) |
| 15.12 | Rejected: B3, more search at the start | the first event replans everything | +0.3% | [5.5](#55-rejected-ideas) |
| 15.12 | Rejected: B14 ruin-and-recreate | one move costs ~40 normal moves | public dynamic +3.0% | [5.5](#55-rejected-ideas) |
| 15.12 | Not built: A5 / B2, moving idle robots | almost no robot is idle when an order arrives | 89% of arrivals: no idle robot | [5.1](#51-where-the-dynamic-cost-comes-from-log-b14-b25) |
| 14.12 | Rejected: v3, final choice without the waiting penalty | the simulator does not see the cost of waiting | 8038 +24%, 8080 +63% | [4.3](#43-final-choice-with-and-without-the-margin-adopted-log-b15) |
| 15.12 | Rejected: B6 alone, and B6 at 50% / 200% | no gain, or worse than 100% | +0.4% to +1.6% alone | [5.4](#54-plan-b6--availability-cost-adopted-together-with-b12-log-b28-b30) |
| 15.12 | Rejected: B12 alone | worse on public dynamic days | +1.4%, 6 losses | [6.2](#62-plan-b12--faster-router-adopted-together-with-b6-log-b26-b29-b30) |
| 15.12 | Rejected: B12 + A2 | new orders wait even longer | public dynamic +9.9% | [5.5](#55-rejected-ideas) |
| 15.12 | Dropped: B13 | B12 already does it | – | [6.2](#62-plan-b12--faster-router-adopted-together-with-b6-log-b26-b29-b30) |
| 15.12 | Rejected: points system | it rewards things the grader charges for | not run | [5.6](#56-ideas-declined-before-building-chat) |
| 15.12 | Rejected: one map zone per robot | it only removes options | not run | [5.6](#56-ideas-declined-before-building-chat) |
| 15.12 | Rejected: more robots where orders were recent | order places are random | not run | [5.6](#56-ideas-declined-before-building-chat) |
| 15.12 | Rejected: new order goes to the next robot, or always to an idle one | the search already compares the real cost | not run | [5.6](#56-ideas-declined-before-building-chat) |
| 14.12 | Rejected: "orcas", one robot carrying another | the simulator does not allow it | not run | [5.6](#56-ideas-declined-before-building-chat) |
| 15.12 | Rejected: removing slow roads | a slow road can be the low-energy or only way | not run | [5.6](#56-ideas-declined-before-building-chat) |
| 16.12 | **Adopted, main solution:** B5 + B8 + B4 on B12 + B6, all days | charger queues and full charging cost time | static -5.6%, dynamic +0.5%, losses 4 -> 2 | [7.4](#74-plans-b5--b8--b4-together-on-b12--b6-adopted), [7.5](#75-the-main-solution-and-what-was-scrapped) |
| 16.12 | Backup only: B5 + B8 on static days only | loses more dynamic days | total 0.4% lower, but 4 losses against 2 | [7.5](#75-the-main-solution-and-what-was-scrapped) |
| 16.12 | Scrapped: testing B4, B5, B8 one by one, in pairs, or on the other variants | gains of 0.5-2% cannot be seen below ~8% | not run | [7.5](#75-the-main-solution-and-what-was-scrapped) |
| 17.12 | Rejected: B16, avoid tight charging, for a charger that disappears | helps only there, normal days get worse | 19 -> 11 robots stranded; normal dynamic days +4.5%, losses 2 -> 6 | [3.8](#38-plan-b16--a-fix-for-the-missing-charger-rejected) |
| 27.12 | **Adopted:** reserve fix, least battery only for blocked orders | team 10 found 2 days with an order we never deliver | both orders delivered; used on only 1 of 159 test runs (day 7173) | [3.9](#39-team-10s-break-and-the-reserve-fix-adopted) |
| 27.12 | Rejected: least reserve for every order | robots run nearly empty without need | +1.8% over 159 days | [3.9](#39-team-10s-break-and-the-reserve-fix-adopted) |
| 27.12 | Rejected: B15, "responder" robot | too few robots left for the known orders | public dynamic +6.7%, worse days 3 -> 7 | [5.7](#57-plans-b15-c1-and-c2--responder-and-reshuffle-by-work-time-rejected) |
| 27.12 | Rejected: C1, C2, B15 + C1, B15 + C2, reshuffle by work time | the rule never improves its plan | public dynamic +112% / +76% / +41% / +6.2% | [5.7](#57-plans-b15-c1-and-c2--responder-and-reshuffle-by-work-time-rejected) |
| 27.12 | **Adopted:** router2, low-energy routes on some maps, in `team09.py` | battery used now must be charged later | team 10's settings -4.7%, public +0.3% over 200 days; solves team 10's break too | [5.8](#58-plans-d1-to-d17-and-router2) |
| 27.12 | **Adopted, final version:** d17v6, fast first with protected orders, 3+ robots | leaves less open when new orders arrive | public -5% (200 days), unseen hidden-size -1.7% (not proven) | [5.8](#58-plans-d1-to-d17-and-router2) |
| 27.12 | Rejected: d1 to d5, d7 to d13, d15, d16, d17 to d17v3, d17v5 | no gain, or a gain only on known days | one table | [5.8](#58-plans-d1-to-d17-and-router2) |
| 16.12 | Stopped: running the special days again | the same random numbers give the same cost | 68 of 69 checks identical | [7.3](#73-the-three-versions-again-on-another-pc) |
| 12.12 | **Adopted:** search over order lists only | far smaller search space | = oracle on 9 of 10 tiny days | [8](#8-design-decisions-not-in-the-test-log) |
| 12.12 | Rejected: simulator inside the search | far too slow | – | [8](#8-design-decisions-not-in-the-test-log) |
| 12.12 | **Adopted:** `replan()` from the old plan and a new one | neither always wins | 116 against 74 wins | [8](#8-design-decisions-not-in-the-test-log) |
| 12.12 | **Adopted:** slow-machine safety | restarts were cut off | share 61% -> 70% on a slow machine | [8](#8-design-decisions-not-in-the-test-log) |
| 12.12 | **Adopted:** stop `replan()` with 2 s left | a late replan keeps the old plan | longest 3.04 s of 5 s | [8](#8-design-decisions-not-in-the-test-log) |
| 12.12 | Rejected: dropping very late orders | customers would get nothing | would save 3,348 (~5%) | [8](#8-design-decisions-not-in-the-test-log) |
| 12.12 | Rejected: promising 75% or 90% | likely missed on a slow machine | 16 expected points against 18 | [8](#8-design-decisions-not-in-the-test-log) |

---

## 2. How we measure

### 2.1 Tools
*Date: tools written 12.12; `bench.py` added 14.12*


| tool | what it does |
|---|---|
| `tools/diag_day.py` | rebuilds a static day like the grader; compares our estimate with the simulator per order; splits work into driving / charging / service |
| `tools/event_test.py` | injects events the grader never generates, with the 30 s / 5 s CPU limits; checks with the official `validate_b.check` |
| `tools/tune_dynamic.py` | tries one constant on 13 days (public 1-5, 1009, hidden 1-5, 77, 78) against the baseline |
| `tools/break_safe.py` | `break_it_b.py` with a 20 s limit on creating each day (why: [3.4](#34-random-harsh-days-log-b12-b13)) |
| `my_oracle_b.py` | exact oracle for tiny days: every split x every order, with the template's charging rule |
| `../bench/bench.py` | runs any version on seeds 8001-8100, stores every run in `results.db`, reports win / tie / loss with a noise verdict |

### 2.2 Noise, and the rule for judging a change [log B2, B10, B16]
*Date: spread measured 12.12; noise measured and rule set 14.12*

- **Why 100 days:** 3-13 days are too few to show the rare bad cases [log B14].
- **Why not one run:** small changes swing a dynamic day a lot. Day 8059 went 2,326 -> 8,209 from one different choice.
- **Calculation:** the same code twice on 100 dynamic days gave 1,157,168 and 1,148,144, a 0.4% difference. Most days
  were identical; a few were not (8045: 1,004 / 6,870), because the search stops on the CPU clock.
- **Rule:** judge on the 100-day total (the difference must exceed the noise band), the number of losses and the worst
  days. Never on one day.
- **Machine speed matters on hidden-size days:** the search stops at the 25 s guard, so the same seed gave 2,579 on our
  machine and 1,907 on Dmitry's faster one. Public static days are deterministic (day 1 repeated exactly: 2,432.15).
- **Commands:** `py bench.py run team09_b.py --tag current --repeat 2`, `py bench.py report current --vs <tag>`

- **How much really moves [chat]:** 79 of 100 dynamic days gave exactly the same cost in two runs. Days 8036, 8038 and 8048
  were lost with identical costs both times, so those losses come from our logic. 8016 was lost in one run and won in the
  other, so that one was noise.
- **Seen again on 16.12 on another computer:** the version before B12 + B6 gave 14,555 / 7,995 / 14,555 on public dynamic
  day 1 in three runs. Days 2 and 3 were the same every time (9,808 and 5,922).

Spread over 5 runs (version of 12.12, `--seeds 1 2 3 --runs 5`, `measurements/spread_stress_breakit/runs5.txt`):

| day | mean | min | max | stdev | baseline |
|---|---|---|---|---|---|
| 1 static | 1,775 | 1,746 | 1,889 | 64 | 4,687 |
| 2 static | 2,686 | 2,686 | 2,686 | 0 | 8,558 |
| 3 static | 962 | 962 | 962 | 0 | 2,645 |
| 1 dynamic | 7,946 | 6,664 | 9,115 | 889 | 13,200 |
| 2 dynamic | 10,905 | 7,815 | 13,857 | 2,990 | 33,247 |
| 3 dynamic | 5,331 | 5,331 | 5,331 | 0 | 55,308 |

Static days are stable. A dynamic day can vary by a factor of ~1.8 (13,857 / 7,815), still far below the baseline.

### 2.3 Changes in the measuring setup [log B13, B30]
*Date: 14.12 and 15.12*

- **14.12, new course files:** `fleet.py`, `grader_b.py` and `break_it_b.py` were replaced by the lecturer.
  `fleet.make_day` now raises `DayError` for a day it cannot make, instead of looping forever.
- **15.12, bench reset:** earlier runs used 4 days at a time; new runs use one day at a time (`--jobs 1`), like the
  grader. The old data (33 versions, 4,678 runs) is summarized in [`docs/logs/SUMMARY_before_reset.md`](SUMMARY_before_reset.md).
- **So do not mix totals from before and after the reset.** The same solution measured 1,063,649 on 100 public dynamic
  days before it and 1,091,611 after it.

### 2.4 When a change is accepted [chat]

*Date: 14.12*

1. Work in a test copy; the official files change only after it passes.
2. The 100-day total is lower by more than the noise.
3. No more losses to the baseline than now. A tie is within +-10% (team decision).
4. No errors or time failures, and the longest `replan()` stays under about 3.5 s.
5. "No day more than 2x worse" was also a target. It was given up for plan A4, whose 4 bad days still beat the baseline.
6. No values set per day or per seed (team): a rule must take its numbers from the day itself, or use one tested constant.
7. Then a check on hidden-size days and an entry in the test log, accepted or not.

**Trying rejected ideas again** is worth it only if the result was inside the noise **and** something relevant has changed.
The more variants we try, the more likely one looks good by luck, so a winner always needs a second run.

**How much the tie rule matters** (100 public dynamic days, win / tie / loss):

| version | tie = 10% | tie = 5% |
|---|---|---|
| before B12 + B6 | 92 / 4 / 4 | 92 / 4 / 4 |
| B12 + B6 | 89 / 8 / 3 | 93 / 1 / 6 |
| B12 alone | 91 / 3 / 6 | 91 / 2 / 7 |

So "B12 + B6 has the fewest losses" is true only with the 10% rule. Days 8006, 8008 and 8009 are 5-10% worse than the
baseline.

**Decision: no tie rule in the papers** *(team, 19.12)*: the design document, the bug hunt, `DECISIONS.md` and the version
map now count a day as worse whenever it costs more than the baseline. A plain count has no threshold to defend. Recounted
from the bench data of 16.12: final version 277 better / 3 worse of 280 runs (8036 +44%, 8080 +80%, 8082 +8%; all public
dynamic); the version before B5 + B8 + B4 had 7 worse days (4 with the 10% rule). Counts from before the bench reset
(14.12 and earlier) cannot be recounted and keep their "more than 10% worse" label.

---

## 3. Safety and reliability

### 3.1 Router errors [log B1]
*Date: 05.12*

- **Why:** a router error makes the robot's leg fail, and everything else depends on the legs.
- **Found:** our part A router returned `[]` for "no route" because part A forbade `None`. Part B counts `[]` as an
  invalid plan: 215-295 errors per day.
- **Decision:** `team09.py` returns `None` for an unreachable goal.
- **Why accepted:** it removes the cause and changes no valid route. 0 errors on every day since.

### 3.2 Charger margin (ADOPTED) [log B5, B7, B11]
*Date: added 12.12; re-checked 14.12*

- **Problem:** with a charger removed during the day, robots were stranded on days 1 and 2. They were driving to that
  charger with just enough battery, and `replan()` cannot change a robot's current task.
- **Idea:** a robot sent to a charger must arrive able to reach another charger (`CHARGER_MARGIN`).
- **Test:** `python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios no_charger --set CHARGER_MARGIN=True`

| charger removed | margin off | margin on |
|---|---|---|
| day 1 | stranded, 20,244 | not stranded, 11,158 |
| day 2 | stranded, 25,487 | not stranded, 8,287 |
| day 3 | stranded | still stranded: charger 15 is isolated and would need two planned stops (accepted limit) |

- **Cost on 13 + 13 normal days:** dynamic +1.9%, static -1.3%, both within noise.
  `python tools/tune_dynamic.py --name CHARGER_MARGIN --values 0 1 --mode dynamic` (and `--mode static`)
- **Known cost with very few chargers (5%):** stress day 3 dynamic cost 3,147, against 2,491 for the baseline (+26%,
  the same in 3 runs). With the waiting penalty off it cost 2,088; with the margin off, 1,150. The nearest other charger
  is far away, so robots carry big reserves and do ~2,900 s more work.
- **Why accepted (team):** a stranded robot cost 20,244-25,487 in this test, and the margin removed 2 of 3 strandings at no
  measurable cost on normal days. The loss appears only with 5% chargers; grading days have 8-12%.
- **Re-checked 14.12** after the final choice also tried plans without the margin (4.3, 5.3): same result, only day 3
  strands, so the protection was not weakened [log B19].

### 3.3 Unexpected events [log B4, B5]
*Date: 12.12*

- **Grader events:** 13 dynamic days gave 0 stranded / missed / warnings; longest `replan()` 1.75 s.
- **Events the grader does not generate:** an unknown kind, a fake `robot_stranded`, a removed road and slower charging
  caused no crash and no stranding.
- **Battery cut to 70%:** some orders were missed, but they had become physically impossible: the pickup was too far
  from every charger (`measurements/replan_reliability/small_battery_missed_check.txt`).
- **Command:** `python tools/event_test.py team09_b.py --seeds 1 2 3 --scenarios all --baseline`

### 3.4 Random harsh days [log B12, B13]
*Date: 12.12; course files fixed 14.12*

- **Why:** this is what another team will try against us: 2-6 robots, 10-35 orders, tight deadlines, breakdowns, small
  batteries, few chargers, one-way roads.
- **Result:** 67 valid days, 0 failures, longest `replan()` 2.98 s. Calculation: 59 of 60 random days + 8 of 10
  combined-attack days were valid, and all 67 passed.
- **Found, a bug in the course file:** try 51 (seed 8051) hung for 20 minutes. Only 6 buildings were serviceable and no
  two were 200 m apart, so `fleet.make_day` searched forever. With 6 robots it could also crash (`min()` of an empty
  list). We wrote `break_safe.py` to get past it; the lecturer's files of 14.12 fix it.
- **Commands:** `python tools/break_safe.py team09_b.py --tries 60 --start-seed 8000 --from-try 51`;
  combined attack: `--tries 10 --start-seed 9000 --params '{"campus": {"cap": 30, "charger_frac": 0.05}, "robots": 6, "tightness": 0.4}'`

### 3.5 Stress tests [log B11]
*Date: 12.12*

- **Why:** hidden days may be harder than public ones, and we wanted to know what breaks first.
- **Command:** `python ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3 --params '<params>'`

| test | params | days better than baseline | static, days 1 / 2 / 3 | dynamic, days 1 / 2 / 3 |
|---|---|---|---|---|
| low battery | `{"campus": {"cap": 30}}` | 5 of 6 | -12% / -33% / -8% | -88% / -84% / +1% |
| few chargers | `{"campus": {"charger_frac": 0.05}}` | 5 of 6 | -10% / -47% / -38% | -68% / -76% / **+26%** |
| busy chargers | `{"robots": 6, "campus": {"charger_frac": 0.05}}` | 6 of 6 | -20% / -6% / -8% | -1% / -47% / -38% |
| tight deadlines | `{"tightness": 0.4}` | 6 of 6 | -43% / -43% / -55% | -63% / -47% / -60% |
| 35 orders + 3 breakdowns | `{"orders": 35, "downs": 3}` | 6 of 6 | -68% / -59% / -79% | -50% / -59% / -60% |

- **Result:** 30 days, 0 stranded / missed / warnings / router errors; longest `replan()` 2.14 s. The +26% is the
  charger margin, explained in 3.2.

### 3.6 Safety check of the main solution
*Date: 16.12*

- **Why:** partial charging (B5) leaves robots with less battery, so we checked that nothing became less safe.
- **How:** `event_test.py` on public days 1-5 and hidden-size days 1-3 (the last three rows only), and `break_safe.py` on 60 + 10 harsh
  days as in 3.4. Raw output: `measurements/safety_16_12/`.

| test | main solution | plain B12 + B6 |
|---|---|---|
| 67 valid harsh days | 0 failures, longest `replan()` 3.14 s | 0 failures, 2.72 s |
| unknown event, fake `robot_stranded`, road removed (5 days each) | no problems | no problems |
| charging twice as slow (8 days) | no problems | no problems |
| battery cut to 70% (8 days) | 19 orders missed, cost 287,003 | 20 orders missed, cost 380,779 |
| **busiest charger removed (8 days)** | **7 robots stranded on 4 days, 4 orders missed, cost 427,899** | 5 robots on 4 days, 3 orders missed, cost 302,498 |

- **The weak spot is a removed charger.** It comes mostly from hidden day 3: 4 robots stranded and 246,657, against 2 robots and
  54,252. On the other 7 days the main solution is cheaper (181,242 against 248,246).
- **Is B5 the cause? No.** The same 8 days with one plan switched off:

| version | days with a stranded robot | robots stranded | cost |
|---|---|---|---|
| main solution | 4 | 7 | 427,899 |
| without B5 | 5 | 8 | 362,305 |
| without B8 | 4 | 4 | 218,159 |
| plain B12 + B6 | 4 | 5 | 302,498 |

- **Reading:** every version strands robots on 4-5 of the 8 days. Which robot is hit depends on where it happens to be at that
  moment, so 4, 5, 7 or 8 robots on 8 days is too little to blame one plan.
- **By our rule ("no worse than B12 + B6") this is a narrow fail**, on this one event. The lecturer's day generator does not
  make it; our tool does, and it always takes the busiest charger.

### 3.7 A charger that disappears: can it happen, and why our margin fails
*Date: 17.12*

**Can it happen in grading?**

| where | part of the grade | can the campus change? |
|---|---|---|
| hidden static days | 25% | no |
| hidden dynamic days | 20%, also for "no stranded robots" | not with the grader we have: `grader_b.py` gives the simulator no `world_change` function, and `fleet.py` makes no such event |
| **defence with a live change** | 10% | **yes:** a change we have not seen happens during a hidden day, and we explain what broke and why |

The document names `world_change` as a possible event, but does not say what changes. A removed charger is one possibility.

**Why a robot gets stranded.** `replan()` cannot change the task a robot is doing. If that task stops at the removed charger, the
robot still drives there, cannot charge, and needs enough battery to leave. The saved messages of 3.6, from the main solution, the
versions without B5 or B8, and plain B12 + B6 (at most 2 messages per day were printed):

| battery on arrival | messages |
|---|---|
| 0 or 1 | 15 |
| 5 to 15 | 6 |

So most of these robots arrived **without** the margin of 3.2. The code allows that in three ways:

1. **The reserve at the dropoff does not include the margin.** After a delivery a robot keeps only the energy to the nearest charger
   (`need = self.reserve(order.dropoff)`). It then arrives there with ~0, every stop is "unsafe", and
   `opts = tuple(opts or unsafe)` takes an unsafe one.
2. **The final choice may drop the margin.** Since A4 (5.3) one candidate is decoded with `margin=False`, also on dynamic days.
3. **The router may add its own charging stop inside a leg.** `_safe_stop` checks only the stops that we plan.

**Which one is it?** We traced 6 stranded robots of the current version (public days 1, 3 and 4, hidden day 3):

| what happened | robots |
|---|---|
| **3: the router added its own charging stop** and charged only enough to arrive with ~0 | 4 |
| the charge was interrupted when the charger disappeared | 1 |
| the plan arrived with 1 left, without the margin | 1 |

So the first guess (1, the reserve at the dropoff) was wrong.

### 3.8 Plan B16 – a fix for the missing charger (REJECTED)
*Date: tested and rejected by the team 17.12*

- **First version:** after a delivery, keep enough battery for a second charger. On the 8 days of 3.6 it stranded 9 robots on 7 days,
  against 7 on 4 days. It did not touch the real cause.
- **Second version (B16):** avoid legs where the router adds its own charging stop; take the options with the fewest risky stops;
  if none is safe, try two planned stops. Dynamic days only. Code: `stage2/experiments/b16/team09_b_b16.py`.
- **Test 1, a charger disappears:** the same 8 days, with the charger removed after 25%, 35% and 50% of the day (24 runs).
  "No-margin choice" is the part of A4 that may pick a plan without the margin (5.3).

| version | robots stranded | runs with a stranded robot | orders missed | cost |
|---|---|---|---|---|
| current version | 19 | 15 | 9 | 804,375 |
| current, without the no-margin choice | 19 | 15 | 11 | 912,209 |
| B16 | 21 | 17 | 11 | 916,995 |
| **B16, without the no-margin choice** | **11** | **11** | **7** | **740,187** |
| B16 + first version | 20 | 17 | 8 | 818,416 |
| B16 + first version, without the no-margin choice | 17 | 13 | 14 | 845,922 |

- **Test 2, normal days** (103 public dynamic days, the best row above, 4 days at a time):

| | current version | B16 without the no-margin choice |
|---|---|---|
| total cost | 1,115,789 | 1,166,544 (**+4.5%**, 90% range -1.7 .. +11.2) |
| win / tie / loss | 98/3/2 | 94/3/**6** |
| days better / same / worse | – | 41 / 8 / 54 |

- **Why rejected:** it loses 6 days to the lecturer instead of 2, and it probably costs more on normal days. Normal
  days are 20% of the grade; a removed charger is only one of the possible live changes in the defence (10%). Even with the fix 11
  of 24 runs still had a stranded robot.
- **What speaks for it:** 8 stranded robots fewer in 24 runs, and 8% lower cost on those days.
- **Not run:** the hidden-size normal days, because the rule "no more lost days" had already failed.
- **For the defence:** on public days 1-5 with the busiest charger removed, the current version cost 101,028 and the lecturer's
  solution 486,128 (3.6, one run). What breaks: a robot cannot drop the task it is doing, so it drives to the missing charger and
  may stop there. What still works: `replan()` gives its other orders to the other robots.

### 3.9 Team 10's break and the reserve fix (ADOPTED)
*Date: 27.12*

- **The break:** public days 7173 and 7337, dynamic, with 2 robots, 18 orders, 1 breakdown, battery 40, 5% chargers and 30%
  one-way roads. We never delivered order 17 / 15; team 10 delivered all orders. Files: `teamwork/stage2/break_report_from_team10/`.
- **Cause:** the reserve at a dropoff was the energy of the *fastest* route to a charger, not the least energy. No robot could
  arrive with that much, so no plan was accepted.

| day, order | our reserve | most a robot can arrive with | really needed |
|---|---|---|---|
| 7173, order 17 | 22 | 19 | 14 |
| 7337, order 15 | 19 | 18 | 15 |

- **Fix:** if an order cannot be done with the normal reserve even from a full charge at any charger (`_blocked_by_reserve`), it is
  planned with the least battery that still reaches a charger (`_least_battery_to_charger`). Nothing changes for other orders.

| day | baseline | before | with the fix |
|---|---|---|---|
| 7173 | 63,275, 1 missed | 24,499 to 24,886, 1 missed | **18,361, 0 missed** |
| 7337 | 45,418, 1 missed | 28,280, 1 missed | **25,239, 0 missed** |

- **Other days:** 159 runs (public 1001-1040 and hidden-size 1-10, static and dynamic; 20 days with battery 30; 39 days with team
  10's settings). The fix was used in one of them, day 7173. It was also never used on 8001-8100 dynamic.
- **Charger that disappears** (24 runs as in 3.6): 14 robots stranded against 17, inside the noise.
- **Rejected on the way:** the least reserve for *every* order. It solves both days too (19,191 / 17,567) but costs +1.8% over the 159
  days. Also using it whenever one robot position had no plan: replaced by the stricter rule above before a fair comparison.

---

## 4. Static days

### 4.1 Why hidden day 3 reached only 62% [log B3]
*Date: 12.12*

- **Is the day hard?** No: other random seeds gave 1,882 and 1,890, against a best known of 1,869.
- **Cause:** our fast estimate ignores **charger queues**. On the bad seed, 3 of 4 restarts found plans it rated ~1,900
  that really cost 2,711-3,273. The final `ctx.simulate` choice could rescue us only among 5 candidates.
- **Decision:** no direct fix. The cross-exchange move made the day less sensitive, and the faster router later raised
  its share from 69% to 91% (7.2). Two unused remedies are in section 9.
- **Command:** `python tools/diag_day.py --size hidden --seed 3 --rng 3000 3001 3002` (and `--budget 3`)

### 4.2 Cross-exchange move (ADOPTED on static days) [log B8, B9]
*Date: 12.12*

- **How we found it:** we compared with the exact oracle on 10 tiny days. With the oracle's charging rule we matched it
  on 9 of 10. Day 5 was 3.4% worse: 378.80 / 366.30 = 1.034.
- **Cause:** the better plan was ours with the two robots' lists swapped. Our own estimate preferred it, but moving one
  order at a time had to pass through worse plans. So the search failed, not the estimate.
- **Idea:** a move that swaps the tails of two robots' lists (`CROSS_P = 0.1`). Tiny day 5: 378.80 -> 366.30 (= oracle).

| 13 days, total cost | without | with | change |
|---|---|---|---|
| static, rng run 0 | 70,277 | 67,066 | -4.6% |
| static, rng run 1 | 72,251 | 67,818 | -6.1% |
| dynamic, rng run 0 | 205,819 | 235,489 | +14% |
| dynamic, rng runs 1-2 (mean) | 212,367 | 220,229 | +3.7% |

- **Why accepted on static days:** it fixes a proven search failure, and both static runs improved.
- **Why declined on dynamic days:** the total got worse in both measurements. We have no proven explanation for that loss;
  the decision rests on the numbers alone.
- **Margin on tiny days:** it cost 2.8-7.4% on 4 days (+1.7% in total) but beat the oracle on day 1, because it forces
  charging choices the oracle does not try (37 s less work).
- **Commands:** `python ../../../teachers/stage2/grader_b.py team09_b.py --tiny --seeds 1 2 3 4 5 6 7 8 9 10 --oracle my_oracle_b.py`;
  `python tools/tune_dynamic.py --name CROSS_P --values 0 0.1 --mode static [--rng-offsets 1]`

### 4.3 Final choice with and without the margin (ADOPTED) [log B15]
*Date: 14.12*

- **Why:** on 100 days the plain greedy baseline beat us on 8049 (+18%) and 8061 (+66%). Its plan, made without the
  margin, was never one of our candidates.
- **Change:** every candidate is also decoded without the margin, a greedy plan without it is added, and `ctx.simulate`
  picks the cheapest.
- **Result (100 static days):** 283,038 -> 274,611 (-3.0%); losses 2 -> 0. Public days 1-3: 1,746 / 2,686 / 962 ->
  1,652 / 2,489 / 962, share 101% -> 104%. Tiny day 4 also reached the oracle: 387.25 -> 360.70 [log B24].
- **Why accepted:** it removes both losses and lowers the total, and it cannot pick a plan the simulator rates worse,
  because the old candidates are still in the list.
- **Declined variant (v3):** also trying plans without the waiting penalty in the final choice. Dynamic days swung both
  ways (8038 +24%, 8080 +63%). Why: the simulator does not see the cost of locking a robot into waiting, so without the
  penalty it can prefer exactly the plans the penalty exists to avoid.

---

## 5. Dynamic days

Total cost on public days 8001-8100, for each adopted step:

| date | step | before | after | change | runs |
|---|---|---|---|---|---|
| 14.12 | plan A4 (5.3) | 1,152,656 | 1,094,976 | -5.0% | 2 x 100 days |
| 14.12 | waiting penalty 0.1 -> 0.05 (5.2) | 1,094,976 | 1,063,649 | -2.9% | 2 x 100 days |
| 15.12 | plans B12 + B6 (5.4) | 1,091,611 | 1,036,072 | -5.1% | 1 x 100 days, quiet machine after the bench reset |

### 5.1 Where the dynamic cost comes from [log B14, B25]
*Date: losses analysed 14.12; idle robots and charging measured 15.12*

- **Our losses to the baseline are lateness, not work** (work is within 5%). 65% comes from orders that arrived during
  the day. 35% comes from orders known at the start, planned right at their deadline and then hit by a breakdown (8082,
  order 5: 4,992 s late against 0).
- **It is on normal orders:** weighted lateness 31,736 against 16,853. On priority orders we beat the baseline.
- **Is a robot free when an order arrives?** On 12 days with 105 arriving orders, in 89% of cases none was, and those
  cases carry 100% of the lateness of such orders. Wait until pickup: 1,737 s, against 946 s when a robot was idle.
- **Idle time comes too late to help:** robots are idle 43% of the time, but mostly after the last orders (releases end
  at 60% of the day).
- **Charging has little to give:** of 41,790 s of charging on public days 1-3, only 6% is unused at the end of the day.
  Partial charging (plan B5) could help only through timing.
- **Conclusion:** gains must come from doing the work faster and keeping robots free. Plan B2 (positioning idle robots)
  has almost nothing to work with.

**The reasons we lose, most important first [chat, 14.12]** (6 lost days, 13,629 more weighted lateness than the baseline)
1. **Slow reaction to new orders (65% of the gap).** Every robot is booked for the known orders, and its current task cannot
   be changed. 8016, order 4: 2,200 s late against 0.
2. **Normal orders are pushed back again and again.** Late priority orders count x3, so each `replan()` moves them forward.
   8038, order 1: delivered at 6,118 against 3,521.
3. **No spare time (35%).** A delivery one second before the deadline costs nothing, so plans are tight and break when a
   robot goes down.
4. **The final choice sees only the orders known now.** This is the root of reasons 1-3.

Each reason led to a plan: 1 and 4 -> A1, 2 -> A3, 3 -> A2. All three failed (5.5).

**How orders arrive [chat, 15.12]** (from the course files)
- A public day has 18 orders, 3 robots and 1 breakdown; a hidden-size day has 35 orders, 5 robots and 2 breakdowns.
- Each order has a 50% chance of being known at the start. The others appear at their release time, usually one at a time:
  9.1 per public day and 16.6 per hidden-size day on average.
- Deadlines are 15-45 minutes of slack after the driving time, so a new order is urgent at once.
- Pickup places and release times are uniformly random: **there are no busy areas to predict**.

**The lost days, before and after B12 + B6 [chat, 15.12]** (bold = lost)

| day | baseline | before | now | what happened |
|---|---|---|---|---|
| 8009 | 13,310 | **15,458** | 14,438 | now a tie |
| 8016 | 7,809 | 6,430 | **8,644** | +10.7%, just over the limit |
| 8030 | 5,370 | **11,513** | 1,376 | fixed |
| 8036 | 10,956 | **13,553** | **17,142** | the only day both lose, and it got worse |
| 8038 | 21,073 | **31,518** | 19,494 | now a tie |
| 8080 | 1,240 | 1,292 | **2,472** | a very cheap day: the difference is only 1,232 |
| 8082 | 3,970 | **7,455** | 2,922 | fixed |

- On the 3 days we still lose, most lateness is on orders that arrived during the day, mainly priority orders on 8016 and
  8036.
- **Day 8036 has a second cause:** our robots waited 1,476 s at chargers, against 30 s for the baseline. This is the case
  for plan B8 (section 9).

### 5.2 Waiting penalty (ADOPTED) [log B6, B20]
*Date: added 12.12 (0.1); re-tuned 14.12 (0.05)*

- **Why:** dynamic day 1 was 6% worse than the baseline. Robot 0 stood at the pickup of order 9 from t=0 until its
  release at t=4,080 (4,080 / 60 = 68 minutes), locked into that task while orders 5 and 7 needed it (~4,000 lateness).
  In a static view waiting is free, so the search saw no problem.
- **Idea:** each second a robot would wait at a pickup costs `WAIT_PENALTY`, on dynamic days only.
- **First tuning (13 days):** 294,881 -> ~203,000 with 0.1, and no day worse than the baseline.
- **Re-tuning on 100 days, because 13 were few.** Compared with 0.1 in the same kind of run (1,091,313):

| penalty | total | change |
|---|---|---|
| 0 | 1,699,103 | +56%, 15 losses: the penalty is essential |
| **0.05** | 1,064,566 | -2.5% |
| 0.2 | 1,076,606 | -1.4% |
| 0.3 | 1,089,053 | -0.2% |

- **Confirmed with a second run:** mean 1,063,649 against 1,094,976 = **-2.9%**, noise band +-0.7%, so it is real.
  Losses stayed at 4; late orders fell from 7.2 to 6.9 per day.
- **Hidden size:** a first 10-day run showed +2.2%, which was noise: in the 30-day run the same 10 days gave -4.6%. On
  30 days: 758,246 against 768,812 = -1.4%, 10 better / 10 same / 10 worse, 90% range -8.4% .. +6.8%. So there is no
  sign that 0.05 is worse on grading-size days.
- **Why accepted (team):** 0.05 is a real gain (-2.9% against noise of +-0.7%) for a one-number change.
- **Why the others were declined:** 0 brings back the waiting problem (+56%, 15 losses); 0.2 and 0.3 gained less than 0.05
  (1 run each).
- **Known cost:** big single-day swings both ways (8048 -76%, 8022 +809%).

### 5.3 Plan A4 – final choice with and without the margin (ADOPTED) [log B18]
*Date: 14.12*

- **Change:** the static rule of 4.3 is also used on dynamic days.
- **Result:** 1,152,656 -> 1,094,976 = **-5.0%**, noise band +-1%, so it is real. Losses 8 -> 4; longest `replan()` 3.1 s.
  Hidden size, 10 days, against the version before 4.3: static -9.0%, dynamic -4.7%, better than the baseline on 10 of
  10 in both modes.
- **Why accepted:** the gain is five times the noise band, and losses to the baseline were halved.
- **Known cost:** 4 days became more than 2x worse (8031 x2.8, 8054 x2.7, 8059, 8030), all still better than the
  baseline. It is not low batteries: robots end with the same or more. Many switches are near-ties early in the day that
  change the rest of it.
- **Rules tried against those days (rejected):**
  - R1, no switch at the start of the day: +2.6% against A4 alone. Fixed 1 of 4 bad days, lost the gains on 8045, 8051
    and 8064.
  - R2, switch only if the gain is at least one service time of lateness: worse than before A4 on 12 test days.
  - R1 + R2: worse still.

### 5.4 Plan B6 – availability cost (ADOPTED together with B12) [log B28, B30]
*Date: tested and adopted 15.12*

- **Why:** an arriving order usually finds no free robot (5.1).
- **Calculation, per robot:** cost = p x 680 x (1 - exp(-lam x D))
  - D = seconds the robot stays busy, counted only until the last release seen
  - lam = orders known at the start / release window
  - 1 - exp(-lam x D) = the chance that a new order arrives while the robot is busy
  - 680 = measured average weighted lateness of an order that arrived while no robot was free
- **Tuning (100 public dynamic days, against 1,063,649):**

| p | on the solution | on B12 |
|---|---|---|
| none | 0% | +1.4% |
| 50% | +0.4% | +1.1% |
| **100%** | +1.6% | **-1.9%** (second run the same: 1,043,390 / 1,043,038) |
| 200% | +1.5% | -1.0% |

- **Reading:** B6 alone does not help, and B12 alone is worse on public dynamic days. Together at 100% they gain, with 3
  losses (solution 4, B12 alone 6).
- **Hidden dynamic, 30 days, against 758,246:** B12 -5.1% (90% range -11.6% .. +2.0%); B12 + B6 -0.9% (-8.4% .. +7.5%).
- **The three versions on 30 hidden-size dynamic days:** before 758,246 (29/1/0), B12 + B6 751,250 (29/1/0), B12 alone
  719,895 (29/0/1). B12 alone looks best there, but the difference is inside the uncertainty.
- **Example of the cost [chat]:** about 9 orders arrive in 8,640 s, so lam = ~0.001 per second. Keeping a robot busy for 10
  minutes gives a 45% chance of a new order: 0.45 x 680 = ~300. For 5 minutes it is ~180, for 20 minutes ~480.
- **Adoption test on a quiet machine, 240 runs per version:**

| days | baseline | solution before | B12 + B6 | change |
|---|---|---|---|---|
| public 8001-8100 static | 786,467 | 279,080 (88/12/0) | 274,903 (88/12/0) | -1.5% |
| public 8001-8100 dynamic | 2,835,651 | 1,091,611 (93/2/5) | 1,036,072 (90/7/3) | -5.1% |
| public 1-3 static | 15,889 | 5,104 | 5,104 | 0% |
| public 1-3 dynamic | 101,755 | 24,135 | 32,469 | **+34.5%** |
| hidden 17 days static | 294,308 | 113,660 (17/0/0) | 107,141 (17/0/0) | -5.7% |
| hidden 17 days dynamic | 1,019,444 | 391,685 (17/0/0) | 398,494 (17/0/0) | +1.7% |
| **all 240** | 5,053,514 | 1,905,275 (221/14/5) | 1,854,183 (218/19/3) | **-2.7%** |

  (win / tie / loss in brackets)
- **Is it one lucky day?** The biggest swing is 8004 (-25,267). Without it, public dynamic is still -2.9%. Day by day:
  30 better / 37 tie / 33 worse. Largest losses: 8057 +9,663, 8059 +6,676.
- **Why accepted (team, 15.12):** lower total (-2.7%), fewer losses to the baseline (5 -> 3), and a higher contract share
  (104% -> 108%). The previous files were in `stage2/backups/base/` (deleted 18.12, in git commit 92c1fea).
- **Checked again on 16.12 on another PC (7.3):** -1.5% on the same 240 runs, but +0.6% with 40 more hidden-size runs.
- **What speaks against it:** with a 5% tie rule it has more losses than before (6 against 4, see 2.4). And the gain comes from the public days. On the 34 hidden-size runs, which are like the grading
  days, it is neutral: static 113,660 -> 107,141 (-6,519) and dynamic 391,685 -> 398,494 (+6,809), together
  505,345 -> 505,635 (+0.1%).
- **Why B6 alone was declined:** no gain at any p (+0.4% to +1.6%). Why p = 50% and 200% were declined: both were worse than
  100% on B12. B6 probably
  helps only together with B12 because the faster router leaves the search time to act on the cost [chat]; this was not
  tested.
- **Known weak spot:** public dynamic days 1 and 2: 7,995 -> 11,816 and 9,808 -> 15,649. Day 1 is only 10% below the
  baseline (11,816 against 13,200).

### 5.5 Rejected ideas

**A1 – score plans against made-up future orders** [log B17] – *14.12*
- **Why we tried it:** 65% of the gap comes from orders we do not know yet. Add to each candidate the cost of serving a
  few made-up orders, drawn from the day's own known orders and arrival rate.
- **Result:** +2.0%, and 3 replans over the 5 s limit (old plan kept; 8064: 1,313 -> 11,508).
- **Why it failed:** time was checked only between candidates; 4 scenarios are noisy (8043: 1,512 -> 6,880); one made-up
  order that fits nowhere counted as missed (7,200 x weight) and decided alone.
- **Fixed version:** hard time stop, up to 40 scenarios, switch only above 2 standard errors, unfittable scenarios
  dropped, real pickup-dropoff pairs. Result +0.2%, 20 days better / 23 worse. As the judge for A4: +2.6% against A4
  alone.
- **Why rejected:** made-up orders can be scored only with our estimate, which ignores charger queues and cannot know
  where real orders will come from.

**A2 – spare time before deadlines** [log B22] – *15.12*
- **Why we tried it:** 35% of the gap is tight plans broken by a breakdown. Plan as if each deadline were earlier by a
  share of (deadline - release).
- **Result (against 1,063,649):** share 0.1 -> 1,053,224 (-1.0%, but 6 losses instead of 4-5); 0.2 -> +4.7%; 0.3 -> +6.4%.
- **Why rejected:** at 0.3, lateness of known orders fell 321,927 -> 287,984 (-33,943), but lateness of later orders
  rose 619,367 -> 718,552 (+99,185). Robots are booked back-to-back, so new orders wait. Relaxed orders also get the
  biggest buffer (2,700 s window -> 810 s, 900 s window -> 270 s), which distorts urgency, and the final choice prefers
  plans that look good only against the false deadlines.
- **With B12:** public dynamic +9.9%, hidden dynamic +8.3%, 7 losses [log B26].

**A3 – fairness, long delays cost more** [log B23] – *15.12*
- **Why we tried it:** normal orders carry 75% of dynamic lateness, and some were pushed back for hours. Count lateness
  as late x (1 + k x late / window).
- **Result (against 1,063,649):** k = 1 -> 1,148,881 (+8.0%, 6 losses); with A2 at 0.1 -> 1,141,754 (+7.3%, 7 losses).
  k = 0.5 and 2 were not run in full.
- **Why rejected:** normal-order lateness rose (712,595 -> 739,241) instead of falling, and priority orders paid most
  (228,699 -> 285,738, +25%). The final choice optimised a penalty the grader does not have.

**More `replan()` search** [log B21] – *14.12*
- **Why we tried it:** `replan()` used at most 3.2 s of its 5 s.
- **Result:** 1,500 steps per order -> 2,250: +0.8%; -> 3,000: +0.1%. The solution itself moves 0.2% between runs.
- **Why rejected:** on hard events the time guard (2 s left) stops the search first; on easy ones 1,500 steps already
  find the same plan.

**B3 – 3x more search at the start of dynamic days** [log B25] – *15.12*
- **Idea:** a better first plan for the day might save cost later.
- **Result:** 1,067,020 against 1,063,649 (+0.3%), 4 losses.
- **Why rejected:** the first event replans everything, so a better first plan does not last.

**B14 – ruin-and-recreate move** [log B27] – *15.12*
- **Why we tried it [chat]:** hidden static days are short of search time (6.1), so better moves should pay off there.
- **Idea:** in 1% of the search steps, remove 2-5 orders with nearby pickups and re-insert each at its cheapest place.

| against the solution | B14 | B12 + B14 | B12 alone |
|---|---|---|---|
| hidden static, 10 days | +3.5% | -28.9% | -34.5% |
| hidden dynamic, 10 days | -5.1% | +2.0% | -0.4% |
| public static, 100 days | -0.2% | +0.6% | -0.3% |
| public dynamic, 100 days | +3.0% | +4.0% | +1.4% |

- **Why rejected:** one such move costs about 40 normal moves, so time-limited days get fewer moves. The hidden dynamic
  gain (10 days, 1 run) did not hold on 100 public days.
- **Not tried:** a smaller share (0.3%), or only inside `replan()`. Rated low [chat].

**A5 / B2 – moving idle robots ahead** [log B23, B25] – *15.12, not built*
- **Idea:** send an idle robot towards the place where the next order is likely to appear.
- **Versions of B2 [chat]:** B2a, charge at the nearest charger; B2b, wait at the charger best placed for the robot's own part
  of the map; B2c, follow recent orders. A robot can wait only at a charger: the simulator knows just "deliver" and
  "charge". Charging in steps of ~30 s would keep it free for new orders.
- **Why declined:** A5 needed A1's model of future orders, which failed. B2's measurement then showed there is little to
  gain: in 89% of arrivals no robot is idle, and the idle time comes mostly after the last orders (5.1).

### 5.6 Ideas declined before building [chat]

*Date: 15.12; "orcas" 14.12*

| idea | why declined |
|---|---|
| **Points system:** +100 per delivery, +1 for moving, -1 for idling | the grader charges 0.05 per second of driving, so paying for movement costs money; idling is free; every order is delivered already |
| **One map zone per robot** | most orders cross zones; one zone can have three urgent orders while another robot is idle; a breakdown leaves a zone empty. The search can already choose zone-like plans, so a fixed rule only removes options |
| **More robots where orders were recent** | order places are uniformly random, so a "busy area" is chance |
| **New order to the next robot in line, or always to an idle one** | ignores distance and battery. A busy robot that finishes next to the pickup can be faster. `replan()` already compares the real cost for every robot |
| **"Orcas":** one robot carries another on long trips | the simulator has no such task. It would also use two robots for one parcel, while too few free robots is our main problem |
| **Removing slow roads** | a slow road can be the low-energy way or the only way. Only a road that is both slower and uses more energy can go, and the better A* guess already skips those |
| **Tabu search or a genetic algorithm** instead of annealing | usually not better, so not worth switching |
| **A more stable search** (fixed number of steps) | does not fix dynamic losses, because they repeat exactly (2.2) |

### 5.7 Plans B15, C1 and C2 – responder and reshuffle by work time (REJECTED)
*Date: 27.12*

- **B15:** one robot, the responder, holds at most one order known at the start, so it is soon free for new orders.
- **C1 / C2 (team):** at every event all waiting orders are shared out again by work time (drive, wait, delivery, charging) and
  weight. C1 has a responder that holds one waiting order, C2 has none. **B15 + C1 / B15 + C2:** that plan is one more start of B15's search.
- **How:** dynamic days with the reserve fix, 1 run: public 8001-8100. Hidden-size 1-10: 2 runs, with and without the fix (never used there).

| version | public, total | change | worse than the baseline | hidden-size, change |
|---|---|---|---|---|
| **main + reserve fix** | **1,074,486** | – | **3 days** | – |
| B15 + C2 | 1,140,911 | +6.2% | 7 | +9.6% (noise) |
| B15 | 1,146,636 | +6.7% | 7 | +4.5% (noise) |
| B15 + C1 | 1,517,204 | +41% | 18 | +36% |
| C2 | 1,889,903 | +76% | 32 | +137% |
| C1 | 2,281,794 | +112% | 42 | +141% |

- **Noise on hidden-size days:** the main solution itself cost 221,250 and 254,071 in its two runs (15% apart).
- **Why C1 and C2 failed:** the rule picks the best-looking next order and never goes back; the search improves the whole plan.
- **Why the responder failed:** a public day has 3 robots, so the other two carry nearly all known orders. With 2 robots (day 7173)
  B15 cost 45,604 against 18,361.
- **What spoke for them:** B15 + C1 won day 8036 (8,046 against the baseline's 10,956). On hidden-size day 3, B15 cost 7,884 / 8,364
  against 14,641 / 14,372, but this is one day.
- **Reliability:** no missed orders, stranded robots or failed plans in these runs; longest `replan()` 3.34 s.
- **Raw results:** `project/stage2/our_stage2/measurements/plans_b15_c_27_12/`. **Code:** removed, see `docs/stage2/rejected/README.md`.
- **Not tested then:** a responder only with 4 or more working robots; tested as d3 (5.8).

### 5.8 Plans d1 to d17 and router2
*Date: 27.12*

- **Current** below = submitted + reserve fix (the version before this section's decisions). Test days, all dynamic unless it says static: public 8001-8100 (1 run), hidden-size 1-10 (2 runs), public static
  8001-8040, hidden-size static 1-10, and 40 days with team 10's settings (7150-7189 without 7170, and 7337). "–" = the plan does not change these days.
- **Reliability:** no missed order, stranded robot, failed plan or time failure in any of these runs.
- **Names:** v2, v3 ... are later versions of a plan. d14 became router2.

**Part 1, with the normal router (router1), against current:**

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

**router2** (from d6): battery costs half of its charging time, but only on maps with a battery under 50 or with chargers close by (the average
building needs at most 17.2% of the battery to a charger; d6 helped there). Elsewhere it returns the fastest route as before.

| days | change against router1 |
|---|---|
| team 10's settings (40) | **-4.7%** (19 better, 7 worse) |
| public dynamic 8001-8100 | -0.9% (the rule was chosen on these days) |
| public dynamic 8101-8200, unseen | +1.4%; -2.2% on the 29 changed days where it is active |
| public static | -0.4% |
| hidden-size 1-10 | not active on any of these maps |

- **It also solves team 10's break without the reserve fix** (18,122 / 20,194 on 7173 / 7337), because it removes the cause. Both stay: the fix protects
  the maps where router2 is not active.
- **Decision (team): in `team09.py` since 27.12.** `LOW_ENERGY_ROUTES = False` gives router1. The team confirmed that a part B
  router may return a route that is not the fastest.

**Part 2, with router2, against current + router2:**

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

**Checks on days no plan was chosen on:**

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

**Official grader run of the final version** *(27.12, `project/stage2/our_stage2/results/final_27_12/`)*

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

**What we learned:**
1. **The search is good enough.** More or better search (d2, d4, d9) gives the same plans on about half of the days.
2. **More plans to choose from do not help on dynamic days** (d1, d7, d10, d15): the simulator knows only today's orders.
3. **Holding a robot back costs more than it brings** (B15, C1, d3, d12), also with 5 robots.
4. **On hidden-size static days nothing may cost time:** d1, d10 and d11 were 7-9% dearer there. The promise is measured on these days.
5. **Saving battery pays off on maps with a small battery** (d6, router2).
6. **A gain on known days is not a result.** d17, d17v4 and d13 looked fine on the usual days and did not hold on unseen hidden-size days or new public days.
   The same code differs by up to 15% between runs on hidden-size days.
7. **Our "97 better / 3 worse" is optimistic:** on 8101-8200 the version with router1 is worse than the baseline on 8 days (6 of them by more than 10%).
   Over both sets: 189 better, 11 worse; the total is 62% below the baseline on both.

**Raw results:** `project/stage2/our_stage2/measurements/plans_d_27_12/`. The test files and their scripts were deleted on 27.12 (never in git);
what every plan did is in the tables above and in `docs/stage2/rejected/README.md`.

---

## 6. Speed

### 6.1 Is the search short of time? [log B25]
*Date: 15.12*

- **On hidden static days, yes.** With twice the budget, hidden day 3 went 2,413 -> 1,892 (-22%) and day 78 went
  4,942 -> 4,621 (-6.5%).
- **The router takes about half:** 10.6 s of 20 s on hidden day 3.
- **What reuse could save:** reusing a route computed at a higher battery would avoid 36% of the route computations;
  reusing only full-battery routes, 10%.

### 6.2 Plan B12 – faster router (ADOPTED together with B6) [log B26, B29, B30]
*Date: tested and adopted 15.12*

- **Change:** the router keeps the campus map between requests (it still detects a changed campus) and computes the exact
  "relaxed" A* guess once per goal. The scheduler reuses a higher-battery route when it has no charging stop and fits.
- **Why the old router was slow [chat]:** it forgot everything after each request (~7,500 per hidden-size day), and its
  straight-line guess was weak: real roads are longer and up to 2.2x slower. B12 includes plan B1, the route reuse.
- **Is it still exact?** 2,500 random routes on 5 days: the same time on every route, the same no-route answers, 0
  errors, about 4x faster.
- **Result before the reset (4 days at a time):** hidden static -34.5% with no day worse; public static -0.3%; public
  dynamic +1.4% with 6 losses.
- **Why the gain looks smaller later:** one day at a time, hidden static improved 5.7% (with B6, 17 days).
- **Why accepted with B6:** the same routes in a quarter of the time, so hidden static days get more search.
- **Why declined alone:** public dynamic days got worse (+1.4%, 6 losses instead of 4), while B12 + B6 has the same static
  results and is better there. The loss is the same in both runs, so it is
  not noise. The likely cause [chat]: the search cools down with the time used, so a faster router leads it to different
  plans. Testing the router without the route reuse would separate the two parts; this was not done.
- **Why plan B13 was dropped:** B12 already keeps the campus map, so nothing was left to do.

---

## 7. Final results

**The main solution since 16.12 is in 7.5.** Sections 7.1 and 7.2: version with B12 + B6, 15.12. The 240-run comparison is in 5.4.

### 7.1 Official grader runs [log B24, B30]
*Date: 15.12*


| days | our cost | baseline |
|---|---|---|
| public static 1 / 2 / 3 | 1,652 / 2,489 / 962 (share 104%) | 4,687 / 8,558 / 2,645 |
| public dynamic 1 / 2 / 3 | 11,816 / 15,649 / 5,004 | 13,200 / 33,247 / 55,308 |
| hidden dynamic 1 / 2 / 3 | 18,597 / 51,028 / 8,529 | 41,690 / 86,232 / 11,053 |
| personal day 1009 static / dynamic | 707.5 (= best known) / 2,577 | – / 39,070 |
| tiny days 1-5 | 351.80 / 256.75 / 345.45 / 360.70 / 366.30 | – |

- Tiny days 2-5 equal the oracle; day 1 is 1.85 below it (why: 4.2).
- **Compared with the version before, on hidden dynamic 1-3:** 11,794 / 42,925 / 6,870 -> 18,597 / 51,028 / 8,529, so
  all three got worse. On all 17 hidden dynamic days the change is +1.7%.
- **Reliability:** no errors or violations in the 240 runs; longest `schedule()` 23.5 s of 30 s, longest `replan()`
  3.04 s of 5 s. `break_it_b`, 8 tries: no failure.

**Again with the main solution and the 90% promise** *(18.12; these are the files in `results/`, grader output in
`results/grader_output_18_12.txt`; replaced by the run of 19.12)*

| days | our cost | baseline |
|---|---|---|
| public static 1 / 2 / 3 | 1,978 / 2,313 / 940 (share 103%, contract met) | 4,687 / 8,558 / 2,645 |
| public dynamic 1 / 2 / 3 | 9,455 / 11,551 / 8,537 | 13,200 / 33,072 / 55,308 |
| hidden static 1 / 2 / 3 / 4 / 5 / 77 / 78 | share 101 / 112 / 99 / 98 / 99 / 128 / 119%: **110% together, 90% promise met** | – |
| hidden dynamic 1 / 2 / 3 | 13,371 / 47,931 / 9,910 | 41,690 / 86,232 / 11,053 |
| personal day 1009 static / dynamic | 707.5 (= best known) / 3,411 | 828 / 39,070 |
| tiny days 1-5 | 345.95 / 251.05 / 344.85 / 360.70 / 355.80 | oracle 353.65 / 256.75 / 345.45 / 360.70 / 366.30 |

- **Reliability:** 0 errors, 0 missed orders, 0 stranded robots. Longest `schedule()` 22.4 s of 30 s, longest `replan()`
  2.28 s of 5 s.
- **Against 15.12:** public static day 1 is worse (1,652 -> 1,978) but days 2 and 3 better. Hidden dynamic: 18,597 / 51,028 / 8,529 -> 13,371 / 47,931 / 9,910, so
  days 1 and 2 better, day 3 worse.
- **Grader warnings:** prediction 3 dynamic is more than 30% off (explained in `PREDICTIONS_ANALYSIS.md`); we beat our
  oracle on tiny days 1, 2, 3 and 5, because the oracle always charges to full (plan: explain or extend the oracle).

**Checks of 19.12** (after the code cleanup; scratch copies and outputs, not in the project)
- **Code cleanup:** the cleaner scheduler and router give identical plans on 9 days without the clock, identical routes on
  4,200 requests, and the 18.12 costs on public days 1-3; personal day 1009, hidden-size day 1, tiny days and 6 unknown-event
  tests: 0 errors, 0 stranded.
- **Bug hunt rerun with today's router:** the faulty scheduler gives every number of the report on all 22 day runs; the fixed
  one equals the baseline everywhere. Only change: the baseline of public day 2 dynamic is now 33,072 (report: 33,247).
- **Extended oracle** (also tries every charging choice: full or just enough at any charger): tiny days 1-10 at or below our
  cost on all 10 (ours +3.3% in total: 3,127.15 against 3,028.5; equal on days 6 and 9). The "BEATS your oracle" warning is gone.
- **Design document finished** (`docs/stage2/submission/DESIGN.pdf`, 3 pages).

**File names** *(team, 19.12)*: the code was renamed to `team09_scheduler.py` / `team09_router.py` for a few hours on 19.12 and
then back to `team09_b.py` / `team09.py`, because the task's hand-in list asks for `teamNN_b.py` and the part A file.

**Official run of the final code** *(19.12, as `team09_b.py` / `team09.py`; these are the files in `results/` now, printout
`results/grader_output_19_12.txt`; the 18.12 files are in git commit 0bf356a)*

| days | our cost | baseline |
|---|---|---|
| public static 1 / 2 / 3 | 1,978 / 2,313 / 940 (share 103%) – the same as 18.12 | 4,687 / 8,558 / 2,645 |
| public dynamic 1 / 2 / 3 | 7,019 / 11,551 / 8,537 (18.12: 9,455 / 11,551 / 8,537) | 13,200 / 33,072 / 55,308 |
| hidden static 1 / 2 / 3 / 4 / 5 / 77 / 78 | 2,014 / 16,805 / 1,919 / 1,905 / 10,698 / 6,290 / 3,278: share 100 / 108 / 97 / 99 / 114 / 106 / 118%, **110% together** | – |
| hidden dynamic 1 / 2 / 3 | 14,532 / 41,025 / **11,100** (18.12: 13,371 / 47,931 / 9,910) | 41,690 / 86,232 / 11,053 |
| personal day 1009 static / dynamic | 707.5 (= best known) / 3,411 | 828 / 39,070 |
| tiny days 1-5, new oracle | 345.95 / 251.05 / 344.85 / 360.70 / 355.80 | oracle 323.40 / 223.75 / 337.95 / 352.30 / 354.35 |

- **Reliability:** 0 errors, 0 missed, 0 stranded. Longest `schedule()` 25.4 s of 30 s, longest `replan()` 3.16 s of 5 s.
- **Same code as 18.12, other numbers on the days that stop on the clock** (dynamic days and hidden-size days; 2.2). The run
  of the same code under the name `team09_scheduler.py` a few hours earlier gave 111% / hidden dynamic 14,746 / 53,588 / 10,900.
- **Kept as it came out (team, 19.12; rule in 2.4: the first run counts).** Two consequences: hidden day 3 dynamic is 0.4% above
  the baseline (11,100 against 11,053; our runs of it: 8,529 to 11,100), and public day 1 dynamic is now 0.54 of its prediction,
  a second gap over 30% (explained in `PREDICTIONS_ANALYSIS.md`: the waiting penalty, as for day 3).

### 7.1b Predictions against the final version
*Date: 17.12*

- 5 of 6 days are within 30% (0.73 to 0.94). Only day 3 dynamic is not: 8,537 against 27,000 (0.32). In the official run of
  19.12 day 1 dynamic gave 7,019 (0.54), a second gap; same reason.
- **Reason:** updates in the code after the prediction, mainly the waiting penalty (5.2). Details: `PREDICTIONS_ANALYSIS.md`.

### 7.2 Contract [log B19, B24, B30]
*Date: promise fixed 12.12; re-checked 14.12 and 15.12*

Share on hidden static days, each day run alone:

| version | together | day 1 | 2 | 3 | 4 | 5 | 77 | 78 |
|---|---|---|---|---|---|---|---|---|
| 14.12 | 98% | 95 | 107 | 100 | 96 | 98 | 103 | 79 |
| 15.12, before B12 + B6 | 104% | 93 | 109 | 69 | 96 | 96 | 132 | 97 |
| 15.12, B12 before adoption (static days are the same with B6) | 102% | – | – | 83 (weakest) | – | – | – | – |
| **15.12, B12 + B6** | **108%** | 95 | 103 | 91 | 100 | 108 | 143 | 107 |

- **Why we still promise only 50%:** the result depends on the machine. With two graders running at once, the 14.12
  version fell to 81%. The slow-machine calculation is in `measurements/promise/PROMISE_NOTES.md`.

**Slow-machine check of the current version** *(17.12)*
- **Why:** since the last check (12.12) the router became ~4x faster and B5, B6, B8 were added. A higher promise gives more points.
- **How:** the same file with other time guards, so that the search stops earlier (`SCHEDULE_MIN_LEFT` 5 -> 17.5 and 21.67,
  `REPLAN_MIN_LEFT` 2 -> 3.5 and 4). The 7 hidden-size static days with a known best cost, 3 runs with other random numbers (`--rng 0 1 2`),
  one day at a time.

| computer | share of the 7 days together, 3 runs | weakest single day | longest `schedule()` |
|---|---|---|---|
| this PC | 110 / 109 / 113% | 96% | 23.3 s |
| 2x slower | 113 / 111 / 111% | 94% | 12.7 s |
| 3x slower | 106 / 102 / 103% | 87% | 8.5 s |

- **On 12.12 a 2x slower computer gave 63-75%.** Now even a 3x slower one stays above 100%.
- **Chance to fall below 90%:** 0 of 10,000 random sets of 5 of these days, at every speed. The worst 5% of the sets gave 97% at 3x slower.
- **Dynamic days, 2x slower** (17 hidden-size days): 17 wins, 0 losses, no errors, longest `replan()` 1.59 s. Cost +5.7% against normal speed.
- **Limits of this check:** only 7 days have a known best cost, and some of them were used while we built the solution. On 30
  other hidden-size static days we cost 27% of the baseline, against 37% on these 7, so they are not specially easy for us.
- **By the rule of 12.12** (raise the promise only if the 2x slower result is clearly above it) even 90% is allowed.

**Decision: promise 90%** *(team, 18.12)*
- **Points (of 25):** 90% gives 25 if kept and 10 if missed; 75% gives 22 or 10; 50% gives 18 or 8. 90% is the better bet
  than 75% as long as the chance of missing it is under 20%, and better than 50% under 46%.
- **Why 90%:** the worst measured case (3x slower computer) is 102%, 12 points above the promise, and no random set of days
  fell below 90%.
- **Risks we cannot measure:** other grading days, a busy grading computer (an older version fell to 81% on 14.12), or a
  better "best known" on the grading days.
- **Change:** `CONTRACT = {"improve": 0.9}` in `team09_b.py`. Plain-words reason for the design document:
  [`docs/stage2/our_stage2/DECISIONS.md`](../stage2/our_stage2/DECISIONS.md).

### 7.3 The three versions again, on another PC
*Date: 16.12. Not in `docs/logs/CHATLOG_1.md`*

- **Why:** to compare the versions on one machine, with more hidden-size days (37 instead of 17).
- **How:** 140 days (public 1-3 and 8001-8100; hidden-size 1-5, 77, 78 and 8001-8030), static and dynamic, one day at a time.
  4 solutions x 280 = 1,120 runs. `base` is the version before B12 + B6. `base` used its own old router; the lecturer's
  solution used the B12 router.
- **Reliability:** no errors; longest `replan()` 1.52 s of 5 s.

**Total cost** (win / tie / loss in brackets):

| days | baseline | `base` | B12 | B12 + B6 |
|---|---|---|---|---|
| public static (103) | 802,236 | 280,096 (91/12/0) | 283,286 (91/12/0) | 283,244 (91/12/0) |
| public dynamic (103) | 2,936,816 | 1,087,719 (94/2/7) | 1,112,041 (93/4/6) | 1,073,464 (93/7/3) |
| hidden static (37) | 769,704 | 233,914 (37/0/0) | 231,639 (37/0/0) | 227,823 (37/0/0) |
| hidden dynamic (37) | 2,342,666 | 886,502 (37/0/0) | 864,341 (35/2/0) | 917,482 (35/1/1) |
| **all 280** | 6,851,422 | **2,488,231** | 2,491,306 | 2,502,013 |

**Change against `base`** (in brackets the 90% range, from drawing the days again at random 5,000 times):

| days | B12 | B12 + B6 |
|---|---|---|
| public static | +1.1% (+0.2 .. +2.2) | +1.1% (+0.2 .. +2.2) |
| public dynamic | +2.2% (+0.5 .. +4.3) | -1.3% (-6.3 .. +4.0) |
| hidden static | -1.0% (-5.8 .. +3.8) | -2.6% (-7.3 .. +2.6) |
| hidden dynamic | -2.5% (-7.8 .. +3.2) | +3.5% (-2.7 .. +10.7) |
| **all 280** | +0.1% (-2.0 .. +2.4) | +0.6% (-2.8 .. +3.8) |

**Lost days** (more than 10% above the baseline), all dynamic:

| version | public | hidden |
|---|---|---|
| `base` | 8009 +16%, 8027 +75%, 8030 +19%, 8036 +24%, 8038 +50%, 8056 +29%, 8082 +88% | none |
| B12 | the same without 8009 | none |
| B12 + B6 | 8016 +11%, 8036 +56%, 8080 +99% | 3 +20% |

- **Reading:** the three versions are about equal in total. 
- **The gain of 15.12 (5.4) depends on the days.** B12 + B6 against `base` on this PC:
  - the same 240 runs as on 15.12: 1,867,216 -> 1,839,792 (-1.5%; it was -2.7%)
  - the 40 new runs, hidden-size 8011-8030: 621,015 -> 662,221 (+6.6%)
- B12 + B6 still has the fewest losses, 4 against 7 and 6. B12 alone is again slightly worse on public days.
- **B6 is a trade, not a clear gain:** on public dynamic days B12 + B6 is better than `base` on 44 days and worse on 45.
- **Decision:** none changed by this test. Later the same day B5 + B8 + B4 was added to B12 + B6 (7.4).

**Special days run again.** 56 days were special by the rule in `docs/CURRENT_PLAN.md`: 40 public dynamic, 4 hidden static and 12
hidden dynamic. 23 of them, all public dynamic, were run 2 more times with all three versions, one at a time:

| version | same cost 3 times |
|---|---|
| `base` | 22 of 23 (8018 gave 6,398 / 9,998 / 6,398) |
| B12 | 23 of 23 |
| B12 + B6 | 23 of 23 |

- **So the spikes and losses are not caused by a busy PC.** For example, B12 + B6 cost 8,644 on day 8016 every time.
- **Why we stopped (team, 16.12):** a rerun uses the same random numbers and normally makes the same plan. It cannot show
  whether a version is better or only lucky. That needs other random numbers (`--rng 1`) on all days; not run.
- **Not checked:** the other 33 special days, including all 16 hidden-size ones.

### 7.4 Plans B5 + B8 + B4 together, on B12 + B6 (ADOPTED)
*Date: tested and adopted 16.12; also log B31*

- **What:** partial charging (B5) + charger queues in the estimate (B8) + 3 `replan()` restarts (B4).
  File: `project/stage2/our_stage2/team09_b.py`.
- **Why B5:** every planned stop charged to 100%, although the simulator accepts less. Charging only what is needed frees the
  robot sooner. The direct saving is small (6% of 41,790 s x 0.05 = ~125 cost over 6 day runs, log B25), so the gain had to
  come from timing.
- **Why B8:** the estimate ignored charger queues. On hidden static day 3, plans rated ~1,900 really cost 2,711-3,273.
- **Why B4:** the faster router leaves time for one more `replan()` restart.
- **Why together:** only with B8 can the search see what a shorter charge saves at a busy charger.
- **How:** the same 140 days as 7.3. Hidden-size days one at a time, public days 4 at a time (7.3 ran all days one at a time, so
  small differences on public days can come from that).
- **Reliability:** 280 runs, no errors. Longest `schedule()` 25.2 s of 30 s (was 13.3), longest `replan()` 3.11 s of 5 s (was 1.45).

| days | B12 + B6 | with B5 + B8 + B4 | change (90% range) | days better / same / worse |
|---|---|---|---|---|
| public static (103) | 283,244 | 263,387 (94/9/0) | **-7.0%** (-9.5 .. -4.5) | 61 / 27 / 15 |
| hidden static (37) | 227,823 | 219,124 (37/0/0) | **-3.8%** (-8.7 .. +0.3) | 24 / 4 / 9 |
| public dynamic (103) | 1,073,464 | 1,115,789 (98/3/2) | +3.9% (-1.2 .. +9.4) | 47 / 3 / 53 |
| hidden dynamic (37) | 917,482 | 884,580 (37/0/0) | -3.6% (-10.8 .. +3.8) | 18 / 1 / 18 |
| **all 280** | 2,502,013 | 2,482,880 (266/12/2) | -0.8% (-4.3 .. +2.9) | 150 / 35 / 95 |

  (win / tie / loss against the baseline in brackets)

| seconds, all days of that kind | B12 + B6 | with B5 + B8 + B4 |
|---|---|---|
| static: waiting at chargers | 57,221 | 46,018 (-20%) |
| static: lateness | 310,977 | 281,130 (-10%) |
| dynamic: waiting at chargers | 73,364 | 60,373 (-18%) |
| dynamic: lateness of orders known at the start | 750,691 | 689,869 (-8%) |
| dynamic: lateness of orders that arrived later | 1,028,759 | 1,097,107 (+7%) |

- **Static: a real gain.** Both kinds of static day improve, with fewer queues and less lateness. B4 does nothing on static
  days, so the gain comes from B5, B8 or both.
- **Dynamic: no clear change.** Known orders gain, but orders that arrive later lose about the same.
- **Losses to the baseline:** 2 instead of 4, the fewest so far: 8036 (+44%) and 8080 (+80%). Day 8036, the day B8 was meant
  for: cost 17,142 -> 15,796, waiting at chargers 1,476 s -> 595 s, still lost.
- **Not known:** which of the three plans does what, and how it behaves on a slower machine. The search stops when 5 s of the
  30 s are left, so the likely problem there is a weaker plan, not a time failure.
- **Same file, small differences:** static day 3 gave 926 once and 940 once with the same code, so static costs are no longer
  exactly the same on every run.

### 7.5 The main solution, and what was scrapped
*Date: team decision 16.12*

**Main solution: B12 + B6 + B5 + B8 + B4 on static and dynamic days** (`our_stage2/team09_b.py`).

| against B12 + B6 | static (140) | dynamic (140) |
|---|---|---|
| total cost | 511,067 -> 482,511 (**-5.6%**) | 1,990,946 -> 2,000,369 (+0.5%) |
| win / tie / loss | 128/12/0 -> 131/9/0 | 128/8/4 -> **135/3/2** |
| total cost against the lecturer | -67.5% -> **-69.3%** | -62.3% -> -62.1% |

- **Why on dynamic days too:** the cost is about the same, and it wins more days and loses fewer. All four days that B12 + B6
  lost got cheaper (8016, 8036, 8080, hidden 3), and two of them are no longer losses. One set of rules for all days is also
  simpler.
- **What speaks against it:** public dynamic days cost 3.9% more, `replan()` takes up to 3.11 s instead of 1.45 s, and 2
  losses instead of 4 can be luck.

**The file was cleaned on 17.12.** Plan B15 (never used), the on/off switches and the debug prints were removed from
`our_stage2/team09_b.py`: 849 -> 707 lines. Why: every team member must be able to explain it in the defence. Check: the old and the new
file on 52 runs (public 1-5, 1009, 8016, 8036, hidden 1-3, and days with unexpected events) with the same artificial clock: every move of every
robot is the same. The file before the cleanup is in git, commit 656fbe1.

**Backups** (`project/stage2/backups/`):

| backup | use it if | why it is not the main solution |
|---|---|---|
| `b12_b6/team09_b_b5_b8_static.py`: B5 + B8 on static days only | `replan()` turns out too slow | 4 lost days instead of 2, although its total is 0.4% lower (2,473,457) |
| `b12_b6/`: plain B12 + B6 | B5 or B8 turns out unsafe | static days 5.9% dearer |
| `b12/`, `base/` (deleted 18.12, in git commit 92c1fea) | something is wrong with B6, or with the new router | same total cost, more lost days (6 and 7) |

**Scrapped without a test.** The main reason is the size of the noise: the change of one dynamic day has a spread of about 0.47
(log of the cost ratio), so the mean of 140 days is known to 0.47 / sqrt(140) = about 4%. Only a change of **about 8%** is
clear. These plans were expected to give 0.5-2%.

| scrapped | what spoke for it | why the other reason wins |
|---|---|---|
| B5 alone, B8 alone | would show which one gives the static gain; a single plan could be faster | both stay in either way: together they win 85 static days and lose 24, so the answer changes nothing |
| B4 alone | would show if the third restart is worth its time | its gain is too small to see, and B4 is already part of a package that works |
| B5 + B8 without B4 | a faster `replan()` | `replan()` is inside its limit (3.11 s of 5 s), and the cost difference is too small to see |
| B5 + B4, B8 + B4 | would complete the comparison | B5 and B8 work best together, so half a package is not a candidate |
| B5 + B8 + B4 on `base` and B12 | would show if the gain is general; B12 was the cheapest on hidden dynamic days | the three variants cost the same within 0.6%, and B12 + B6 loses the fewest days |
| the other B4 settings (cross-exchange on dynamic days, search steps, the 680 of B6, the margin rule) | some were tuned on only 13 days, or with the old router | same noise problem; trying many values also finds "winners" by luck |
| B15 on `base` and B12, and its other 5 variants | B6 and B15 both keep a robot free and may disturb each other | B15 itself has not shown a gain; run on 27.12 and rejected (5.7) |
| the other 33 special days | the hidden-size ones were never repeated | 68 of 69 repeats gave exactly the same cost |
| other random numbers (`--rng 1`) | the only way to see if 2 losses against 4 is luck | if it is luck, the dynamic cost is still equal and the static gain stays, so the choice would not change |

To build a scrapped version again, add it to `VARIANTS` in `project/stage2/experiments/make_plan_files.py`. The old files are in git, commit
d063e0c.

### 7.6 The final version on two computers
*Date: 28.12*

- Results of the notebook: [`DNBRES.md`](../stage2/our_stage2/final_results/DNBRES.md)
- Notebook against PC: [`COMPARISON_NOTEBOOK_PC.md`](../stage2/our_stage2/final_results/COMPARISON_NOTEBOOK_PC.md)

**One or two runs at a time?** *(notebook, 28.12)*
- **Why:** the big collection needs about 35 hours with one run at a time.
- **Speed:** 10 public static days (8001-8010): `schedule()` 144 s in total alone, 176 s with two at a time, so **about 22% slower**.
- **Cost, two against one, days 8031-8050, 1 run each:**

| days | average difference per day | 90% range | better / worse | lost days, one / two at a time |
|---|---|---|---|---|
| 20 static | +2.8% | -3.5 to +9.1% | 8 / 12 | 0 / 0 |
| 20 dynamic | +4.0% | -5.8 to +14.4% | 9 / 11 | 1 / 0 |

- **Reliability:** no missed order, stranded robot or error; longest `replan()` 3.63 s of 5 s.
- **Decision: two at a time** (team), on all three computers. 40 runs in 15 minutes, so about 19 hours for all 2,942.
- **Limit:** a small loss of some percent is possible; 20 days are too few to rule it out. So these costs are compared only with other results of two at a time.
- **Day 8048 dynamic** was lost with one at a time (6,248, baseline 5,092) and just won with two (5,031): the result of this day depends on luck.

**More than two at a time?** *(notebook, 30.12, days 8031-8050, 1 run each)*
- **Why:** to finish the collection faster.
- **Total cost against one at a time** (95% range), and `schedule()` on 20 public static days as a speed check:

| runs at a time | static | dynamic | mean `schedule()`, public static | test time, hidden-size |
|---|---|---|---|---|
| 1 | - | - | 10.5 s | 27 min |
| 1, run of 28.12 | -2.4% (-7 to +4) | +8.9% (0 to +20) | - | - |
| 2, run of 28.12 | +1.7% (-5 to +12) | +9.6% (+4 to +17) | - | - |
| 4 | +6.9% (+2 to +15) | +9.7% (+2 to +20) | 22.2 s | 9 min |
| 7 | +15.8% (+9 to +27) | +10.8% (+2 to +19) | 23.6 s | 6 min |
| 13 | +74% (+56 to +89) | +12.8% (+2 to +26) | 25.0 s | 4 min |
| 20 | +122% (+97 to +155) | +14.6% (+5 to +24) | 25.4 s | 3 min |

- **Reading:** the search stops on the CPU clock, so a slower core gives a worse plan. From four at a time the static days are clearly
  worse, and even some public days reach the 25 s guard. Dynamic days cannot decide it: two tests with one at a time already differ by 9%.
- **Decision: stay with two at a time.** Three was not tested. No errors or late answers in any setting, at least 5.2 GB of memory free.

### 7.7 The final version on 1,500 public-size days, on two PCs
*Date: runs 28.12, analysis 30.12. Dynamic days 7000-8499, 1 run each.*

| | Dima's PC | Igal's PC |
|---|---|---|
| our cost / baseline | 36.3% | 36.3% |
| mean cost | 10,707 | 10,699 |
| days won / lost, by any amount | 1,418 / 82 | 1,414 / 86 |
| lost by more than 10% | 60 | 63 |
| longest `schedule()` / `replan()` | 10.8 s / 3.1 s | 13.0 s / 3.1 s |

- **Reliability:** no failed run, missed order, stranded robot or router error on either PC.
- **Why we lose:** mostly easy days, where one order gets stuck on the broken robot or is left behind less urgent ones.
- **Follow-up:** plans d18 and d19 in [`CURRENT_PLAN.md`](../CURRENT_PLAN.md#4-plans-d18-and-d19-fixes-for-the-lost-days). Details: [`DPCRES.md`](../stage2/our_stage2/final_results/DPCRES.md),
  [`IPCRES.md`](../stage2/our_stage2/final_results/IPCRES.md), [`LOSS_REASONS.md`](../stage2/our_stage2/final_results/LOSS_REASONS.md).

---

## 8. Design decisions not in the test log

These were decided while building the scheduler and are explained in `DESIGN.md` and the step notes, all on 12.12.

**Search over order lists only, not charging stops** – *accepted* (`DESIGN.md` a)
- **Why:** adding charging stops makes the search space far larger for little gain. With a fixed charging rule we already
  match the exact oracle on 9 of 10 tiny days *(the old oracle, orders only; against the extended one of 19.12 we match 2 of 10, +3.4% in total on 27.12, [`LOG_A.md`](LOG_A.md))*.

**Running the real simulator inside the search** – *declined* (`DESIGN.md` b)
- **Why:** it is exact but far too slow. A fast estimate guides the search, and the simulator only makes the final choice.
- **Measured 19.12** (hidden-size static days 1-3, final version; scratch script, not in the project): one `ctx.simulate`
  of the final plan takes 2.44 / 3.04 / 2.63 ms, so 30 s allow 10,000-12,000 calls. Our search scored 195,899 / 197,755 /
  197,947 moves in one `schedule()` (about 0.1 ms each): 23-30x more states.
- **Price:** the estimate does not see charger queues (4.1).

**Simulated annealing instead of hill climbing** – *accepted*, measured 19.12
- **How:** a test copy with start temperature 0 (only better moves; same restarts and final choice), against the final
  version, the same computer one after the other, 1 run per day, `--mode static`.
- **Result:** public 1 / 2 / 3: hill climbing 1,775.1 / 2,312.9 / 971.95, annealing 1,977.85 / 2,312.9 / 939.6.
  Hidden-size 1 / 2 / 3 / 4 / 5 / 77 / 78: hill climbing 2,051.2 / 17,839.95 / 1,850.35 / 1,883.25 / 13,722.1 / 4,600.3 /
  3,736.85 = 45,684.0 (share 106%); annealing 1,970.25 / 15,564.3 / 1,947.7 / 1,878.65 / 12,512.55 / 3,854.75 / 2,724.25 =
  40,452.45 (share 113%). Hill climbing +12.9% on the hidden-size days, worse on 5 of 7; it won public day 1.
- **Limit:** 1 run per day; the hidden-size days stop on the clock.

**`replan()` starts from both the old plan and a new one** – *accepted* (`REPLAN_RELIABILITY_NOTES.md` 3)
- **Why:** neither is better every time. Of 190 replans on 13 days, the old plan won 116 (61%) and the new one 74 (39%).
  Using both still took under 2 s of the 5 s.

**Slow-machine safety: cooling follows the clock, and every restart gets a fair share of time** – *accepted* (`PROMISE_NOTES.md`)
- **Why:** on a simulated 2x slower machine the share rose from 61% to 70%, and public days 1-3 gave exactly the same costs.
  Before, the last restarts did not run and the interrupted one stopped before it had settled.

**Stop the `replan()` search with 2 s left** – *accepted* (`DESIGN.md` f)
- **Why:** a margin for a slower grader machine. A late `replan()` keeps the old plan, which can be expensive: in A1, day
  8064 went 1,313 -> 11,508.

**Dropping very late orders to lower the cost** – *declined* (`DESIGN.md` e)
- **Why it looks attractive:** an order more than 7,200 s late costs more than a missed one. On public day 2 with 35 orders,
  two orders were 7,803 s and 9,945 s late: (7,803 - 7,200) + (9,945 - 7,200) = 3,348 saved, about 5%.
- **Repeated 27.12, final version, two runs:** 3 and 4 orders over 2 h late (7,639 to 10,478 s); dropping them would save 6,837 (9%) and 3,517 (5%).
- **Why declined:** two customers would never get their parcels.

**Promising 75% or 90% in the contract** – *declined on 12.12, changed to 90% on 18.12* (`PROMISE_NOTES.md`, 7.2)
- **Rule set before measuring:** promise 75% only if the 2x slower machine is clearly above it. It reached 63-75%.
- **Calculation (points of 25):** 50% gives 18 at either speed. 75% gives 22 if met and 10 if missed; at about a coin flip on
  a slow machine that is (22 + 10) / 2 = 16, less than 18. 90% gives 25 or 10 and is missed more easily.
- **Re-checked 17.12** with the current version: 111-113% on a 2x slower computer (7.2).

---

## 9. Still open

| added | item | status | source |
|---|---|---|---|
| 16.12 | Robots get stranded when the busiest charger disappears | all versions, 4-5 of 8 days; possible in the live change of the defence; accepted weakness: the fix B16 was rejected on 17.12; explain it in the defence | sections 3.6-3.8 |
| 16.12 | Make the grader result files and replays again | the files in `our_stage2/` are from 15.12 (B12 + B6) | section 7.5 |
| 15.12 | Public dynamic days 1 and 2 got worse with B12 + B6 | better with the main solution: 11,816 -> 9,455 and 15,649 -> 11,551, still above the 7,995 and 9,808 before B12 + B6 | log B30 |
| 12.12 | Keep a pool of 20-30 plans for the final simulation | proposed, not applied | `measurements/diag/hidden3_diagnosis.md` |
| 14.12 | A1 with a better model of future orders | kept for later | log B17 |
| 17.12 | Raise the promise from 50% to 90%? | the slow-machine check allows it; team decision open | section 7.2 |
| 14.12 | Low-energy routes that avoid a charging stop | not measured; charging is ~30% of work time; needs a router change | [chat] |
| 14.12 | Keep restarting the search while there is time, instead of 4 fixed restarts | not tested | [chat] |
| 15.12 | Regret insertion: in `replan()`, first place the order that loses most by waiting | tested 27.12 as d4: no gain (5.8) | [chat] |

---

## 10. Every finished version, and the files removed

*Date: 16.12*

**How the solution grew.** Each version contains the ones above it.

| date | version | what it added | why accepted | where it is now |
|---|---|---|---|---|
| 05.12 | prototype (`proto_b.py`) | first annealing search | used only for the predictions; replaced by the faster search | git |
| 12.12 | first full scheduler | fast estimate, 4 restarts, `replan()`, waiting penalty, charger margin, cross-exchange | 13 dynamic days 294,881 -> ~203,000 (5.2) | git |
| 14.12 | static upgrade (`v3b`) | final choice with and without the margin | static -3.0%, losses 2 -> 0 (4.3) | git |
| 14.12 | A4 + waiting penalty 0.05 = `base` | the same choice on dynamic days | dynamic -5.0%, then -2.9% (5.3, 5.2) | git commit 92c1fea (`backups/base/`) |
| 15.12 | B12 | 4x faster router, route reuse | only together with B6: alone it was worse on public dynamic days (6.2) | git commit 92c1fea (`backups/b12/`) |
| 15.12 | B12 + B6 | availability cost | -2.7% over 240 runs, losses 5 -> 3 (5.4) | `backups/b12_b6/` |
| **16.12** | **+ B5 + B8 + B4, the main solution** | partial charging, charger queues, 3rd `replan()` restart | static -5.6%, dynamic the same, losses 4 -> 2 (7.4, 7.5) | `our_stage2/` |
| **27.12** | **+ reserve fix** | least battery reserve for orders that are blocked otherwise | delivers the orders of team 10's break (3.9) | `our_stage2/` |
| 27.12 | + router2 | low-energy routes on maps with a small battery or close chargers | -4.7% with team 10's settings (5.8) | `backups/fix_router2/` |
| **27.12** | **+ d17v6, the final version** | fast orders first, protected near their deadline, 3+ robots | public -5% over 200 days (5.8) | `our_stage2/` |

**Finished and not accepted.** Reasons and numbers in 5.5; one row per file in `docs/stage2/rejected/README.md`.

| version | in short | why not accepted |
|---|---|---|
| A1, A1 fixed | score plans against made-up future orders | +2.0% / +0.2%: the future cannot be predicted well enough |
| A4 + rules R1, R2 | stop the spikes of A4 | +2.6% against A4 alone: the bad days only moved |
| v3 | final choice without the waiting penalty | days swung both ways (8038 +24%, 8080 +63%) |
| A6 settings | other waiting penalties, more `replan()` search | 0.05 and 1,500 steps were best |
| A2 | spare time before deadlines | new orders had to wait: -1.0% / +4.7% / +6.4% |
| A3 | fairness | +8.0%, priority orders paid for it |
| B3 | more search at the start of the day | +0.3%: the first event replans everything |
| B14 | ruin-and-recreate move | public dynamic +3.0%: one move costs ~40 normal ones |
| B6 alone, B6 at 50% / 200% | availability cost without B12, or weaker / stronger | no gain, or worse than 100% |
| B12 + A2 | fast router + spare time | public dynamic +9.9% |
| B16 (17.12) | avoid tight charging, for a charger that disappears | normal dynamic days +4.5%, losses 2 -> 6 |
| B15 (27.12) | one robot kept almost free for new orders | public dynamic +6.7%, worse days 3 -> 7 (5.7) |
| C1, C2, B15 + C1, B15 + C2 (27.12) | waiting orders shared out again by work time | public dynamic +112% / +76% / +41% / +6.2% (5.7) |
| least reserve for every order (27.12) | first version of the reserve fix | +1.8% over 159 days (3.9) |
| d1 to d17 (27.12), all versions | extra choices, better starts, responder, fast first and others | one table in 5.8 |

**Folders renamed on 16.12:** `stage2/check/` -> `project/stage2/backups/`, with plan B15 in `project/stage2/experiments/` (deleted 27.12, in git commit b22dc05); grader results and
replays -> `our_stage2/results/`.

**Files removed on 16.12** (with their old paths). Their results are in this log. All of them are in git, commit d063e0c.

| removed | what it was |
|---|---|
| `stage2/rejected/` | code of the versions not accepted |
| `stage2/check/` `calc/`, `compare_8001_8100/`, `contract/`, `diag_dynamic/`, `upgrade/` | raw results and one-time scripts for 3.2, 4.3, 5.1, 6.1 and 7.2 |
| all `.json` files in `our_stage2/measurements/` | raw grader output; the readable `.txt` of the same runs stays |
| `our_stage2/proto_b.py`, `measurements/promise/team09_b_slow_copy.py` | old copies of the scheduler |
| `our_stage2/results_team09_b.json` | the same file as `results_team09_b_public.json` |

`rejected/b12_alone/router_check.py` is now `our_stage2/tools/router_check.py`.

To get one back: `git checkout d063e0c -- <path>`, for example `git checkout d063e0c -- stage2/rejected`.
