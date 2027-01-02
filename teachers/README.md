# The lecturer's files

Do not change anything here: the grader, the simulator and the baseline must stay as we got them.

| folder | what is inside |
|---|---|
| [`stage1/`](stage1/README.md) | part A, the router: `grader.py`, `break_it.py`, `campus.py`, templates and best known results |
| [`stage2/`](stage2/README.md) | part B, the scheduler: `grader_b.py`, the simulator (`engine.py`, `fleet.py`), `baseline_b.py`, the faulty scheduler, and the [project document](stage2/project_partB_student_document.docx.pdf) |
| [`stage3/`](stage3/README.md) | part C, late orders: `grader_c.py`, the data (`history/`, `realdays/`, `monitor/`), the faulty model, and the [project document](stage3/project_partC_student_document.docx) |

Until 30.12 they were in `stage1/teachers_stage1/`, `stage2/teachers_stage2/` and `stage3/teachers_stage3/`, so older notes and raw outputs show those paths.
In `stage1/`, the import lines of `grader.py` and `break_it.py` had been changed on our side on 05.12. Since 30.12 both files are the lecturer's originals again.

Run from our folder of the stage, for example `project/stage2/our_stage2/`: `py ../../../teachers/stage2/grader_b.py team09_b.py --seeds 1 2 3`
