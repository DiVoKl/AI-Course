"""
replay.py - writes the visual replay of a run as ONE html file (opens in any browser, no internet needed).
Used by grader_b.py --show and show_route.py. You do not need to call it yourself.
"""
import json

KIND_CODE = {"drive": 0, "charge": 1, "queue": 2, "service": 3, "wait": 4, "down": 5, "stranded": 6}


def campus_json(d):
    edges = []
    seen = set()
    for u in range(d.n):
        for e in d.out[u]:
            two = any(x.to == u for x in d.out[e.to])
            key = (min(u, e.to), max(u, e.to))
            if two:
                if key in seen:
                    continue
                seen.add(key)
            edges.append([u, e.to, 0 if two else 1])
    return {"pos": [list(d.pos[i]) for i in range(d.n)], "edges": edges, "chargers": sorted(d.chargers),
            "cap": d.cap, "tc": d.tc}


def write(path, day, run, title="", entry=None, extra=None):
    """day: fleet.Day, run: the dict produced by grader_b's worker."""
    segs = {}
    for rid, ss in run["segs"].items():
        segs[str(rid)] = [[s[0], s[1], KIND_CODE.get(s[2], 0), s[3], s[4], s[5], s[6], s[7]] for s in ss]
    orders = []
    picked = {}
    for rid, lg in run["logs"].items():
        for ent in lg:
            if ent[0] == "pickup":
                picked[ent[4]] = (ent[2], int(rid))
    for o in day.orders:
        orders.append({"id": o.id, "p": o.pickup, "d": o.dropoff, "rel": o.release, "dl": o.deadline, "w": o.weight,
                       "known": o.known_at, "pick": picked.get(o.id, (None,))[0],
                       "by": picked.get(o.id, (None, None))[1],
                       "done": run["delivered"].get(o.id, run["delivered"].get(str(o.id)))})
    data = {
        "title": title, "campus": campus_json(day.data),
        "robots": [{"id": r.id, "start": r.start, "bat": r.battery} for r in day.robots],
        "segs": segs, "orders": orders, "events": day.events, "mode": day.mode,
        "alpha": day.alpha, "missed_penalty": day.missed_penalty, "day_len": day.day_len,
        "result": {k: run.get(k) for k in ("cost", "lateness", "work", "late", "missed", "stranded", "queue_wait", "end_time")},
        "official_cost": (entry or {}).get("runs", [{}])[0].get("official_cost") if entry else run.get("cost"),
        "baseline": (entry or {}).get("baseline"), "best_known": (entry or {}).get("best_known"),
        "router": run.get("router"), "router_budget": day.router_budget, "router_failures": run.get("router_failures"),
        "schedule_secs": run.get("schedule_secs"), "schedule_error": run.get("schedule_error"),
        "replans": run.get("replans", []), "what_ifs": run.get("what_ifs"),
        "series": run.get("series", {}), "notes": run.get("notes", []), "warnings": run.get("warnings", []),
    }
    if extra:
        data.update(extra)
    html = TEMPLATE.replace("__TITLE__", _esc(title)).replace("__DATA__", json.dumps(data, separators=(",", ":")))
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>__TITLE__</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#0f1420;--panel:#161d2c;--panel2:#1c2537;--line:#2a3550;--ink:#e6ebf5;--mute:#8b97b0;--good:#3ddc97;--warn:#ffb547;--bad:#ff5d6c;--acc:#5aa9ff}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--ink);font:13px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
#app{display:grid;grid-template-columns:minmax(0,1fr) 380px;grid-template-rows:auto minmax(0,1fr) auto;height:100vh;gap:10px;padding:10px}
header{grid-column:1/3;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
h1{font-size:16px;margin:0;font-weight:650;letter-spacing:.2px}
.chip{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:4px 10px;color:var(--mute)}
.chip b{color:var(--ink);font-weight:650}
#mapwrap{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden;min-height:300px}
canvas{display:block}
#side{display:flex;flex-direction:column;gap:10px;overflow:auto;min-height:0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.card h2{font-size:11px;text-transform:uppercase;letter-spacing:1px;color:var(--mute);margin:0 0 8px;font-weight:650}
.big{font-size:26px;font-weight:700;font-variant-numeric:tabular-nums}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px}
.kv{display:flex;justify-content:space-between;gap:8px}.kv span:first-child{color:var(--mute)}.kv span:last-child{font-variant-numeric:tabular-nums;font-weight:600}
.robot{display:grid;grid-template-columns:18px 1fr 74px;align-items:center;gap:8px;padding:4px 0;border-top:1px solid var(--line)}
.robot:first-of-type{border-top:0}
.dot{width:14px;height:14px;border-radius:50%}
.bat{height:8px;background:var(--panel2);border-radius:4px;overflow:hidden;border:1px solid var(--line)}.bat i{display:block;height:100%}
.state{color:var(--mute);font-size:12px}
#controls{grid-column:1/3;display:flex;align-items:center;gap:10px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:8px 12px}
button{background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:6px 12px;font:inherit;cursor:pointer}
button:hover{border-color:var(--acc)}
#scrub{flex:1;accent-color:var(--acc)}
select{background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:5px}
#gantt{width:100%;display:block}
.log{max-height:170px;overflow:auto;font-size:12px}
.log div{padding:2px 0;border-top:1px dashed var(--line)}.log div:first-child{border-top:0}
.t{color:var(--mute);font-variant-numeric:tabular-nums;margin-right:6px}
.legend{display:flex;gap:10px;flex-wrap:wrap;color:var(--mute);font-size:11px;margin-top:6px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.bad{color:var(--bad)}.good{color:var(--good)}.warn{color:var(--warn)}
#tip{position:absolute;pointer-events:none;background:#0b0f18ee;border:1px solid var(--line);border-radius:8px;padding:6px 8px;font-size:12px;display:none;max-width:260px}
</style></head><body>
<div id="app">
<header><h1 id="title"></h1><span class="chip" id="c_cost"></span><span class="chip" id="c_late"></span><span class="chip" id="c_ref"></span><span class="chip" id="c_mode"></span></header>
<div id="mapwrap"><canvas id="map"></canvas><div id="tip"></div></div>
<div id="side">
 <div class="card"><h2>Clock</h2><div style="display:flex;justify-content:space-between;align-items:end"><div class="big" id="clock">00:00:00</div><div style="text-align:right"><div id="m_deliv"></div><div id="m_cost" class="state"></div></div></div></div>
 <div class="card"><h2>Robots</h2><div id="robots"></div></div>
 <div class="card"><h2>Your AI components</h2><div class="grid2" id="ai"></div>
   <div style="margin-top:8px;display:flex;gap:8px;align-items:center"><select id="series"></select><span class="state" id="series_note"></span></div>
   <canvas id="chart" height="150"></canvas></div>
 <div class="card"><h2>What happened</h2><div class="log" id="log"></div></div>
</div>
<div id="controls"><button id="play">Play</button><button id="restart">Restart</button>
 <span class="state">speed</span><select id="speed"><option>10</option><option>30</option><option selected>60</option><option>120</option><option>300</option><option>600</option></select><span class="state">x</span>
 <input type="range" id="scrub" min="0" max="1000" value="0"><span class="state" id="endlbl"></span></div>
</div>
<script>
const D=__DATA__;
const COLORS=["#5aa9ff","#ff8a5b","#3ddc97","#c38bff","#ffd166","#ff5d9e","#4dd6e8","#a3e635"];
const KIND=["drive","charge","queue","service","wait","down","stranded"];
const KCOL={drive:"#5aa9ff",charge:"#3ddc97",queue:"#ffb547",service:"#c38bff",wait:"#56607a",down:"#ff5d6c",stranded:"#ff5d6c"};
const $=id=>document.getElementById(id);
const fmt=t=>{t=Math.max(0,Math.round(t));const h=Math.floor(t/3600),m=Math.floor(t%3600/60),s=t%60;return String(h).padStart(2,"0")+":"+String(m).padStart(2,"0")+":"+String(s).padStart(2,"0")};
const num=x=>x==null?"-":Math.round(x).toLocaleString("en-US");
const C=D.campus, P=C.pos, chargers=new Set(C.chargers);
let END=0; for(const k in D.segs){for(const s of D.segs[k]) END=Math.max(END,s[1])}
for(const o of D.orders){if(o.done) END=Math.max(END,o.done)} END=Math.max(END,10);
$("title").textContent=D.title||"Replay";
$("c_cost").innerHTML="cost <b>"+num(D.official_cost)+"</b>";
$("c_late").innerHTML=D.part_a?("edge calls <b>"+num(D.part_a.calls)+"</b> / "+num(D.part_a.budget)):"late <b>"+(D.result.late||[]).length+"</b> · missed <b>"+(D.result.missed||[]).length+"</b> · stranded <b>"+(D.result.stranded||[]).length+"</b>";
$("c_ref").innerHTML=D.risk?("threshold <b>"+D.threshold+"</b> · labels = predicted risk"):D.best_known!=null?("baseline <b>"+num(D.baseline)+"</b> · best known <b>"+num(D.best_known)+"</b>"):(D.part_a?"part A route":"no reference for this day");
$("c_mode").innerHTML=D.part_a?"<b>part A</b>":("<b>"+D.mode+"</b> day");
$("endlbl").textContent=fmt(END);
// ---------- robot state at time t
const segIdx={};
function segAt(rid,t){const S=D.segs[rid]||[];let lo=0,hi=S.length-1,ans=-1;while(lo<=hi){const m=(lo+hi)>>1;if(S[m][0]<=t){ans=m;lo=m+1}else hi=m-1}return ans}
function robotAt(r,t){
 const S=D.segs[r.id]||[];const i=segAt(r.id,t);
 if(i<0) return {x:P[r.start][0],y:P[r.start][1],kind:"idle",bat:r.bat,at:r.start,car:-1};
 const s=S[i];const k=KIND[s[2]];
 if(t<=s[1]||k==="stranded"&&i===S.length-1){
  if(k==="drive"){const f=s[1]>s[0]?(t-s[0])/(s[1]-s[0]):1;const a=P[s[3]],b=P[s[4]];
    return {x:a[0]+(b[0]-a[0])*f,y:a[1]+(b[1]-a[1])*f,kind:k,bat:s[5]+(s[6]-s[5])*f,at:s[3],to:s[4],car:s[7]}}
  const f=s[1]>s[0]?(t-s[0])/(s[1]-s[0]):1;
  return {x:P[s[3]][0],y:P[s[3]][1],kind:k,bat:s[5]+(s[6]-s[5])*f,at:s[3],car:s[7]}}
 const last=S[S.length-1];const stuck=last&&KIND[last[2]]==="stranded"&&t>=last[0];
 return {x:P[s[4]][0],y:P[s[4]][1],kind:stuck?"stranded":"idle",bat:s[6],at:s[4],car:t<s[1]?s[7]:-1}}
// ---------- map
const cv=$("map"),ctx=cv.getContext("2d");let W=0,H=0,sc=1,ox=0,oy=0,dpr=1;
let minx=1e9,miny=1e9,maxx=-1e9,maxy=-1e9;for(const p of P){minx=Math.min(minx,p[0]);miny=Math.min(miny,p[1]);maxx=Math.max(maxx,p[0]);maxy=Math.max(maxy,p[1])}
function resize(){const w=$("mapwrap").getBoundingClientRect();dpr=window.devicePixelRatio||1;W=w.width;H=w.height;cv.width=W*dpr;cv.height=H*dpr;cv.style.width=W+"px";cv.style.height=H+"px";
 const pad=34, gh=ganttH(), kl=W>820?200:pad;sc=Math.min((W-kl-pad)/(maxx-minx),(H-gh-2*pad)/(maxy-miny));ox=kl+(W-kl-pad-(maxx-minx)*sc)/2;oy=pad+(H-gh-2*pad-(maxy-miny)*sc)/2;draw()}
const X=x=>ox+(x-minx)*sc, Y=y=>oy+(y-miny)*sc;
function ganttH(){return 26+18*D.robots.length}
let T=0,playing=false,last=null;
function charging(t){const m={};for(const r of D.robots){const st=robotAt(r,t);if(st.kind==="charge")m[st.at]=r.id;}return m}
function queues(t){const m={};for(const r of D.robots){const st=robotAt(r,t);if(st.kind==="queue")m[st.at]=(m[st.at]||0)+1;}return m}
function draw(){
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,W,H);
 // roads
 ctx.lineWidth=1.2;
 for(const e of C.edges){const a=P[e[0]],b=P[e[1]];ctx.strokeStyle=e[2]?"#3a4a6d":"#2c3956";ctx.beginPath();ctx.moveTo(X(a[0]),Y(a[1]));ctx.lineTo(X(b[0]),Y(b[1]));ctx.stroke();
  if(e[2]){const mx=(X(a[0])+X(b[0]))/2,my=(Y(a[1])+Y(b[1]))/2,ang=Math.atan2(Y(b[1])-Y(a[1]),X(b[0])-X(a[0]));ctx.fillStyle="#4a5d86";ctx.beginPath();ctx.moveTo(mx+5*Math.cos(ang),my+5*Math.sin(ang));ctx.lineTo(mx+5*Math.cos(ang+2.5),my+5*Math.sin(ang+2.5));ctx.lineTo(mx+5*Math.cos(ang-2.5),my+5*Math.sin(ang-2.5));ctx.fill()}}
 // search overlay (part A)
 if(D.search&&showSearch){const n=Math.floor(D.search.length*searchFrac);for(let i=0;i<n;i++){const v=D.search[i][0],k=D.search[i][1];const f=i/Math.max(1,D.search.length);
   if(k===0){ctx.fillStyle="hsla("+(200-160*f)+",90%,60%,0.4)";ctx.beginPath();ctx.arc(X(P[v][0]),Y(P[v][1]),9,0,7);ctx.fill()}
   else{ctx.strokeStyle="rgba(195,139,255,0.7)";ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(X(P[v][0]),Y(P[v][1]),12,0,7);ctx.stroke()}}}
 // planned route (part A)
 if(D.route){ctx.strokeStyle="#ffd16688";ctx.lineWidth=4;ctx.beginPath();D.route.forEach((v,i)=>{i?ctx.lineTo(X(P[v][0]),Y(P[v][1])):ctx.moveTo(X(P[v][0]),Y(P[v][1]))});ctx.stroke()}
 if(D.part_a){for(const [v,l,c] of [[D.part_a.start,"S","#5aa9ff"],[D.part_a.goal,"G","#ffd166"]]){if(v==null)continue;const x=X(P[v][0]),y=Y(P[v][1]);ctx.strokeStyle=c;ctx.lineWidth=2.5;ctx.beginPath();ctx.arc(x,y,16,0,7);ctx.stroke();ctx.fillStyle=c;ctx.font="bold 12px system-ui";ctx.textAlign="center";ctx.fillText(l,x,y-20)}}
 // buildings
 for(let i=0;i<P.length;i++){if(chargers.has(i))continue;ctx.fillStyle="#56627e";ctx.beginPath();ctx.arc(X(P[i][0]),Y(P[i][1]),3,0,7);ctx.fill()}
 const ch=charging(T),qu=queues(T);
 for(const c of C.chargers){const x=X(P[c][0]),y=Y(P[c][1]);const busy=ch[c]!=null;
  ctx.fillStyle=busy?COLORS[ch[c]%8]+"33":"#1d2a22";ctx.strokeStyle=busy?COLORS[ch[c]%8]:"#3ddc97";ctx.lineWidth=busy?2.5:1.5;
  roundRect(x-9,y-9,18,18,4);ctx.fill();ctx.stroke();
  ctx.fillStyle="#3ddc97";ctx.beginPath();ctx.moveTo(x+1,y-6);ctx.lineTo(x-4,y+1);ctx.lineTo(x,y+1);ctx.lineTo(x-1,y+6);ctx.lineTo(x+4,y-1);ctx.lineTo(x,y-1);ctx.closePath();ctx.fill();
  if(qu[c]){ctx.fillStyle="#ffb547";ctx.beginPath();ctx.arc(x+11,y-11,8,0,7);ctx.fill();ctx.fillStyle="#111";ctx.font="bold 11px system-ui";ctx.textAlign="center";ctx.fillText(qu[c],x+11,y-7)}}
 // orders
 for(const o of D.orders){if(T<o.known)continue;
  const lateNow=(o.done?o.done:T)>o.dl;const urgent=!o.done&&T>o.dl-600;
  if(o.pick==null||T<o.pick){ // waiting at pickup
   const x=X(P[o.p][0]),y=Y(P[o.p][1]);ctx.save();ctx.translate(x,y-12);ctx.rotate(Math.PI/4);
   ctx.fillStyle=T<o.rel?"#56607a":(lateNow?"#ff5d6c":urgent?"#ffb547":"#ffd166");ctx.fillRect(-5,-5,10,10);
   if(o.w>1){ctx.strokeStyle="#fff";ctx.lineWidth=1.5;ctx.strokeRect(-6.5,-6.5,13,13)}ctx.restore();
   if(D.risk&&D.risk[o.id]!=null){const pr=D.risk[o.id],fl=pr>=D.threshold;ctx.font="bold 10px system-ui";ctx.textAlign="center";ctx.fillStyle=fl?"#ff5d6c":"#8b97b0";ctx.fillText(Math.round(100*pr)+"%",x,y-24)}}
  else if(!o.done||T<o.done){ // being carried: show target
   const x=X(P[o.d][0]),y=Y(P[o.d][1]);ctx.strokeStyle=lateNow?"#ff5d6c":"#ffd166";ctx.lineWidth=2;ctx.setLineDash([3,3]);ctx.beginPath();ctx.arc(x,y,10,0,7);ctx.stroke();ctx.setLineDash([])}
  else if(T-o.done<90){const x=X(P[o.d][0]),y=Y(P[o.d][1]);const a=1-(T-o.done)/90;ctx.strokeStyle=(o.done>o.dl?"rgba(255,93,108,":"rgba(61,220,151,")+a+")";ctx.lineWidth=3;ctx.beginPath();ctx.arc(x,y,10+16*(1-a),0,7);ctx.stroke()}}
 // robots
 for(const r of D.robots){const st=robotAt(r,T);const col=COLORS[r.id%8];
  const S=D.segs[r.id]||[];const i=segAt(r.id,T);ctx.strokeStyle=col+"55";ctx.lineWidth=3;ctx.beginPath();let started=false;
  for(let j=Math.max(0,i-6);j<=i&&j>=0;j++){const s=S[j];if(KIND[s[2]]!=="drive")continue;const a=P[s[3]];if(!started){ctx.moveTo(X(a[0]),Y(a[1]));started=true}else ctx.lineTo(X(a[0]),Y(a[1]));
    if(j<i){const b=P[s[4]];ctx.lineTo(X(b[0]),Y(b[1]))}}
  if(started){ctx.lineTo(X(st.x),Y(st.y));ctx.stroke()}
  if(st.car>=0){const o=D.orders[st.car];if(o){ctx.strokeStyle=col+"66";ctx.lineWidth=1;ctx.setLineDash([2,4]);ctx.beginPath();ctx.moveTo(X(st.x),Y(st.y));ctx.lineTo(X(P[o.d][0]),Y(P[o.d][1]));ctx.stroke();ctx.setLineDash([])}}
  const x=X(st.x),y=Y(st.y);
  if(st.kind==="charge"){const pr=6+3*Math.sin(T/20);ctx.strokeStyle="#3ddc97";ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,11+pr,0,7);ctx.stroke()}
  if(st.kind==="queue"){ctx.strokeStyle="#ffb547";ctx.lineWidth=2;ctx.setLineDash([4,3]);ctx.beginPath();ctx.arc(x,y,15,0,7);ctx.stroke();ctx.setLineDash([])}
  ctx.fillStyle=(st.kind==="down"||st.kind==="stranded")?"#4a4f5c":col;ctx.strokeStyle="#0f1420";ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,10,0,7);ctx.fill();ctx.stroke();
  ctx.fillStyle="#0f1420";ctx.font="bold 11px system-ui";ctx.textAlign="center";ctx.fillText(r.id,x,y+4);
  if(st.car>=0){ctx.fillStyle="#ffd166";ctx.fillRect(x+6,y-14,8,8);ctx.strokeStyle="#0f1420";ctx.lineWidth=1;ctx.strokeRect(x+6,y-14,8,8)}
  if(st.kind==="down"||st.kind==="stranded"){ctx.strokeStyle="#ff5d6c";ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(x-6,y-6);ctx.lineTo(x+6,y+6);ctx.moveTo(x+6,y-6);ctx.lineTo(x-6,y+6);ctx.stroke()}
  // battery arc
  const f=Math.max(0,Math.min(1,st.bat/C.cap));ctx.strokeStyle=f<.15?"#ff5d6c":f<.35?"#ffb547":"#3ddc97";ctx.lineWidth=3;ctx.beginPath();ctx.arc(x,y,13.5,-Math.PI/2,-Math.PI/2+f*2*Math.PI);ctx.stroke()}
 drawKey();
 drawGantt();
}
function drawKey(){const x=12,y=12;
 if(D.part_a){ctx.fillStyle="#0f1420cc";roundRect(x,y,178,92,8);ctx.fill();ctx.strokeStyle="#2a3550";ctx.lineWidth=1;ctx.stroke();ctx.font="11px system-ui";ctx.textAlign="left";
  const row=(i,t)=>{ctx.fillStyle="#c9d2e3";ctx.fillText(t,x+30,y+20+i*17)};
  ctx.fillStyle="hsla(200,90%,60%,0.6)";ctx.beginPath();ctx.arc(x+16,y+16,6,0,7);ctx.fill();row(0,"edges_from: early (blue)");ctx.fillStyle="hsla(40,90%,60%,0.6)";ctx.beginPath();ctx.arc(x+16,y+33,6,0,7);ctx.fill();row(1,"... to late (orange)");
  ctx.strokeStyle="rgba(195,139,255,0.9)";ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(x+16,y+50,6,0,7);ctx.stroke();row(2,"edges_to (e.g. heuristic)");
  ctx.strokeStyle="#ffd16699";ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(x+9,y+67);ctx.lineTo(x+23,y+67);ctx.stroke();row(3,"the route found");
  ctx.strokeStyle="#3ddc97";ctx.lineWidth=1.5;roundRect(x+11,y+79,10,10,2);ctx.stroke();row(4,"charger");return}ctx.fillStyle="#0f1420cc";roundRect(x,y,178,D.risk?125:108,8);ctx.fill();ctx.strokeStyle="#2a3550";ctx.lineWidth=1;ctx.stroke();
 ctx.font="11px system-ui";ctx.textAlign="left";const row=(i,t)=>{ctx.fillStyle="#c9d2e3";ctx.fillText(t,x+30,y+20+i*17)};
 const dia=(i,c,ring)=>{ctx.save();ctx.translate(x+16,y+16+i*17);ctx.rotate(Math.PI/4);ctx.fillStyle=c;ctx.fillRect(-4,-4,8,8);if(ring){ctx.strokeStyle="#fff";ctx.lineWidth=1.3;ctx.strokeRect(-5.5,-5.5,11,11)}ctx.restore()};
 dia(0,"#ffd166");row(0,"parcel waiting (white = priority)");dia(1,"#ffb547");row(1,"deadline soon");dia(2,"#ff5d6c");row(2,"already late");
 ctx.strokeStyle="#ffd166";ctx.setLineDash([3,3]);ctx.beginPath();ctx.arc(x+16,y+16+3*17,5,0,7);ctx.stroke();ctx.setLineDash([]);row(3,"where a carried parcel goes");
 ctx.strokeStyle="#3ddc97";ctx.lineWidth=1.5;roundRect(x+11,y+11+4*17,10,10,2);ctx.stroke();row(4,"charger (number = queue)");
 ctx.strokeStyle="#3ddc97";ctx.lineWidth=2.5;ctx.beginPath();ctx.arc(x+16,y+16+5*17,5,-1.57,2);ctx.stroke();row(5,"ring around robot = battery");
 if(D.risk){ctx.font="bold 10px system-ui";ctx.textAlign="center";ctx.fillStyle="#ff5d6c";ctx.fillText("40%",x+16,y+20+6*17);ctx.textAlign="left";row(6,"risk (red = flagged)")}}
