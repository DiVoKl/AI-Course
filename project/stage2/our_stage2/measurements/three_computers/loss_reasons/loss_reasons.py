"""Why we lose: reads only saved results (bench/results.db, IPC_results.db), runs nothing. Prints the numbers of LOSS_REASONS.md
   and writes lost_days.csv.   py loss_reasons.py"""
import os,csv
import sqlite3,json,collections,statistics as st
P='file:'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..')).replace(chr(92),'/')+'/'; ENV='f621ba54d9e0'
def load(path,tag,mode='dynamic',lo=7000,hi=8499):
    c=sqlite3.connect(P+path+'?mode=ro',uri=True); R={}
    for s,i,cost,work,q in c.execute("select seed,run_id,cost,work,queue from runs join versions using(version_id) where tag=? and mode=? and env_hash=? and seed between ? and ?",(tag,mode,ENV,lo,hi)): R[s]=dict(id=i,cost=cost,work=work,queue=q,o={})
    ids={r['id']:s for s,r in R.items()}
    for i,o,w,k,rel,dl,de,la,rb in c.execute("select run_id,order_id,weight,known_at,release,deadline,delivered,lateness,robot from orders"):
        if i in ids: R[ids[i]]['o'][o]=dict(w=w,k=k,rel=rel,dl=dl,t=de,late=la,r=rb)
    for r in R.values():
        for x in r["o"].values():
            if x["t"] is None: x.update(t=99999,late=7200*x["w"],r=-1)   # never delivered: the penalty
        last={}
        for o in sorted(r['o'],key=lambda o:r['o'][o]['t']):
            x=r['o'][o]; x['begin']=last.get(x['r'],0); last[x['r']]=x['t']      # robot was free for it since its last delivery
    return R
def downs(path='bench/results.db',mode='dynamic'):
    c=sqlite3.connect(P+path+'?mode=ro',uri=True); D={}
    for s,t,r,u in c.execute("select distinct seed,time,robot,until_t from events where kind='robot_down' and mode=? and env_hash=?",(mode,ENV)): D.setdefault(s,[]).append((t,r,u))
    return D
def hit(x,dn):
    """seconds the robot stood still between its last delivery and this one"""
    return sum(max(0,min(u,x['t'])-max(t,x['begin'])) for t,r,u in dn if r==x['r'])
def causes(a,b,dn):
    out=[]
    for i,x in a['o'].items():
        y=b['o'][i]; g=x['late']-y['late']
        if g<=0: continue
        extra=g/x['w']; h=hit(x,dn)
        less=[j for j,z in a['o'].items() if j!=i and max(z['begin'],0)>=x['k'] and z['begin']<x['begin'] and z['k']<x['t'] and z['w']<=x['w'] and (z['w']<x['w'] or z['dl']>x['dl'])]
        more=[j for j,z in a['o'].items() if j!=i and z['begin']>=x['k'] and z['begin']<x['begin'] and j not in less]
        c='stuck' if h>=.5*extra else 'behind less urgent' if less else 'behind more urgent' if more else 'robots busy' if x['begin']-x['k']>=.5*extra else 'slower trip'
        out.append(dict(o=i,w=x['w'],new=x['k']>0,gap=g,cause=c,less=less,hit=h,base_hit=hit(y,dn),t=x['t'],bt=y['t'],dl=x['dl'],k=x['k'],r=x['r'],begin=x['begin']))
    return sorted(out,key=lambda q:-q['gap'])
