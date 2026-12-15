"""B5 estimate: charging time spent on battery that is never used (measurement only)."""
import os, sys, json
S2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path[:0] = [os.path.join(S2, "teachers_stage2")]
os.chdir(os.path.join(S2, "teachers_stage2"))
import grader_b, fleet
team = os.path.join(S2, "our_stage2", "team09_b.py"); router = os.path.join(S2, "our_stage2", "team09.py")
tot = {"charge_s": 0, "unused_s": 0, "drive_s": 0, "stops": 0, "work": 0, "cost": 0}
for size, seed, mode in [(sys.argv[1], int(s), m) for s in sys.argv[2:] for m in ("static", "dynamic")]:
    day = fleet.make_day(seed, size, mode)
    r = grader_b.run_once(team, router, seed, size, mode, None, seed * 1000, len(day.events))
    tc = day.data.tc
    ch = un = dr = stops = 0
    for rid, segs in r["segs"].items():
        segs = sorted(segs, key=lambda s: s[0])
        kinds = [s[2] for s in segs]
        for i, s in enumerate(segs):
            if s[2] == "charge":
                ch += s[1] - s[0]
                if i == 0 or segs[i - 1][2] != "charge":
                    stops += 1
            elif s[2] == "drive":
                dr += s[1] - s[0]
        last = segs[-1] if segs else None
        endbat = last[6] if last else 0
        un += endbat * tc          # battery left at the end of the day = charging that was never needed (upper bound)
    tot["charge_s"] += ch; tot["unused_s"] += un; tot["drive_s"] += dr; tot["stops"] += stops; tot["work"] += r["work"]; tot["cost"] += r["cost"]
    print("%s %d %-7s cost %8.0f | charging %5.0f s in %2d stops | driving %5.0f s | battery left at end x charge time = %5.0f s" % (size, seed, mode, r["cost"], ch, stops, dr, un))
print("TOTAL charging %.0f s, of which left unused at day end %.0f s (%.0f%%); work %.0f s; 0.05 x unused = %.0f cost" % (
    tot["charge_s"], tot["unused_s"], 100 * tot["unused_s"] / max(1, tot["charge_s"]), tot["work"], 0.05 * tot["unused_s"]))
