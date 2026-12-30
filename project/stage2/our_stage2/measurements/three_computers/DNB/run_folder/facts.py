"""Key facts of the 500 days for the lessons log. Read-only."""
import sqlite3,json,statistics as st
c=sqlite3.connect("file:DNBRES/results.db?mode=ro",uri=True)
ev={}
for s,t,r,u in c.execute("select seed,time,robot,until_t from events where kind='robot_down' and mode='dynamic@hidden'"): ev.setdefault(s,[]).append((t,r,u))
O={}
for s,oid,w,k,rel,dl,de,la,rb in c.execute("select seed,order_id,weight,known_at,o.release,deadline,delivered,o.lateness,o.robot from orders o join runs using(run_id) where mode='dynamic@hidden'"): O.setdefault(s,[]).append((oid,w,k,rel,dl,de,la or 0,rb))
def brk(days):
    tot=pr=hit=hp=n=npr=0
    for s in days:
        L=sum(o[6] for o in O[s]); tot+=L; pr+=sum(o[6] for o in O[s] if o[1]==3); seen=set()
        for t,r,u in sorted(ev.get(s,[])):
            x=sorted((o for o in O[s] if o[7]==r and o[5] and o[5]>t),key=lambda o:o[5])
            if x and x[0][0] not in seen:
                o=x[0]; seen.add(o[0]); n+=1; hit+=o[6]
                if o[1]==3: npr+=1; hp+=o[6]
    return len(days),"breakdown first orders",n,"share lateness %.3f"%(hit/tot),"priority ones",npr,"share of priority lateness %.3f"%(hp/pr)
print("old 87 days:",brk(range(8031,8118))); print("500:",brk(range(8000,8500)))
w=sqlite3.connect("file:watch/watch.db?mode=ro",uri=True)
for m in("static@hidden","dynamic@hidden"):
    q=c.execute("select cost,lateness,work,queue,late_known_at_start,late_arrived_later,late_priority,sched,max_replan,seed,late_orders from runs where mode=?",(m,)).fetchall()
    S=lambda i:sum(r[i] for r in q); cs=sorted((r[0] for r in q),reverse=True)
    print(m,"lateness/cost %.3f"%(S(1)/S(0)),"arrived later share %.3f"%(S(5)/S(1)),"priority share %.3f"%(S(6)/S(1)),"top10%% days share %.3f"%(sum(cs[:50])/sum(cs)),"runs sched>=24.9:",sum(r[7]>=24.9 for r in q))
    b=[json.loads(x[0]) for x in w.execute("select base_json from cmp where mode=?",(m,))]
    print("   vs baseline:"," ".join("%s %.3f"%(k,S(i)/sum(x[k] for x in b)) for k,i in(("work",2),("queue",3),("lateness",1),("late_priority",6),("late_orders",10))))
    r=[x[0] for x in w.execute("select ratio from cmp where mode=?",(m,))]; print("   ratio median %.3f  >0.8: %d"%(st.median(r),sum(x>.8 for x in r)))
A={}
for db,tag in(("archive_1job/results.db","%"),("DNBRES_test/results.db","DNB_w1")):
    for s,m,x in sqlite3.connect(f"file:{db}?mode=ro",uri=True).execute("select seed,mode,cost from runs join versions using(version_id) where tag like ? and mode like '%hidden' and seed<=8050",(tag,)): A.setdefault((m,s),[]).append(x)
for m in("static@hidden","dynamic@hidden"):
    d=[max(v)/min(v)-1 for (k,s),v in A.items() if k==m and len(v)==2]; print("two runs one at a time",m,len(d),"median %.3f max %.3f"%(st.median(d),max(d)))
