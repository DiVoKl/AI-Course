# Summary: the notebook run (DNBRES) and what we learned

*30.12.2026. Final version, hidden-size days 8000-8499, static and dynamic, 1,000 runs, two at a time. Lost = dearer than the lecturer's baseline on the same day, by any amount.*

## Results

| DNB (notebook) | static | dynamic |
|---|---|---|
| mean cost (95% range) | 6,389 (5,754-7,024) | 22,684 (21,468-23,899) |
| our cost / baseline | 28.4% | 32.3% |
| days won | 499 of 500 | 494 of 500 |
| missed orders, stranded robots, failed runs | 0 | 0 |

## Lost days, each run 4 more times

| day | lost, of 5 runs | mean against the baseline | verdict |
|---|---|---|---|
| **8114** dynamic | **5** | +22% | real weakness |
| **8178** dynamic | **4** | +10% | real weakness |
| 8090 dynamic | 2 | -8% | mostly luck |
| 8198 dynamic | 1 | -10% | luck |
| 8259 dynamic | 1 | -36% | luck |
| 8317 dynamic | 1 | -27% | luck |
| 8438 static | 3 | +0.5% | practically a tie |

Causes (a day can have several): orders pushed back 5, robot breakdown 5, luck 5.

## Main lessons

1. **Breakdowns are our most expensive weak point.** The first order after a breakdown carries 18% of all lateness on dynamic days, and 47% of the lateness
   of priority orders. Breakdowns are also behind both days we keep losing (8114 and 8178).
2. **Static days need all their search time.** 499 of 500 runs used all of it, so a slow or busy grading computer would cost us.
3. **One run of one day proves little.** With identical settings, half of the dynamic days change by more than 17%. Three lost days were just bad luck.
4. **"We never lose big dynamic days" was too good.** That came from only 30 days; on 500 days we lose about 1 in 80.
5. **Two runs at a time is the limit.** With four, static days already get 7% dearer; with 13, 74%.

## Ideas with the most support in the data

- **Stuck robot (idea 5):** fewer important orders on a robot that can break down, and a rescue round after a breakdown. First step: a measurement on the collected days.
- **Better search on static days (S1):** change late orders more often, instead of random ones.

Only ideas: no code was changed, the team decides. All ideas: [`CURRENT_PLAN.md`, ideas from the lectures](../../../../../../docs/CURRENT_PLAN.md#ideas-from-the-lectures).

## Next

The PC (DPC) and the collaborator's computer (IPC) run the same days, 8000-8499. The command is in [`CURRENT_PLAN.md`](../../../../../../docs/CURRENT_PLAN.md).
