"""Ends (= wakes Claude) at the next finished block of 100 days, or when something is wrong."""
import os, sqlite3, time, power
H=os.path.dirname(os.path.abspath(__file__)); L=os.path.join(H,"DNBRES","DNBRES_progress.log"); DB="file:%s?mode=ro"%os.path.join(H,"DNBRES","results.db").replace("\\","/")
def lines(): return [x.strip() for x in open(L,encoding="utf-8",errors="replace")]
def state():
    c=sqlite3.connect(DB,uri=True,timeout=30); r=c.execute("select count(*),sum(status not in('ok','skipped')) from runs").fetchone(); c.close(); return r
n0=len(lines()); (last,bad0),t=state(),time.time()
while True:
    time.sleep(20); new=lines()[n0:]; n,bad=state()
    if n!=last: last,t=n,time.time()
    why=[x for x in new if x]
    if bad>bad0: why.append("NEW FAILED RUN: %d now"%bad)
    if not power.plugged(): why.append("ON BATTERY since about %s, during the runs"%time.strftime("%H:%M"))
    if time.time()-t>1200: why.append("NO NEW RUN for 20 minutes")
    if why: print("\n".join(why)); print("%d of 3000 runs saved"%n); break
