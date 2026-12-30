"""The DNBRES collection: hidden-size days 7000-8499, static + dynamic. Finished runs are skipped, so start again = continue.
Blocks of 100 days, 5 minutes rest after each (team, 28.12). Failed runs are tried once more at the end.
  python dnbres_run.py JOBS"""
import os, sqlite3, subprocess, sys, time
import power
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,"DNBRES"); JOBS=sys.argv[1]
def one(sql,*a):
    c=sqlite3.connect("file:%s?mode=ro"%os.path.join(D,"results.db").replace("\\","/"),uri=True,timeout=30); r=c.execute(sql,a).fetchall(); c.close(); return r
Q="from runs r join versions v using(version_id) where v.tag='DNBRES' and seed between 7000 and 8499"
def done(a=7000,b=8499): return one("select count(*) "+Q+" and status in('ok','skipped') and seed between ? and ?",a,b)[0][0]
def run(a,b):
    power.wait_for_power()
    with open(os.path.join(D,"DNBRES_run.log"),"a",encoding="utf-8") as log:
        log.write("\n%s days %d-%d, %s at a time\n"%(time.strftime("%d.%m %H:%M:%S"),a,b,JOBS)); log.flush()
        p=subprocess.run([sys.executable,"bench.py","run","../our_stage2/team09_b.py","--tag","DNBRES","--size","hidden","--mode","both","--seeds",str(a),str(b),"--jobs",JOBS],cwd=D,stdout=log,stderr=subprocess.STDOUT)
    if p.returncode: print("bench.py ended with code %d in days %d-%d; its missing runs are tried again at the end"%(p.returncode,a,b),flush=True)
power.awake()
blocks=[(a,a+99) for a in list(range(8000,8500,100))+list(range(7000,8000,100))]
start,n0=time.time(),done(); print("START %s: %d of 3000 done, %s at a time"%(time.strftime("%d.%m %H:%M"),n0,JOBS),flush=True)
for a,b in blocks:
    if done(a,b)==2*(b-a+1): continue
    run(a,b); n=done(); left=(3000-n)*(time.time()-start)/max(1,n-n0)
    print("PROGRESS %s: days %d-%d finished, %d of 3000 runs, not ok so far %d, about %.1f h left"%(time.strftime("%d.%m %H:%M"),a,b,n,one("select count(*) "+Q+" and status<>'ok'")[0][0],left/3600),flush=True)
    if n<3000: time.sleep(300)
if done()<3000:
    bad=one("select seed,mode,status,substr(error,1,200) "+Q+" and status not in('ok','skipped')")
    print("RETRY of %d missing or failed runs:"%(3000-done()),bad,flush=True); run(7000,8499)
    print("STILL FAILED:",one("select seed,mode,status,substr(error,1,300) "+Q+" and status not in('ok','skipped')"),"missing",3000-done(),flush=True)
print("FINISHED %s: %d of 3000"%(time.strftime("%d.%m %H:%M"),done()),flush=True)
