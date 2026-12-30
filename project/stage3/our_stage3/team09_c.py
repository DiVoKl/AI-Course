"""
team09_c.py - team 9, part C: will this order be late?

THE MODEL      Naive Bayes on the features of the order plus a few of our own (order_features). Our own features come from
               two things that train() learns from the history:
                 - how much slower than the map the robots drive, by time of day, zone and rain (learn_slowness)
                 - which buildings have more late orders than the average (learn_buildings)
               The scores of Naive Bayes are too extreme, so they are turned into honest probabilities on days that the
               model did not see (split_by_day). This does not change which order is riskier than which.
THE THRESHOLD  chosen with choose_threshold on probabilities of unseen days, for a recall of TARGET_RECALL and not 80%:
               the recall on new days moves by several points (tools/choose_final.py, tools/set_threshold.py).
THE SCHEDULER  the part B baseline. A risky order is handled as if its deadline were earlier (greedy_with_risk).
"""
import math

import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler

import baseline_b as base

PART_A_FILE = "team09.py"
TARGET_RECALL = 0.90                # recall we ask for on our own unseen days; the requirement on the hidden days is 0.80
THRESHOLD = 0.069                   # from tools/set_threshold.py: the median choice over 12 splits of the 50 days

SERVICE = 30                        # seconds for a pickup or a dropoff, on the map
HALF_HOUR = 1800
SLOTS = 10                          # half-hour slots of the day; later times use the last one
ZONES = 6
MIN_TRIP = 60                       # shorter map trips would give wild slowness ratios
MAX_SLOWNESS = 5.0
BUILDING_PRIOR = 15                 # a building needs about this many orders before we believe its own late rate
FOLDS = 5


# ---------------------------------------------------------------------------------------------------- validation tools
def split_by_day(rows, k):
    """k lists of row indexes. All orders of one day are in the same list; the lists differ by at most one day."""
    days = sorted({row["day"] for row in rows})
    # a fixed shuffle without a library: multiply by a large prime and sort by the remainder
    days.sort(key=lambda day: (int(day) * 7919 % 104729 % 101, day))
    fold_of_day = {day: position % k for position, day in enumerate(days)}      # deal the days out like cards
    folds = [[] for _ in range(k)]
    for index, row in enumerate(rows):
        folds[fold_of_day[row["day"]]].append(index)
    return folds


def choose_threshold(probs, labels, min_recall=0.8):
    """The threshold with the lowest cost 5*FN + FP among those with recall >= min_recall (flag when prob >= threshold)."""
    late_total = sum(labels)
    pairs = sorted(zip(probs, labels), reverse=True)            # highest risk first
    best_cost, best_threshold = None, min(probs)
    caught = false_alarms = 0
    for i, (prob, late) in enumerate(pairs):
        if late:
            caught += 1
        else:
            false_alarms += 1
        if i + 1 < len(pairs) and pairs[i + 1][0] == prob:
            continue                                            # equal probabilities are flagged together
        recall = caught / late_total if late_total else 1.0
        cost = 5 * (late_total - caught) + false_alarms
        if recall >= min_recall and (best_cost is None or cost < best_cost):
            best_cost, best_threshold = cost, prob
    return best_threshold


