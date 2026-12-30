# Chat log 5 – 28.12.2026 (what the data says: strong parts, weak parts, upgrades, risks)

Written on 28.12.2026 from the work session of that day. Earlier logs: [`CHATLOG_4.md`](CHATLOG_4.md) (24-25.12), [`CHATLOG_3.md`](CHATLOG_3.md) (27.12),
[`CHATLOG_2.md`](CHATLOG_2.md) (19.12), [`CHATLOG_1.md`](CHATLOG_1.md) (5-16.12). By theme:
[`LOG_B.md`](LOG_B.md) (numbers in brackets below are its sections).

**Names:** *baseline* = the lecturer's `baseline_b.py`. *Final version* = reserve fix + router2 + d17v6 (27.12). *Hidden-size* = big days like the
grading days. *Lost day* = more than 10% dearer than the baseline. Cost: lower is better.

**Updated 30.12:** the big collection is finished for days 8000-8499. Its lessons are in section 8; sections 1-7 are as written on 28.12.

## 1. What data we have

| data | version | days | use it for |
|---|---|---|---|
| plan tests of 27.12 (5.8) | final version and its near variants | public dynamic 8001-8200; hidden-size dynamic 1-10 and 8001-8030, 2 runs each | how good the dynamic days are |
| full test of 16.12 (7.5) | **older**, without the 27.12 parts | 140 days, static and dynamic | static days, where the cost comes from |
| official run of 27.12 | final version, on the PC | 18 day-runs + 5 tiny days | the submitted numbers |
| [`DNBRES.md`](../stage2/our_stage2/final_results/DNBRES.md) | final version, on the notebook | the same 18 day-runs, 3 times | noise, other computer |
| big collection, started 28.12 | final version, on the notebook | hidden-size 8031-8500, then 7000-8000 | **not used here: only 5 of 2,942 runs were done** |

**Missing:** the final version has no large test on hidden-size **static** days (only 7 days). The big collection fills this gap.

## 2. Strong parts

| what | evidence |
|---|---|
| **Much cheaper than the baseline on every kind of day** | dynamic, final version: 63-65% cheaper on 200 public days, 63-64% on hidden-size 1-10 and 8011-8030. Static, version of 16.12: 67% cheaper on public and 72% on hidden-size days |
| **No lost static day** | 140 static days, 0 lost (version of 16.12) |
| **No lost hidden-size dynamic day** | final version, days 1-10 and 8011-8030, mean of 2 runs per day: 0 lost |
| **Reliable** | 0 missed orders and 0 stranded robots on all days of 1. with the final version; both days of team 10's break are solved (3.9) |
| **Safe on time** | longest `replan()` 3.36 s of 5 s on the notebook, `schedule()` 25.3 s of 30 s |
| **The 90% promise holds on two computers** | hidden-size static: PC 109%, notebook 111 / 111 / 102% |
| **Low work and queue cost** | version of 16.12, against the baseline: charger waiting 36-57% lower, driving and charging time 4-9% lower |

## 3. Weak parts

1. **Late orders on dynamic days: the main cost.** About 90% of the cost of a dynamic day is lateness (version of 16.12). Of it, 59% on hidden-size
   and 64% on public days comes from orders that arrive during the day. Usually no robot is free then (89% of cases, 5.1).
2. **Some public dynamic days are lost.** Final version: 1 of 100 on 8001-8100 (8080, +18%), but **6 of 100 on the unseen 8101-8200** (measured with
   d17v4, the same rule with 3 robots): 8162 +156%, 8125 +78%, 8160 +47%, 8200 +17%, 8171 +14%, 8121 +13%.
3. **Results change between runs.** Hidden-size dynamic, same code and random numbers: typically 11-14% between two runs, up to 85%. On the notebook
   3 runs differed by 42-63%. Reason: the search stops on the clock.
4. **A few days carry the cost.** The dearest 10% of the public dynamic days hold 27-31% of the total, so averages of few days mislead.
5. **A charger that disappears** strands robots on about half of the days tested (3.6-3.8). The normal grader does not do it, the live change in the
   defence can.
6. **Two robots or few chargers.** Fast-first costs +18.5% with team 10's settings, so it is off with 2 robots. Few chargers gave +26% on one day (3.5, old version).

## 4. What can be upgraded

Sorted by safety first, then by expected gain. **None is tested; each needs a run on unseen days.**

| # | upgrade | why it can help | risk |
|---|---|---|---|
| 1 | If the final choice has no time left, return the best plan by our estimate (code review B5) | now the whole search is thrown away and the greedy plan is used. Never seen in a test | very low |
| 2 | Faster code with the same moves: reuse list starts in `_warm_start` (B3.1), no new dict at every step of `anneal` (B3.2) | more search in the same time. All 21 hidden static runs on the notebook ran out of time | low; the gain can be small: half the time gave the same share (7.2) |
| 3 | Fewer steps on hidden-size days, so that the steps end before the clock | the same result every time and on most computers, less computing time | medium: may cost quality |
| 4 | Study the lost days (8162, 8125, 8160) order by order | finds a real cause instead of tuning numbers | none, only time |
| 5 | Faster reaction to new orders | the biggest part of the cost | **high: already failed many times** (A1, A2, A3, B15, C1, C2, d2, d3, d4, d12, d15) |

**Not worth trying again:** more plans at the end (d1, d10) or keeping a robot free (B15, d3, d12). They made hidden-size days dearer.

**Recommendation:** 1 is a small safe fix. Then 4, with the lost days of the big collection. The code is submitted, so change it only if the team
wants a new version.

## 5. What can be a problem later

