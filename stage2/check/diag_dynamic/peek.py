import sys, os
T = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "teachers_stage2"))
sys.path.insert(0, T); os.chdir(T)
import grader_b, fleet
O = os.path.abspath(os.path.join(T, "..", "our_stage2"))
r = grader_b.run_once(os.path.join(T, "baseline_b.py"), os.path.join(O, "team09.py"), 8082, "public", "dynamic", None, 0, 20)
for k in ("late", "delivered", "missed", "lateness", "replans", "notes"):
    print(k, "=>", str(r.get(k))[:400])
lg = r["logs"]; k0 = list(lg)[0]; print("log keys", list(lg)); print(lg[k0][:15])
d = fleet.make_day(8082, "public", "dynamic"); print(d.events); print(d.orders[:3]); print([o.known_at for o in d.orders])