function roundRect(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}
function drawGantt(){const gh=ganttH(),y0=H-gh+6,x0=40,x1=W-14;const sx=t=>x0+(x1-x0)*t/END;
 ctx.fillStyle="#121827";ctx.fillRect(0,y0-6,W,gh);ctx.strokeStyle="#2a3550";ctx.beginPath();ctx.moveTo(0,y0-6);ctx.lineTo(W,y0-6);ctx.stroke();
 D.robots.forEach((r,k)=>{const y=y0+4+k*18;ctx.fillStyle=COLORS[r.id%8];ctx.font="bold 11px system-ui";ctx.textAlign="right";ctx.fillText("R"+r.id,x0-8,y+10);
  ctx.fillStyle="#1c2537";ctx.fillRect(x0,y,x1-x0,12);
  for(const s of D.segs[r.id]||[]){const k2=KIND[s[2]];if(k2==="stranded"){ctx.fillStyle="#ff5d6c";ctx.fillRect(sx(s[0])-1,y-2,3,16);continue}
   ctx.fillStyle=KCOL[k2];ctx.fillRect(sx(s[0]),y+(k2==="drive"&&s[7]<0?3:0),Math.max(1,sx(s[1])-sx(s[0])),k2==="drive"&&s[7]<0?6:12)}});
 for(const e of D.events){if(e.kind==="robot_stranded")continue;ctx.strokeStyle=e.kind==="new_orders"?"#ffd16666":e.kind==="world_change"?"#ffb547":"#ff5d6c";ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(sx(e.time),y0);ctx.lineTo(sx(e.time),y0+4+18*D.robots.length);ctx.stroke()}
 ctx.strokeStyle="#fff";ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(sx(T),y0-4);ctx.lineTo(sx(T),y0+2+18*D.robots.length);ctx.stroke();
 ctx.font="10px system-ui";ctx.textAlign="left";let lx=x0;
 [["drive","drive (thick = carrying)"],["charge","charge"],["queue","queue at charger"],["service","pick-up / drop-off"],["wait","wait for release"],["down","broken down / stranded"]].forEach(([k,l])=>{ctx.fillStyle=KCOL[k];ctx.fillRect(lx,H-12,9,9);ctx.fillStyle="#8b97b0";ctx.fillText(l,lx+13,H-4);lx+=ctx.measureText(l).width+28});
}
// ---------- side panel
function sidePanel(){
 $("clock").textContent=fmt(T);
 let deliv=0,late=0,lat=0,known=0;for(const o of D.orders){if(T>=o.known)known++;if(o.done&&o.done<=T){deliv++;if(o.done>o.dl){late++;lat+=o.w*(o.done-o.dl)}}else if(T>o.dl&&T>=o.known){lat+=o.w*(T-o.dl)}}
 let work=0;for(const k in D.segs)for(const s of D.segs[k]){const kk=KIND[s[2]];if(kk==="drive"||kk==="charge"||kk==="service"){if(s[0]<T)work+=Math.min(T,s[1])-s[0]}}
 if(D.part_a){$("m_deliv").innerHTML="route time so far <b>"+fmt(T)+"</b>";$("m_cost").textContent="total: "+(D.part_a.cost!=null?D.part_a.cost+" s":"no route")+(D.part_a.opt!=null?" · optimal "+D.part_a.opt+" s":"");}
 else $("m_deliv").innerHTML="<b>"+deliv+"</b> / "+known+" known orders delivered"+(late?" · <span class='bad'>"+late+" late</span>":"");
 if(!D.part_a)
 $("m_cost").textContent="cost so far ≈ "+num(lat+D.alpha*work)+"  (lateness "+num(lat)+" + "+D.alpha+"×work "+num(work)+")";
 let h="";for(const r of D.robots){const st=robotAt(r,T);const f=Math.max(0,Math.min(1,st.bat/C.cap));
  const txt={drive:"driving "+st.at+" → "+st.to,charge:"charging at "+st.at,queue:"waiting for charger "+st.at,service:"pick-up / drop-off at "+st.at,wait:"waiting for release at "+st.at,down:"broken down at "+st.at,stranded:"STRANDED at "+st.at+" (router failed)",idle:"idle at "+st.at}[st.kind]||st.kind;
  h+="<div class='robot'><div class='dot' style='background:"+COLORS[r.id%8]+"'></div><div><div><b>Robot "+r.id+"</b>"+(st.car>=0?" · carrying #"+st.car:"")+"</div><div class='state "+(st.kind==="stranded"||st.kind==="down"?"bad":"")+"'>"+txt+"</div></div>"+
   "<div><div class='bat'><i style='width:"+(100*f)+"%;background:"+(f<.15?"#ff5d6c":f<.35?"#ffb547":"#3ddc97")+"'></i></div><div class='state' style='text-align:right'>"+Math.round(st.bat)+" / "+C.cap+"</div></div></div>"}
 $("robots").innerHTML=h;
 const lg=[];for(const e of D.events){if(e.time<=T)lg.push([e.time,e.kind==="new_orders"?"🆕 "+e.orders.length+" new order(s): #"+e.orders.join(", #"):e.kind==="robot_down"?"<span class='bad'>robot "+e.robot+" broke down until "+fmt(e.until)+"</span>":e.kind==="world_change"?"<span class='warn'>⚠ "+(e.note||"the campus changed")+"</span>":e.kind])}
 for(const k in D.segs){for(const s of D.segs[k])if(KIND[s[2]]==="stranded"&&s[0]<=T)lg.push([s[0],"<span class='bad'>robot "+k+" STRANDED at building "+s[3]+" (battery "+s[5]+")</span>"])}
 for(const o of D.orders){if(o.done&&o.done<=T)lg.push([o.done,(o.done>o.dl?"<span class='warn'>order #"+o.id+" delivered "+fmt(o.done-o.dl)+" late</span>":"<span class='good'>order #"+o.id+" delivered on time</span>")+(o.w>1?" (priority)":"")+(D.risk&&D.risk[o.id]!=null?riskNote(o):"")]);
  else if(T>o.dl&&T>=o.known&&!o.done) {} }
 for(const r of D.replans||[]){if(r.time<=T)lg.push([r.time,"replan() for "+r.kind+": "+(r.error?"<span class='bad'>crashed</span>":r.over?"<span class='bad'>too slow</span>":r.secs.toFixed(2)+" s")])}
 lg.sort((a,b)=>b[0]-a[0]);$("log").innerHTML=lg.slice(0,80).map(x=>"<div><span class='t'>"+fmt(x[0])+"</span>"+x[1]+"</div>").join("")||"<div class='state'>nothing yet</div>";
}
function riskNote(o){const p=D.risk[o.id],fl=p>=D.threshold,late=o.done>o.dl;const right=fl===late;
 return " · risk "+Math.round(100*p)+"% "+(fl?"(flagged)":"(not flagged)")+" → "+(right?"<span class='good'>prediction right</span>":"<span class='bad'>prediction wrong</span>")}