# ------------------------------------------------------------------------------------------- what we learn about delays
def _slowness_inputs(row, pickup_time):
    """Inputs of the slowness model: rain, half hour of the day, zones, and zone x rain."""
    x = [0.0] * (1 + SLOTS + 3 * ZONES)
    x[0] = row["rain"]
    x[1 + min(int(pickup_time // HALF_HOUR), SLOTS - 1)] = 1.0
    x[1 + SLOTS + int(row["pickup_zone"])] = 1.0
    x[1 + SLOTS + ZONES + int(row["dropoff_zone"])] = 1.0
    x[1 + SLOTS + 2 * ZONES + int(row["pickup_zone"])] = row["rain"]
    return x


def learn_slowness(rows):
    """Real trip time / map trip time. Uses outcome columns, which is allowed here: only train() sees them."""
    X = [_slowness_inputs(r, r["picked_s"]) for r in rows]
    y = [min(MAX_SLOWNESS, r["actual_trip_s"] / max(MIN_TRIP, r["map_trip_s"])) for r in rows]
    return Ridge(alpha=10).fit(X, y)


def learn_buildings(rows, column):
    """For every building: how much its late rate is above the average, pulled towards 0 when it has few orders."""
    average = sum(r["late"] for r in rows) / len(rows)
    extra = {}
    for r in rows:
        extra.setdefault(r[column], []).append(r["late"] - average)
    return {b: sum(v) / (len(v) + BUILDING_PRIOR) for b, v in extra.items()}


# ----------------------------------------------------------------------------------------------------------- the features
def order_features(row, slowness, pickup_extra, dropoff_extra):
    """The numbers the model sees for one order. Uses only the FEATURES columns."""
    known, release, rain, trip = row["known_s"], row["release_s"], row["rain"], row["map_trip_s"]
    deadline = release + row["slack_s"]
    planned_pickup = row["plan_delivery_s"] - trip - 2 * SERVICE
    duration = row["plan_delivery_s"] - known                   # from now until the planned delivery
    left = deadline - known                                     # from now until the deadline
    wait = max(0, planned_pickup - max(known, release))         # other orders go first
    slow = float(slowness.predict([_slowness_inputs(row, max(known, planned_pickup))])[0])
    numbers = [
        row["weight"], rain, known, release, row["slack_s"], row["dist_m"], trip,
        row["n_pending"], row["n_free_robots"], row["nearest_robot_s"],
        row["est_slack_s"], row["plan_delivery_s"], row["plan_slack_s"],
        left, left - 1.7 * duration, wait, wait * rain, rain * row["plan_slack_s"], rain * row["n_pending"],
        planned_pickup, float(known == 0), row["n_pending"] * trip, deadline,
        slow, left - slow * duration, slow * trip,              # the same plan at the speed of a real day
        pickup_extra.get(row["pickup_building"], 0.0), dropoff_extra.get(row["dropoff_building"], 0.0),
    ]
    # a zone number is a name, not an amount: one yes/no column per zone
    numbers += [float(row["pickup_zone"] == z) for z in range(ZONES)]
    numbers += [float(row["dropoff_zone"] == z) for z in range(ZONES)]
    return numbers


# -------------------------------------------------------------------------------------------------------------- the model
def _fit(rows):
    """Learn the delays and fit Naive Bayes on these rows."""
    learned = (learn_slowness(rows), learn_buildings(rows, "pickup_building"), learn_buildings(rows, "dropoff_building"))
    X = np.array([order_features(r, *learned) for r in rows], dtype=float)
    scaler = StandardScaler().fit(X)
    bayes = GaussianNB().fit(scaler.transform(X), [int(r["late"]) for r in rows])
    return {"learned": learned, "scaler": scaler, "bayes": bayes}


def _score(part, row):
    """Naive Bayes' score for "late" (log odds): higher = riskier."""
    x = part["scaler"].transform([order_features(row, *part["learned"])])
    log_p = part["bayes"].predict_joint_log_proba(x)[0]
    return float(log_p[1] - log_p[0])


def _squash(score):
    """Brings extreme scores closer together, so that a few wild ones do not decide the calibration."""
    return math.copysign(math.log1p(abs(score)), score)


def train(rows):
    """The model for these history rows: Naive Bayes on all of them, and the calibration from unseen days."""
    scores = [0.0] * len(rows)
    for fold in split_by_day(rows, FOLDS):
        hidden = set(fold)
        part = _fit([r for i, r in enumerate(rows) if i not in hidden])
        for i in fold:
            scores[i] = _squash(_score(part, rows[i]))
    calibration = LogisticRegression().fit([[s] for s in scores], [int(r["late"]) for r in rows])
    model = _fit(rows)
    model["slope"], model["shift"] = float(calibration.coef_[0][0]), float(calibration.intercept_[0])
    return model


def predict_proba(model, row):
    """Probability (0..1) that this order will be late. Uses only the FEATURES columns of row."""
    z = model["slope"] * _squash(_score(model, row)) + model["shift"]
    return 1.0 / (1.0 + math.exp(-max(-50.0, min(50.0, z))))


# ------------------------------------------------------------------------------------------------------------ drift check
def monitor(model, rows):
    """Not written yet: due with the final submission on 10.01."""
    return {"alarm": False, "why": "no check yet (%d rows)" % len(rows)}


# ---------------------------------------------------------------------------------------------------------- the scheduler
# Measured on 37 other campuses and 48 extra days of ours (measurements/system_*.txt). Planning risky orders first made other
# orders late, so it is off; asking for their delivery earlier gave fewer late orders. 2000 is the middle of what we tried.
ORDER_SHIFT = 0                     # seconds x risk: how much earlier a risky order gets its turn to be planned
SCORE_SHIFT = 2000                  # seconds x risk: how much earlier it should be delivered when a robot is chosen for it


def greedy_with_risk(ctx, day, robots_now, orders):
    """The part B greedy, where a risky order counts as due earlier. Without the model (risk None): the plain baseline."""
    risk = {o.id: ctx.risk(o.id) or 0.0 for o in orders}
    plan = {rid: [] for rid in robots_now}
    now = dict(robots_now)
    for o in sorted(orders, key=lambda o: o.deadline - ORDER_SHIFT * risk[o.id]):
        best = None
        for rid in now:
            option = base.try_order(ctx, day, now[rid], o)
            if option is None:
                continue
            tasks, after, delivered, work = option
            due = o.deadline - SCORE_SHIFT * risk[o.id]
            score = o.weight * max(0, delivered - due) + day.alpha * work
            if best is None or score < best[0]:
                best = (score, rid, tasks, after)
        if best is not None:
            _, rid, tasks, after = best
            plan[rid] += tasks
            now[rid] = after
    return plan


def schedule(day, ctx):
    robots_now = {r.id: (r.start, r.battery, 0) for r in day.robots}
    return greedy_with_risk(ctx, day, robots_now, base.known_orders(day))


def replan(state, event, ctx):
    robots_now = {r.id: (r.free_building, r.free_battery, r.free_at) for r in state.robots
                  if not r.stranded and r.free_at is not None}
    return greedy_with_risk(ctx, ctx.day, robots_now, [state.orders[oid] for oid in state.pending])
