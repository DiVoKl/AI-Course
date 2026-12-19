# Planning – open plans (part B, dynamic days)

Plan numbers are plan names ("plan B15"), not the section numbers of `our_stage2/archive/CHATLOG_1.md`.
Baseline for every comparison: the main solution since 16.12 (B12 + B6 + B5 + B8 + B4). The numbers below were measured with
B12 + B6.

## Plan B15 – "responder" robot (added 15.12, not started)

**Idea (team):** on dynamic days one robot mostly serves the orders that appear during the day. While nothing new
arrives, it helps the others by taking ONE of their known orders at a time, so it is never booked far ahead.

**Why it could pay (measured, official version, 103 public dynamic days, bench 15.12):** cost 1,068,541 =
lateness of orders that arrived during the day 593,266 (56%) + lateness of orders known at the start 348,563 (33%)
+ work 126,712 (12%). In 89% of arrivals no robot is idle (CHATLOG_1 B25), and an arriving order has only 15-45 min
of slack while every robot must first finish its current task. The 3 days we still lose (8016, 8036, 8080) are lost
on priority orders that arrived during the day.

**The trade-off:** the other robots carry more of the known orders, so the 33% part can grow. On public days a
responder is 1 of 3 robots (33% of the fleet) for ~9 arrivals; on hidden days 1 of 5 (20%) for ~17.

**Design (dynamic days only; static days untouched):**
1. Responder window: only while orders can still arrive (now < last release seen, about 60% of the day); after
   that the responder is a normal robot. Same window as plan B6 (`_set_avail`).
2. Which robot: at each replan, the robot that will be free soonest (state.robots[i].free_at) – "rotating" – or
   one fixed robot chosen at the start (closest to the campus centre) – "fixed". Both are tested.
3. Rule in the search: the responder's list may hold at most K known orders after its current task (K = 1, also
   test K = 2). A move that breaks the limit is not accepted. New orders may go to any robot; the search decides.
4. "Helping" with FAST tasks only (team, 15.12): after an arriving order is served, the responder may take known
   orders from the others, but only short ones, so it is free again quickly. Each known order gets a WORK SCORE:
     score = how long the order keeps the responder busy, from where it will be free:
             drive to pickup + wait for release + 2 x 30 s service + drive pickup -> dropoff (+ charge if needed),
     taken from the cached router legs (`_options`, no extra router calls).
   The responder may take an order only if score <= LIMIT. LIMIT is tested as a fixed time (10 / 15 min) and as
   "the shortest third of the orders known now". Orders above the limit stay with the other robots.
   Optional tie-break (also from the score): among allowed orders prefer the one that saves the most
   lateness per second of work (lateness saved x weight / score), so the responder helps where it matters.
5. Interaction with B6: B6 already prices "being busy while orders can arrive" for every robot. Test B15 with B6
   on (current line) and with B6's weight lowered for the other robots.

**Tests (bench, quiet machine, one day at a time, `--jobs 1`):**
- Variants: rotating K=1, rotating K=2, fixed K=1 (3 versions), each first with the plain limit K; then the best
  one with the fast-task score, LIMIT = 10 min / 15 min / shortest third (3 more versions).
- Days: public 8001-8100 dynamic + public 1-3 dynamic + hidden 17 days dynamic (120 days per variant).
- Accept if: total dynamic cost lower than the official version, losses to the lecturer (+-10%) not more than 3,
  no errors, replan() under 3.5 s. Static results must be identical (check public 1-3 static).
- Report also: lateness split (known / arrived later / priority) to see whether the trade-off went the right way.

**Time:** implementation ~1.5 h (with the work score); runs ~30 min per variant (dynamic only) -> ~3 h for 6
variants; report ~15 min.
**File:** `team09_scheduler_b5_b8_b4_b15.py` in this folder (the main solution + B15), made by `../make_plan_files.py`.
