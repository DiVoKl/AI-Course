"""Separate diagnostic. Inspect the reserve after Team 09 plans for the selected order.
Use seed 7173 or 7337 in dynamic mode with the same settings as the official run.
No course or peer source is edited. Results for grading come from the original files.
"""
import team09_b as peer

PART_A_FILE = "team09.py"
CONTRACT = peer.CONTRACT


schedule = peer.schedule


def replan(state, event, ctx):
    plan = peer.replan(state, event, ctx)
    target = {7173: 17, 7337: 15}[ctx.day.seed]
    if target not in event.get("orders", []):
        return plan
    order = state.orders[target]
    day = ctx.day
    print("Event", event, "plan returned", plan)
    dest = order.dropoff
    cap = ctx.campus.capacity
    assert cap == 40
    route = ctx.router.route
    ev = peer.Evaluator(ctx, day)
    print("Reserve required:", ev.reserve(dest))
    print("Charger | battery left at destination from full | energy to charger from full")
    for c in sorted(ctx.campus.chargers):
        inbound, outbound = route(c, dest, cap), route(dest, c, cap)
        print(c, inbound.end_battery if inbound else None, outbound.energy if outbound else None)
    minimum, station = next((b, c) for b in range(cap+1)
                            for c in sorted(ev.chargers)
                            if route(dest, c, b) and not any(a[0] == "charge" for a in route(dest, c, b).plan))
    print("Exit from", dest, "to", station)
    for b in [cap, 19 if target == 17 else 16, minimum]:
        leg = route(dest, station, b)
        print("Starting battery", b, "time", leg.time, "energy", leg.energy,
              "end battery", leg.end_battery, "actions", leg.plan)
    print("Minimum battery to reach any station:",
          next(b for b in range(cap+1) if any(route(dest, c, b) for c in ev.chargers)))
    print("Maximum arrival battery on direct leg from pickup:",
          max(l.end_battery for b in range(cap+1) for l in [route(order.pickup,dest,b)] if l))
    print("Maximum number of accepted options at pickup:",
          max(len(ev._options(order.pickup,b,order)) for b in range(cap+1)))
    return plan
