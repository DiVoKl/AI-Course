"""Per-seed table and summary of DNBRES (days 8000-8499) from DNBRES/results.db (runs) and watch/watch.db (baseline)."""
import csv, json, math, os, sqlite3, statistics as st, random
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(H,"..","..","..")); O=os.path.join(R,"stage2","our_stage2","measurements","DNBRES_30_12")
def db(p):
    c=sqlite3.connect("file:%s?mode=ro"%os.path.join(H,p).replace("\\","/"),uri=True); c.row_factory=sqlite3.Row; return c
runs=[dict(r) for r in db("DNBRES/results.db").execute("select r.* from runs r join versions v using(version_id) where v.tag='DNBRES' and seed between 8000 and 8499 order by seed,mode")]
base={(r["seed"],r["mode"]):r for r in db("watch/watch.db").execute("select * from cmp")}
assert len(runs)==1000 and len({(r["seed"],r["mode"]) for r in runs})==1000
assert {r["seed"] for r in runs}==set(range(8000,8500)); assert all((r["seed"],r["mode"]) in base for r in runs)
with open(os.path.join(O,"DNBRES_per_seed.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow("seed mode cost baseline cost/baseline lost status error runtime_s schedule_cpu_s max_replan_cpu_s replans late_orders lateness late_priority late_normal work queue missed stranded router_errors finished".split())
    for r in runs:
        b=base[(r["seed"],r["mode"])]["base"]
        w.writerow([r["seed"],r["mode"].split("@")[0],r["cost"],b,round(r["cost"]/b,4),int(r["cost"]>b),r["status"],r["error"] or "",r["wall"],r["sched"],r["max_replan"],r["n_replans"],r["late_orders"],r["lateness"],r["late_priority"],r["late_normal"],r["work"],r["queue"],len(json.loads(r["missed"])),len(json.loads(r["stranded"])),r["router_errors"],r["created"]])
random.seed(1); S={}
for m in("static","dynamic"):
    q=[r for r in runs if r["mode"]==m+"@hidden"]; c=[r["cost"] for r in q]; b=[base[(r["seed"],r["mode"])]["base"] for r in q]; n=len(c)
    mean=st.mean(c); sd=st.stdev(c); h=1.965*sd/math.sqrt(n); lost=[(r["seed"],round(100*(x/y-1),1)) for r,x,y in zip(q,c,b) if x>y]
    bt=[]
    for _ in range(4000):
        i=random.choices(range(n),k=n); bt.append(sum(c[k] for k in i)/sum(b[k] for k in i))
    bt.sort(); k=len(lost); p=k/n; z=1.96; d=1+z*z/n; mid=(p+z*z/2/n)/d; e=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d
    S[m]=dict(days=n,mean=mean,median=st.median(c),std=sd,min=[min(c),q[c.index(min(c))]["seed"]],max=[max(c),q[c.index(max(c))]["seed"]],ci95=[mean-h,mean+h],baseline_mean=st.mean(b),cost_over_baseline=sum(c)/sum(b),cost_over_baseline_ci95=[bt[100],bt[3899]],won=n-k,lost=lost,lost_rate_ci95=[mid-e,mid+e],
      late_orders=sum(r["late_orders"] for r in q),days_without_late=sum(r["late_orders"]==0 for r in q),failed=sum(r["status"]!="ok" or not r["valid"] for r in q),schedule_over_limit=sum(r["sched_over"] for r in q),max_sched=max(r["sched"] for r in q),max_replan=max(r["max_replan"] for r in q),missed=sum(len(json.loads(r["missed"])) for r in q),stranded=sum(len(json.loads(r["stranded"])) for r in q),router_errors=sum(r["router_errors"] for r in q),mean_runtime=st.mean(r["wall"] for r in q))
    for tag,lo,hi in(("28.12","2026-12-28","2026-12-29"),("30.12","2026-12-30","2026-12-31")):
        x=[(r["cost"],y) for r,y in zip(q,b) if lo<r["created"]<hi]; S[m]["cost/baseline runs of "+tag]=[len(x),sum(a for a,_ in x)/sum(y for _,y in x)]
json.dump(S,open(os.path.join(O,"DNBRES_summary.json"),"w"),indent=1); print(json.dumps(S))
if __name__=="__main__":
    me={(r["seed"],r["mode"]):r["cost"] for r in runs}
    J=json.load(open(os.path.join(R,"stage2/our_stage2/measurements/plans_d_27_12/results_hidden_new2.json")))
    by={}
    for r in J:
        if r["name"]=="d17v6r2": by.setdefault(r["seed"],[]).append((r["cost"],r["baseline"]))
    print("final version PC 8011-8030 dynamic",len(by)); 
    for s,v in sorted(by.items()): print(s,[x for x,_ in v],"DNB",me[(s,"dynamic@hidden")],"base",v[0][1],base[(s,"dynamic@hidden")]["base"])
    a=sum(st.mean(x for x,_ in v) for v in by.values()); d=sum(me[(s,"dynamic@hidden")] for s in by); print("PC",a,"runs",[sum(v[i][0] for v in by.values()) for i in range(2)],"DNB",d,d/a-1, "median",st.median(me[(s,"dynamic@hidden")]/st.mean(x for x,_ in v)-1 for s,v in by.items()),"DNB dearer",sum(me[(s,"dynamic@hidden")]>st.mean(x for x,_ in v) for s,v in by.items()))
    c=sqlite3.connect("file:"+os.path.join(R,"stage2/bench/results.db").replace("\\","/")+"?mode=ro",uri=True)
    for m in("static@hidden","dynamic@hidden"):
        o=dict(c.execute("select seed,avg(cost) from runs join versions using(version_id) where tag='candidate' and mode=? and seed between 8001 and 8010 group by 1",(m,)).fetchall()); print("16.12 version",m,len(o),sum(o.values()),"DNB",sum(me[(s,m)] for s in o))