function aiPanel(){const R=D.router||{};const items=[];
 if(D.part_a){items.push(["edge calls",num(D.part_a.calls)+" / "+num(D.part_a.budget)],["route time",num(D.part_a.cost)+" s"],["optimal",D.part_a.opt!=null?num(D.part_a.opt)+" s":"-"],["solve() time",D.part_a.secs.toFixed(2)+" s"],["result",D.part_a.error?"<span class='bad'>"+D.part_a.error+"</span>":"<span class='good'>ok</span>"],["buildings expanded",num(new Set((D.search||[]).filter(x=>x[1]===0).map(x=>x[0])).size)+" / "+P.length],["edges_to calls",num((D.search||[]).filter(x=>x[1]===1).length)],["charges",D.part_a.charges])}
 else{items.push(["router requests",num(R.requests)],["cache hit rate",R.requests?Math.round(100*R.cache_hits/R.requests)+"%":"-"],["solver runs",num(R.solver_runs)],["router errors",(R.errors?"<span class='bad'>":"")+num(R.errors)+(R.errors?"</span>":"")],["'no route' answers",num(R.no_route)],["edge calls (total)",num(R.edge_calls)],["max calls/route",num(R.max_calls)+" / "+num(D.router_budget)],["schedule() time",(D.schedule_secs||0).toFixed(1)+" s"],["what-if simulations",num(D.what_ifs)],["replan() calls",(D.replans||[]).length],["max replan time",(D.replans||[]).length?Math.max(...D.replans.map(x=>x.secs)).toFixed(2)+" s":"-"],["charger queue wait",num(D.result.queue_wait)+" s"]);
  if(D.risk){let tp=0,fp=0,fn=0,tn=0;for(const o of D.orders){const p=D.risk[o.id];if(p==null)continue;const fl=p>=D.threshold,late=!o.done||o.done>o.dl;if(fl&&late)tp++;else if(fl)fp++;else if(late)fn++;else tn++}
   items.push(["model: flagged & late (TP)",tp],["flagged, on time (FP)",fp],["missed late (FN)","<span class='"+(fn?"bad":"good")+"'>"+fn+"</span>"],["cost 5·FN+FP",5*fn+fp])}}
 $("ai").innerHTML=items.map(i=>"<div class='kv'><span>"+i[0]+"</span><span>"+i[1]+"</span></div>").join("");
 const sel=$("series");const names=Object.keys(D.series||{});
 if(!names.length){sel.style.display="none";$("series_note").innerHTML=D.part_a?"":"Tip: call <code>ctx.log.point(\"best cost\", i, cost)</code> in your search to see it here.";$("chart").style.display="none"}
 else{sel.innerHTML=names.map(n=>"<option>"+n+"</option>").join("");sel.onchange=chart;chart()}}