A,B,I=load("bench/results.db","DPC"),load("bench/results.db","lecturer"),load("our_stage2/measurements/three_computers/IPC/data/IPC_results.db","IPC"); DN=downs()
LD={s for s in A if A[s]['cost']>B[s]['cost']}; LI={s for s in I if I[s]['cost']>B[s]['cost']}
won=[s for s in A if s not in LD|LI]; ctrl=[]; 
for s in sorted(LD): ctrl.append(min((p for p in won if p not in ctrl),key=lambda p:abs(B[p]['cost']-B[s]['cost'])))
def stuck(r,s): return sum(x['late'] for x in r['o'].values() if hit(x,DN[s])>0 )
def table(n,S,A=A):
    C=collections.Counter(); N=collections.Counter(); main=collections.Counter(); d1=0
    for s in S:
        w=causes(A[s],B[s],DN[s])
        for q in w: C[q['cause']]+=q['gap']; N[q['cause']]+=1
        if w: main[w[0]['cause']]+=1
    T=sum(C.values()); m=lambda f:st.mean(f(s) for s in S)
    print('\n##',n,len(S),'base %.0f ours %.0f | later orders cost +%.0f per day, saved on others %.0f'%(m(lambda s:B[s]['cost']),m(lambda s:A[s]['cost']),T/len(S),T/len(S)-m(lambda s:sum(x['late'] for x in A[s]['o'].values())-sum(x['late'] for x in B[s]['o'].values()))))
    for k,v in C.most_common(): print('  %-20s %3.0f%%  per day %5.0f orders %4d  main on %d days'%(k,100*v/T,v/len(S),N[k],main[k]))
    print('  lateness of stuck orders: ours %.0f, baseline %.0f per day'%(m(lambda s:stuck(A[s],s)),m(lambda s:stuck(B[s],s))))
    print('  late orders ours %.1f base %.1f; work ours %.0f base %.0f; queue %.0f / %.0f'%(m(lambda s:sum(x['late']>0 for x in A[s]['o'].values())),m(lambda s:sum(x['late']>0 for x in B[s]['o'].values())),m(lambda s:A[s]['work']),m(lambda s:B[s]['work']),m(lambda s:A[s]['queue']),m(lambda s:B[s]['queue'])))
table('DPC lost',sorted(LD)); table('IPC lost',sorted(LI),I); table('DPC won, same difficulty',ctrl); table('DPC all won',won)
# would the day be won if the stuck orders were as late as in the baseline / the most delayed order
for n,f in(('stuck',lambda q:q['cause']=='stuck'),('behind less urgent',lambda q:q['cause']=='behind less urgent')):
    print('days won if',n,'orders came as in the baseline:',sum(sum(q['gap'] for q in causes(A[s],B[s],DN[s]) if f(q))>=A[s]['cost']-B[s]['cost'] for s in LD),'of',len(LD))
print('priority share of the extra on lost: ',sum(q['gap'] for s in LD for q in causes(A[s],B[s],DN[s]) if q['w']==3)/sum(q['gap'] for s in LD for q in causes(A[s],B[s],DN[s])),'new orders',sum(q['gap'] for s in LD for q in causes(A[s],B[s],DN[s]) if q['new'])/sum(q['gap'] for s in LD for q in causes(A[s],B[s],DN[s])))
LD,LI=sorted(LD),sorted(LI)
def deep(n,X):
    st_=[];be=[]
    for s in X:
        for q in causes(A[s],B[s],DN[s]):
            q['s']=s
            (st_ if q['cause']=='stuck' else be if q['cause']=='behind less urgent' else []).append(q)
    g=lambda L,f:sum(q['gap'] for q in L if f(q))/max(1,sum(q['gap'] for q in L))
    print('\n##',n)
    dn=lambda q:DN[q['s']][0][0]
    print(' stuck: orders',len(st_),'priority share of gap %.2f'%g(st_,lambda q:q['w']==3),'| known and robot already free for it before the breakdown (locked) %.2f'%g(st_,lambda q:q['k']<=dn(q) and q['begin']<=dn(q)),'| arrived during the repair %.2f'%g(st_,lambda q:q['k']>dn(q)),'| on time without the standstill %.2f'%g(st_,lambda q:q['t']-q['hit']<=q['dl']),'| same order also hit in baseline %.2f'%g(st_,lambda q:q['base_hit']>0))
    def late_at(q):   # when the first less urgent order was begun, could this one still be on time?
        o=A[q['s']]['o']; b=min(max(o[j]['begin'],q['k']) for j in q['less']); return b+(q['t']-q['begin'])>q['dl']
    dur=lambda q:q['t']-q['begin']
    print(' behind: orders',len(be),'priority %.2f'%g(be,lambda q:q['w']==3),'| new orders %.2f'%g(be,lambda q:q['k']>0),'| already too late when first passed %.2f'%g(be,late_at),'| passed by 2+ %.2f'%g(be,lambda q:len(q['less'])>1),'| mean number passed %.1f'%st.mean(len(q['less']) for q in be),'| passed ones were quicker %.2f'%g(be,lambda q:st.mean(dur(dict(t=A[q['s']]['o'][j]['t'],begin=A[q['s']]['o'][j]['begin'])) for j in q['less'])<dur(q)),'| last order(s) of the robot %.2f'%g(be,lambda q:q['t']==max(x['t'] for x in A[q['s']]['o'].values() if x['r']==q['r'])))
    m=lambda f:st.mean(f(s) for s in X); o=lambda s:B[s]['o'].values()
    print(' day facts: known at start %.1f, priority %.1f, slack mean %.0f, breakdown at %.0f for %.0f s, broken robot hit in baseline %.2f, ours %.2f'%(m(lambda s:sum(x['k']==0 for x in o(s))),m(lambda s:sum(x['w']==3 for x in o(s))),m(lambda s:st.mean(x['dl']-x['rel'] for x in o(s))),m(lambda s:DN[s][0][0]),m(lambda s:DN[s][0][2]-DN[s][0][0]),m(lambda s:any(hit(x,DN[s])>0 for x in o(s))),m(lambda s:any(hit(x,DN[s])>0 for x in A[s]['o'].values()))))
    pr=lambda R,s:any(hit(x,DN[s])>0 and x['w']==3 for x in R[s]['o'].values()); la=lambda R,s:any(hit(x,DN[s])>0 and x['late']>0 for x in R[s]['o'].values())
    print(' a priority order hit: ours %.2f baseline %.2f | a hit order late: ours %.2f baseline %.2f'%(m(lambda s:pr(A,s)),m(lambda s:pr(B,s)),m(lambda s:la(A,s)),m(lambda s:la(B,s))))
