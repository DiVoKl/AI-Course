"""Why was a day lost?  python watch/explain.py SEED MODE   (MODE = static or dynamic). Our run against the baseline, order by order."""
import json, os, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s, m = int(sys.argv[1]), sys.argv[2] + "@hidden"
c = sqlite3.connect("file:%s?mode=ro" % os.path.join(ROOT, "DNBRES", "results.db").replace("\\", "/"), uri=True); c.row_factory = sqlite3.Row
r = c.execute("SELECT * FROM runs WHERE seed=? AND mode=? AND repeat=0 AND rng=0", (s, m)).fetchone()
b = json.loads(sqlite3.connect(os.path.join(HERE, "watch.db")).execute("SELECT base_json FROM cmp WHERE seed=? AND mode=?", (s, m)).fetchone()[0])
for k in ("cost", "lateness", "work", "queue", "late_orders", "late_known_at_start", "late_arrived_later", "late_normal", "late_priority", "sched", "max_replan"):
    print("%-20s ours %10.1f  baseline %10.1f  diff %+10.1f" % (k, r[k] or 0, b[k] or 0, (r[k] or 0) - (b[k] or 0)))
print("missed", r["missed"], b["missed"], "stranded", r["stranded"], b["stranded"])
print("events other than new orders:", [(e["time"], e["kind"], e.get("robot"), e.get("until")) for e in b["events"] if e["kind"] != "new_orders"])
bo = {o[0]: o for o in b["orders"]}
rows = [(o["lateness"] - (bo[o["order_id"]][6] or 0), o) for o in c.execute("SELECT * FROM orders WHERE run_id=?", (r["run_id"],)) if o["lateness"] is not None]
print("orders with the biggest difference in weighted lateness (ours - baseline):")
for d, o in sorted(rows, key=lambda x: -abs(x[0]))[:12]:
    q = bo[o["order_id"]]; print("  order %2d w%d known %5d release %5d deadline %5d | delivered ours %6s (robot %s) baseline %6s (robot %s) | diff %+8.0f" % (o["order_id"], o["weight"], o["known_at"], o["release"], o["deadline"], o["delivered"], o["robot"], q[5], q[7], d))
print("all orders by our robot: robot, order, weight, known, release, deadline, delivered, lateness | baseline robot, delivered, lateness")
for o in c.execute("SELECT robot,order_id,weight,known_at,release,deadline,delivered,lateness FROM orders WHERE run_id=? ORDER BY robot,delivered", (r["run_id"],)):
    q = bo[o["order_id"]]; print(" ", tuple(o), "|", q[7], q[5], q[6])
