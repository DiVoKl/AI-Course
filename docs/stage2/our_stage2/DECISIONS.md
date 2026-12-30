# Every decision in our solution, and why

*Written 18.12.2026 for the design document and the defence; 27.12: three decisions added at the end of part 3. The other numbers are of the version of 18.12. Every number comes from our test log,
[`LOG_B.md`](../../logs/LOG_B.md), where the full tables and commands are.*

**How to read the numbers:** "cost" is the grader's cost (lower is better). A loss is a day where we cost more than 10% above
the lecturer's plan. All 140 test days together: the lecturer's plan costs 6,851,422, ours 2,482,880 (64% less).

---

## 1. How we search

**Order lists**
We search only which robot does which orders and in what order; the charging for each order is worked out when a list is
scored. Searching charging stops too would make the search far larger for little gain. With this choice we matched
the best order (the old oracle, one fixed charging rule) on 9 of 10 tiny days. Against the full oracle, which also tries every charging choice,
we match 2 of 10 days and are 3.4% dearer in total.

**Simulated annealing**
The search makes small random changes to the lists and keeps better ones, and early on sometimes worse ones, so it can escape
a dead end. It starts from a greedy plan (orders by deadline, each to the cheapest robot) and runs 4 times from different
random numbers. Against the lecturer's plan it is 64% cheaper over all 140 days, and it is cheaper on 277 of 280 day runs.

**Fast estimate**
During the search a plan is scored by our own fast calculation, not by the course simulator. The simulator is exact but far
too slow to call thousands of times per second. The estimate only guides the search; the simulator makes the final choice.