deep('lost',LD); deep('won same difficulty',ctrl); deep('all 1500',sorted(A))
# one reason per lost day
rows=[]
for s in sorted(set(LD)|set(LI)):
    R,src=(A,'DPC') if s in LD else (I,'IPC'); a,b=R[s],B[s]; gap=a['cost']-b['cost']; w=causes(a,b,DN[s])
    G=collections.Counter()
    for q in w: G[q['cause']]+=q['gap']
    top=w[0] if w else None
    x,y=G['stuck'],G['behind less urgent']
    if gap<.05*b['cost']: c='practically a tie'
    elif not G: c='more driving'
    elif x>=gap and y<gap: c='stuck'
    elif y>=gap and x<gap: c='behind'
    elif x>=gap and y>=gap: c='either alone'
    elif x+y>=gap: c='both together'
    else: c='several'
    both=s in LD and s in LI
    rows.append(dict(seed=s,src=src,on='both PCs' if both else 'only '+src,ours=a['cost'],base=b['cost'],pct=100*gap/b['cost'],reason=c,stuck=round(x),behind=round(y),other=round(sum(G.values())-x-y),order=top and top['o'],prio=top and top['w']==3,tcause=top and top['cause'],torder=top and round(top['gap']),t=top and top['t'],bt=top and top['bt'],dl=top and top['dl']))
w=csv.DictWriter(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lost_days.csv'),'w',newline='',encoding='utf-8'),list(rows[0])); w.writeheader(); w.writerows(rows)
C=collections.defaultdict(list)
for r in rows: C[r['reason']].append(r)
for k,v in C.items(): print(k,len(v),'extra cost',round(sum(r['ours']-r['base'] for r in v)),[r['seed'] for r in v])
print('only one PC',[(r['seed'],r['on']) for r in rows if r['on']!='both PCs'])
print('10%+ lost',collections.Counter(r['reason'] for r in rows if r['pct']>10)); print('share of extra cost in top 10 days',sum(sorted((r['ours']-r['base'] for r in rows),reverse=True)[:10])/sum(r['ours']-r['base'] for r in rows))
for r in sorted(rows,key=lambda r:-(r['ours']-r['base']))[:12]: print(r)
q=sorted(A,key=lambda s:B[s]["cost"])
for i in range(10): X=q[i*150:i*150+150]; print("baseline tenth",i+1,round(B[X[0]]["cost"]),round(B[X[-1]]["cost"]),"lost",len(set(X)&set(LD)),"ours/baseline %.2f"%(sum(A[s]["cost"] for s in X)/sum(B[s]["cost"] for s in X)))
