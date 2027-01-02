# Chat log 6 – 02.01.2027 (stage 3: tasks from the part C document)

Earlier log: [`CHATLOG_5.md`](CHATLOG_5.md) (28.12).

## 1. What the team asked

Make tasks from the lecturer's part C document, mark what is urgent and what is a must, save them as a tasks file, create the stage 3 folders in `docs/` and `project/`, put
things where they belong, and log this conversation.

## 2. What we found

1. **Stage 3 was already started on 28.12.** `project/stage3/our_stage3/` existed, with model, threshold, scheduler, measurements and predictions. Only `docs/stage3/` was missing.
2. **The date for the predictions (31.12.2026) has passed.** The files are ready, but nothing in the project shows that they were handed in. **Answer of the team on 02.01: they were handed in.**
3. **Not written yet:** `monitor()` (always "no alarm"), `tests_c.py`, the bug-hunt report, the design document.
4. **The lecturer's kit did not change:** the zip downloaded on 02.01 has the same 358 files as `teachers/stage3/`. The two downloaded part C documents are also the same.
5. **`part-c.bundle`** (on the desktop, branch `claude/part-c-predictions`, 28.12) has nothing extra: its stage 3 files are ours, apart from folder paths.
6. **The grader was not run today:** scikit-learn was missing. It was installed later that day (1.10.0); the team wants to wait with the next steps. All results in the tasks file are from 28.12.
7. **Drift week of campus 1009:** it rains on every order (history 36%); `n_pending` is 0.34 standard deviations lower; the other features hardly move. In the normal week no feature
   moves more than 0.16.
8. **`faulty_model.py`, from reading the code only:** it uses `picked_s`, an outcome column (leakage). Not confirmed with runs yet.

## 3. What was done

- New: [`docs/stage3/our_stage3/TASKS.md`](../stage3/our_stage3/TASKS.md) and its [`README.md`](../stage3/our_stage3/README.md)
- New: the part C document in `teachers/stage3/`, as for stage 2. No lecturer's file was changed
- Updated links: main `README.md`, `docs/README.md`, `docs/CURRENT_PLAN.md`, `teachers/README.md`, `project/stage3/our_stage3/README.md`
- No code was changed, nothing was committed

## 4. Suggestions, not decided

- Keep the model, threshold and scheduler of 28.12: the predictions were made for them.
- Order of work: scikit-learn, `monitor()`, tests, bug hunt, freeze, design document, zip, defence.
- Needed: tasks 2-9 and the defence of stage 2. Much less: reading the stage 2 papers, the safe way back (S2). Not now: the 500 days on two PCs, d18, d19, T1, the rest of the code review.

## 5. Questions of the team during the session

| question | answer |
|---|---|
| Which plans are needed for the next stage, which are not? | ranking in [`TASKS.md`](../stage3/our_stage3/TASKS.md#which-plans-matter-now) |
| Do we need new runs with the part 3 code? | only short ones: the grader after `monitor()` is written and on the final zip, the monitor check, the faulty model. Long ones only if model, threshold or scheduler change |
| What did we learn from the earlier runs? | [`TASKS.md`](../stage3/our_stage3/TASKS.md#what-the-earlier-runs-taught-us). Main points: aim for 90% recall to keep 80%; planning risky orders first hurts; the gain of the system is uncertain |