function chart(){const cc=$("chart"),g=cc.getContext("2d");const w=cc.parentElement.clientWidth-24;cc.width=w*dpr;cc.height=150*dpr;cc.style.width=w+"px";cc.style.height="150px";g.setTransform(dpr,0,0,dpr,0,0);
 const name=$("series").value;const pts=D.series[name]||[];g.clearRect(0,0,w,150);if(!pts.length)return;
 let x0=1e18,x1=-1e18,y0=1e18,y1=-1e18;for(const p of pts){x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0]);y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1])}if(y1===y0){y1+=1;y0-=1}if(x1===x0)x1+=1;
 const L=48,B=18,sx=x=>L+(w-L-6)*(x-x0)/(x1-x0),sy=y=>6+(150-B-12)*(1-(y-y0)/(y1-y0));
 g.strokeStyle="#2a3550";g.lineWidth=1;for(let i=0;i<=3;i++){const yy=6+(150-B-12)*i/3;g.beginPath();g.moveTo(L,yy);g.lineTo(w-6,yy);g.stroke();g.fillStyle="#8b97b0";g.font="10px system-ui";g.textAlign="right";g.fillText(num(y1-(y1-y0)*i/3),L-4,yy+3)}
 g.textAlign="left";g.fillText(num(x0),L,148);g.textAlign="right";g.fillText(num(x1),w-6,148);
 g.strokeStyle="#5aa9ff";g.lineWidth=1.6;g.beginPath();pts.forEach((p,i)=>{i?g.lineTo(sx(p[0]),sy(p[1])):g.moveTo(sx(p[0]),sy(p[1]))});g.stroke();
 const n=(D.notes||[]).slice(-2).join(" · ");$("series_note").textContent=n.length>90?n.slice(0,90)+"…":n}
