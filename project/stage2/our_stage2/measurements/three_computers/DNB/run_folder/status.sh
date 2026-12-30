date; tail -4 DNBRES/DNBRES_progress.log; tail -2 DNBRES/DNBRES_run.log; python -c "import power;print('plugged',power.plugged())"
python - <<'P'
import sqlite3
c=sqlite3.connect("file:watch/watch.db?mode=ro",uri=True); print(c.execute("select mode,count(*),sum(ratio>1),round(sum(ours)/sum(base),3) from cmp group by 1").fetchall()); print(c.execute("select seed,mode,round(ratio,2),flag from cmp where flag<>''").fetchall())
P
python watch/open.py
