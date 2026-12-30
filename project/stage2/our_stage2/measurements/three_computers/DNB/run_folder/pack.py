"""Packs everything about DNBRES, the ideas and the lessons into DNBRES_30_12.zip. Run from the project folder."""
import zipfile,os,glob,sqlite3,tempfile
R="stage2/check/dnb_run/"; Z=R+"DNBRES_30_12.zip"; N=Z+".new"; T0="DNBRES_30_12/"; items={}; D="docs/stage2/our_stage2/"
def add(src,dst): items[dst]=src
for f in("DNBRES","LOST_DAYS","COMPARISON_NOTEBOOK_PC","DPCRES","IPCRES"): add(D+f+".md",f"documents/{f}.md")
I="ideas_and_lessons/"
add(R+"SUMMARY.md","SUMMARY.md")
add("docs/IDEAS_FROM_LECTURES.md",I+"1_IDEAS_FROM_LECTURES.md"); add("docs/logs/CHATLOG_4.md",I+"2_WHAT_WE_LEARNED_CHATLOG_4.md"); add("docs/CURRENT_PLAN.md",I+"3_CURRENT_PLAN.md")
add(D+"TEST_LOG_BY_THEME.md",I+"4_TEST_LOG_BY_THEME.md"); add("docs/stage2/rejected/README.md",I+"5_REJECTED_IDEAS.md"); add("docs/stage2/rejected/C1_C2.md",I+"5_REJECTED_IDEAS_C1_C2.md")
for f in("DECISIONS","CODE_REVIEW","DESIGN","BUG_HUNT","PREDICTIONS_ANALYSIS","PREDICTIONS_NOTES"): add(D+f+".md",I+"more/"+f+".md")
for k in(1,2,3): add(f"docs/logs/CHATLOG_{k}.md",I+f"more/CHATLOG_{k}.md")
add("docs/VERSION_MAP.pdf",I+"more/VERSION_MAP.pdf")
for d in("DNBRES_30_12","dnbresults_28_12"):
    for f in glob.glob(f"stage2/our_stage2/measurements/{d}/*"): add(f,f"results/{d}/"+os.path.basename(f))
for f in("DNBRES/results.db","DNBRES_lost/results.db","DNBRES_test/results.db","watch/watch.db","archive_1job/results.db","test2/results.db","DNBRES/DNBRES_progress.log","DNBRES/DNBRES_run.log","DNBRES/bench.py","DNBRES_test/bench.py","DNBRES_lost/bench.py"): add(R+f,"run_folder/"+f)
for p in("*.py","*.ps1","*.sh","watch/*.py","watch/causes.json","our_stage2/**/*","teachers_stage2/**/*"):
    for f in glob.glob(R+p,recursive=True):
        f=f.replace("\\","/")
        if os.path.isfile(f) and "__pycache__" not in f: add(f,"run_folder/"+f[len(R):])
readme="""DNBRES: the final version on the notebook, hidden-size days 8000-8499, static + dynamic, 1,000 runs (28.12 and 30.12.2026),
and all our ideas and lessons.

SUMMARY.md   the results and main lessons on one page: start here

ideas_and_lessons/
  1_IDEAS_FROM_LECTURES.md          ideas 1-5, S1-S5, what to prepare for each, what is not worth it, suggested order
  2_WHAT_WE_LEARNED_CHATLOG_4.md    strong and weak parts, upgrades, risks; section 8 = lessons of the 1,000 runs
  3_CURRENT_PLAN.md                 the plan, with plan T1: a strategy per type of day
  4_TEST_LOG_BY_THEME.md            every test and its result
  5_REJECTED_IDEAS*.md              what we tried and why it was not accepted
  more/                             decisions, code review, design, bug hunt, predictions, older logs, map of all versions

documents/   reports of the run; start with DNBRES.md, then LOST_DAYS.md and COMPARISON_NOTEBOOK_PC.md
results/     DNBRES_30_12: one row per run, summary, reruns of lost days, test of the number of runs at a time
             dnbresults_28_12: the first check, 18 day-runs, 3 times
run_folder/  everything used for the runs:
  DNBRES/results.db        all 1,000 runs with all details (SQLite)
  DNBRES_lost/results.db   the 7 lost days, 4 more times each
  DNBRES_test/results.db   test with 1, 4, 7, 13 and 20 runs at a time
  archive_1job/, test2/    runs and tests of 28.12
  watch/                   comparison with the lecturer's baseline, reasons of the lost days
  our_stage2/              our agent (team09_b.py) and router (team09.py), as tested, commit 3d76e9c
  teachers_stage2/         the lecturer's simulator, grader and baseline, needed to run it
Links between the documents work only in the project folder. The lecture slides are not included.
"""
with zipfile.ZipFile(N,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z, tempfile.TemporaryDirectory() as T:
    z.writestr(T0+"README.txt",readme)
    for i,(d,s) in enumerate(sorted(items.items())):
        if s.endswith(".db"):
            t=os.path.join(T,f"{i}.db"); a=sqlite3.connect(f"file:{s}?mode=ro",uri=True); b=sqlite3.connect(t); a.backup(b); a.close(); b.close(); s=t
        z.write(s,T0+d)
with zipfile.ZipFile(N) as z, tempfile.TemporaryDirectory() as T:
    assert z.testzip() is None; z.extractall(T); c=sqlite3.connect(T+"/"+T0+"run_folder/DNBRES/results.db"); print(c.execute("select count(*) from runs").fetchone(),c.execute("pragma integrity_check").fetchone()); c.close()
    print("\n".join(n for n in sorted(z.namelist()) if I in n)); print(len(z.namelist()),"files",round(os.path.getsize(N)/1e6,2),"MB")
os.replace(N,Z)