// ---------- controls
function setT(t){T=Math.max(0,Math.min(END,t));$("scrub").value=Math.round(1000*T/END);draw();sidePanel()}
$("play").onclick=()=>{playing=!playing;$("play").textContent=playing?"Pause":"Play";if(playing&&T>=END)setT(0);last=null;requestAnimationFrame(tick)};
$("restart").onclick=()=>{setT(0)};
$("scrub").oninput=e=>{setT(END*e.target.value/1000)};
function tick(ts){if(!playing)return;if(last!=null){setT(T+(ts-last)/1000*Number($("speed").value));if(T>=END){playing=false;$("play").textContent="Play"}}last=ts;requestAnimationFrame(tick)}
let showSearch=!!(D.part_a&&D.part_a.error),searchFrac=1;
if(D.search){const b=document.createElement("button");b.textContent=showSearch?"Hide search":"Show search";b.onclick=()=>{showSearch=!showSearch;b.textContent=showSearch?"Hide search":"Show search";if(showSearch){searchFrac=0;const st=performance.now();const an=()=>{searchFrac=Math.min(1,(performance.now()-st)/4000);draw();if(searchFrac<1&&showSearch)requestAnimationFrame(an)};an()}else draw()};$("controls").insertBefore(b,$("controls").children[2])}
// tooltip
cv.addEventListener("mousemove",ev=>{const r=cv.getBoundingClientRect();const mx=ev.clientX-r.left,my=ev.clientY-r.top;let best=-1,bd=12;
 for(let i=0;i<P.length;i++){const d=Math.hypot(X(P[i][0])-mx,Y(P[i][1])-my);if(d<bd){bd=d;best=i}}
 const tip=$("tip");if(best<0){tip.style.display="none";return}
 let h="<b>building "+best+"</b>"+(chargers.has(best)?" ⚡ charger":"");
 for(const o of D.orders){if(o.p===best&&T>=o.known)h+="<br>pickup of #"+o.id+(o.w>1?" (priority)":"")+" · release "+fmt(o.rel)+" · deadline "+fmt(o.dl);if(o.d===best&&T>=o.known)h+="<br>dropoff of #"+o.id+" · deadline "+fmt(o.dl)}
 tip.innerHTML=h;tip.style.display="block";tip.style.left=Math.min(mx+14,W-270)+"px";tip.style.top=(my+10)+"px"});
cv.addEventListener("mouseleave",()=>{$("tip").style.display="none"});
window.addEventListener("resize",resize);
if(D.part_a){$("log").parentElement.style.display="none"}
aiPanel();resize();setT(0);
if((D.warnings||[]).length){const lg=$("log");}
</script></body></html>
"""