| problem | how serious | what to do |
|---|---|---|
| **The lecturer's computer is slower or busy** | static: the promise had 12 points of room on the notebook in the worst run (102%). An older version fell to 81% with two graders at once (7.2) | keep 90%; check the share again if the static code changes |
| **Other grading days** | the share is known on 7 days only, the only ones with a best known cost | the big collection shows cost against the baseline, not the share |
| **`replan()` too slow** | low: the search stops at 3 s, the rest took up to 0.36 s | after every change check that it stays under 3.5 s |
| **Live change in the defence** | likely to show weak part 5 | prepare the explanation: the router adds its own charging stop and arrives with ~0 (3.7) |
| **Tuning to known days** | already happened: d17, d13 and d11v2 looked good and failed on new days (5.8) | keep 9001-9100 for the final check only |
| **Wrong conclusions from noise** | one run per day cannot show a small gain | compare versions on one computer, on many days |
| **Mixing versions or computers** | old and new results look alike | one tag per version and computer: DNBRESULTS, DPCRESULTS, COLLABRESULTS |
| **Losing data** | `results.db` files are not in git | copy them after each collection |

## 6. The next stage

**Known** (part B document): the next step is the **defence**, on a date set for each team. It is 10% of the part B grade.
- We run our solution on a hidden day together with the lecturer, in the visual replay.
- During the day a **live change** happens that we have not seen. We explain what the system did, what broke and why.
- Every team member gets personal questions about the code and the design document.

**Not known:** the part B document does not mention a part C. Anything about one is a guess.

**Our guess, if there is a part C:** machine learning. Lecture 7 uses the delivery robot as its example: predict the driving time and whether a
delivery will be late, from past deliveries. Less likely: robots that compete for a charger (lecture 5, games). For learning, the big
collection is useful: it stores every order with its times and lateness.

**To prepare:** the disappearing charger (weak part 5), late orders after a breakdown, why the search is random, why 90%.

## 7. Decisions and state

- **Results and comparison are separate files** (team): `DNBRES.md` and `COMPARISON_NOTEBOOK_PC.md`.
- **Big collection** (team): hidden-size seeds 7000-8500, static and dynamic, two at a time (restarted 28.12), without 8001-8030, which have data from **older versions**
  only. About 35 hours. Database: `stage2/check/dnb_run/bench/results.db`.
- **Lost days** (team): every lost day of the collection (dearer than the baseline by any amount, not only by 10%) is explained in [`LOST_DAYS.md`](../stage2/our_stage2/final_results/LOST_DAYS.md), with a counter per problem.
- **When it is done:** check sections 2 and 3 again, above all hidden-size static days, and list the lost days.
- **Plan T1, a strategy per type of day** (team's idea): added to [`CURRENT_PLAN.md`](../CURRENT_PLAN.md). First check, version of 16.12 on 100 public and 30
  hidden-size dynamic days: the number of robots, orders and breakdowns is the same on every day of one size. The share of known orders, the share of priority orders,
  the average slack and the number of early orders say almost nothing about the cost (rank correlation -0.11 to +0.16). So types, if they exist, must come
  from the map, the work per robot or the state during the day.
- The code was not changed in this session.

## 8. What we learned from the big collection *(added 30.12)*

Final version on the notebook, hidden-size days 8000-8499, 1 run each, static and dynamic. Where this section and sections 1-5 differ, this one is newer. Here *lost* = dearer
than the baseline by any amount. All numbers: [`DNBRES.md`](../stage2/our_stage2/final_results/DNBRES.md).

**Confirmed**

| what | static | dynamic |
|---|---|---|
| our cost / baseline | 28.4% | 32.3% |
| lost days | 1 of 500 (a tie, +0.2%) | 6 of 500 |
| missed orders, stranded robots, errors | 0 | 0 |
| late orders against the baseline | 60% fewer | 41% fewer |
| lateness of priority orders against the baseline | 96% less | 89% less |
| charger waiting against the baseline | 49% less | 38% less |
| part of the cost that is lateness | 65% | 90% |
| part of the lateness from orders that arrive during the day | - | 58% |
| part of the total cost in the dearest 10% of the days | 38% | 23% |

**New**
1. **"No lost hidden-size dynamic day" was too good.** It came from 30 days. On 500 days we lose about 1 in 80.
2. **Most lost days are luck.** Each was run 4 more times: only **8114** (5 of 5 runs lost) and **8178** (4 of 5) are real. 8090 is mixed; 8198, 8259 and 8317 won all 4 reruns.
   Other days may lose in another run, so the rate matters more than the list.
3. **What the real ones have in common: a robot breakdown.** An order was on the robot that broke down and waited for the repair. An order is locked when its task starts.
4. **A breakdown is expensive in general:** the first order after it carries 18% of all lateness and 47% of the priority lateness (500 days).
5. **Static days use all the time they get:** 499 of 500 runs reached the 25 s guard. With less computing power the plans get worse: +7% cost with four runs at a time, +74% with 13.
   **So a slow or busy grading computer costs us on static days.**
6. **Never run many at a time to save time.** Two is fine, more changes the results. Any comparison needs the same number of runs at a time.
7. **Noise is large:** the same 20 days run twice, one at a time: half of the dynamic days differ by more than 17%, half of the static days by more than 8%, the worst by about 60%.
   One run per day is enough for an average over hundreds of days, not to judge a single day.
8. **Explaining a lost day before a rerun can mislead.** We found a reason for each lost day, but three of them were only bad luck.

**What it means for the ideas** ([`CURRENT_PLAN.md`, ideas from the lectures](../CURRENT_PLAN.md#ideas-from-the-lectures)): the stuck robot (idea 5) and better search on static days (S1) have the most support in the
data. Nothing is started; the team decides.