**Simulator decides**
At the end every plan found is turned into three versions (with the charger margin, without it, and charging only what each
order needs), and the course simulator picks the cheapest. Our estimate and the real cost sometimes disagree, so the real
cost should decide. It made static days 3.0% cheaper (days more than 10% worse than the lecturer's: 2 -> 0) and dynamic days 5.0% cheaper (8 -> 4).

**List-end swap** *(static days only)*
A move that swaps the ends of two robots' lists. On tiny day 5 the better plan needed exactly this change, and moving one
order at a time could not reach it. Static days became 4.6% and 6.1% cheaper in two runs; on dynamic days it made plans
worse (+3.7% to +14%), so it is switched off there.

**Charger queues**
The estimate now adds the time robots lose waiting for each other at chargers. Before, plans rated about 1,900 really cost
2,711-3,273 on hidden day 3, because the search could not see the queues. Together with partial charging, waiting at
chargers fell by 20% on static days and by 18% on dynamic days.

## 2. Charging and safety

**Charger margin**
A robot sent to a charger must arrive with enough battery to reach another charger. When a charger was removed during the
day, robots driving to it were stranded, which cost 20,244-25,487 on a day. The margin prevented 2 of the 3 strandings, at no
measurable cost on normal days (+1.9% dynamic, -1.3% static, both within noise).

**Partial charging**
A charging stop may charge only as much as the next order needs, instead of always to 100%. The robot is free sooner, and
with the charger queues in the estimate the search can see what that saves. Together with the queues, static days became
7.0% cheaper on public days and 3.8% on hidden-size days.

**Never crash**
`schedule()` and `replan()` catch every error and then return a simple greedy plan, and the router returns "no route"
correctly. A crash or an invalid plan scores 0 for the day. In our tests with unknown events, fake stranded robots,
removed roads and chargers, nothing crashed, and router errors went from 215-295 per day to 0.

## 3. Days with new orders (dynamic)

**Two starts**
After each event `replan()` searches from two plans: the previous plan with the new orders added, and a new greedy plan.
Neither wins every time: of 190 replans the previous plan won 116 and the new one 74. Using both still takes under 2 s of
the 5 s allowed.

**Waiting penalty**
Each second a robot would wait at a pickup for the order's release costs 0.05. Waiting looks free, but a waiting robot is
locked into its task and cannot take an urgent new order: one robot stood 68 minutes at a pickup. Without the penalty dynamic
days cost 56% more, with 15 days more than 10% worse than the lecturer's; 0.05 was the best of five values on 100 days (2.9% better than 0.1).

**Busy price**
A plan pays a small price for every robot that stays busy, equal to the chance that a new order arrives meanwhile times the
measured lateness of such an order (680). In 89% of arrivals no robot was free, so new orders waited. Together with the
fast router it made public dynamic days 1.9% cheaper, with 3 days more than 10% worse than the lecturer's instead of 4.

**Third restart**
`replan()` runs the search 3 times instead of 2. The faster router left enough time for one more run. The longest
`replan()` is still 3.11 s of the 5 s.

**Fast orders first** *(27.12, 3 or more robots)*
Every order costs a little for each second until it is delivered, and more in the last 10 minutes before its deadline. Quick orders are done early, so less is
open when a new order arrives, and an order close to its deadline is protected. Some orders are still pushed back until they are late ([`LOSS_REASONS.md`](final_results/LOSS_REASONS.md)). 5.1% cheaper on 200 public days, 4.7% on the 100 that no decision
had used; on hidden-size days 1.7%, which is not proven. With 2 robots it cost 18.5% more, so it is off there.

**Low-energy routes** *(27.12)*
The fastest route can use much more battery than another one, and that battery must be charged later. On maps with a small battery or chargers close by, the router counts
half of that charging time. 4.7% cheaper with team 10's settings, no clear change on normal days.

**Blocked orders** *(27.12, found by team 10)*
Our battery reserve came from the fastest way to a charger, so it could be higher than any robot can have, and the order was never delivered. Such an order is now
planned with the least battery that still reaches a charger. Doing it for every order cost 1.8% more, so only blocked orders use it.

**What we did not keep**
On 27.12 we tried about 30 other changes. Several looked good on the days we knew and failed on days we had not used. The reasons and the improvements we tried are in
[`rejected/README.md`](../rejected/README.md).

## 4. Speed

**Fast router**
Our part A router keeps the campus map between requests (and rebuilds it if the campus changes), and uses a better A*
guess. It gave exactly the same routes on 2,500 random tests, about 4x faster (before the low-energy routes of 27.12). The time saved goes into the search: hidden
static days became 5.7% cheaper.

**Route reuse**
A route already found with more battery is reused when it needs no charging stop, because it is then also the fastest with
less battery. This is exact and saves router calls. It is part of the fast router change above.

**Slow-computer safety**
The search cools down by the time used as well as by the steps done, and each restart gets a fair share of the time. On a
simulated 2x slower computer the share of the gap rose from 61% to 70%, because every restart still finished properly. On
our computer the results stayed exactly the same.

**Early stop**
The search stops 5 s before the 30 s limit of `schedule()` and 2 s before the 5 s limit of `replan()`. A `replan()` that
runs out of time keeps the old plan, which once raised a day's cost from 1,313 to 11,508. Our longest `replan()` is 3.1 s on the two PCs and 3.6 s on the notebook.

## 5. The promise

**Ninety percent**
We promise to save 90% of the gap between the lecturer's plan and the best known plan on hidden static days
(`CONTRACT = {"improve": 0.9}`). On the 7 hidden-size days with a known best cost we reached 109-113%, on a 2x slower computer
111-113% and on a 3x slower one 102-106%. In 10,000 random sets of these days none fell below 90%; until 16.12 we promised
only 50%, because a 2x slower computer then gave 63-75%.

---

## Alternatives we tried and rejected

| Idea | Why rejected | Measured |
|---|---|---|
| Guessing future orders in the plan | the estimate cannot predict them | +2.0%, fixed version +0.2% |
| Keeping spare time in every plan | robots get booked and new orders wait | +4.7% / +6.4% |
| Fairness between orders | urgent orders paid for it | +8.0% |
| More search in `replan()` | the time guard stops it first | +0.8% / +0.1% |
| More search at the start of a dynamic day | the first event replans everything | +0.3% |
| Breaking up and rebuilding parts of the plan | one such move costs about 40 normal moves | +3.0% |
| Moving idle robots towards likely orders | almost no robot is idle when an order arrives | 89% of arrivals: no idle robot |
| Avoiding tight charging, for a charger that disappears | helps only on that event, normal days get worse | +4.5%, days worse than the lecturer's 3 -> 8 |
| Dropping very late orders to lower the cost | customers would never get their parcels | about 5% cheaper on one day |
| Running the simulator inside the search | far too slow | – |
