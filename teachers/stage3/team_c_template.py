"""
team_c_template.py - START HERE for part C.  Copy it:   copy team_c_template.py team07_c.py

This file ALREADY WORKS: a simple rule instead of a real model, and the part B baseline scheduler with one
simple use of the risk. Run it, watch it, then replace the parts marked TODO with your own work.
    py grader_c.py team07_c.py --show

You submit these in this file:
  PART_A_FILE                 your part A router (in the same folder), as in part B
  THRESHOLD                   an order is "flagged" when predict_proba(...) >= THRESHOLD
                              (requirement on the hidden days: recall >= 80%)
  split_by_day                YOUR validation split: k folds, all orders of one day in the same fold
  choose_threshold            YOUR threshold choice: lowest 5*FN + FP with recall >= min_recall
                              (the grader tests both functions - see the document)
  train / predict_proba       your model (any model - scikit-learn is fine; see the document)
  monitor                     your drift check
  schedule / replan           your scheduler, which may ask ctx.risk(order_id)

THE GRADER CALLS train() ITSELF, on the history it gives you, with a time limit. Model files you saved
yourselves are not used. So everything your model knows must come from train(rows).

A row is a dict with the columns of features_c.FEATURES (all known when the order arrives).
History rows have more columns (what happened later: picked_s, delivered_s, actual_trip_s, lateness_s, late).
The grader gives predict_proba ONLY the FEATURES columns.
"""
import math
import baseline_b as base              # the part B baseline scheduler (do not edit baseline_b.py)
from features_c import FEATURES

PART_A_FILE = "team00.py"             # <-- your part A file
THRESHOLD = 0.5


# ---------------------------------------------------------------------------------- your validation tools
def split_by_day(rows, k):
    """rows: history rows (each has a "day" column). Return k lists of row INDEXES (0..len(rows)-1), so that:
    every index is in exactly one list, all orders of one day are in the same list, and the k lists hold
    (almost) the same number of days.
    TODO: this version splits by single orders, at random - the grader will tell you what is wrong with it."""
    import random
    idx = list(range(len(rows)))
    random.Random(0).shuffle(idx)
    return [idx[f::k] for f in range(k)]


def choose_threshold(probs, labels, min_recall=0.8):
    """probs: predicted probabilities, labels: 0/1 (1 = late), same length.
    Return the threshold (an order is flagged when prob >= threshold) with the LOWEST cost 5*FN + FP among
    the thresholds whose recall is >= min_recall.
    TODO: this version ignores the data."""
    return 0.5


# ---------------------------------------------------------------------------------- the model
def train(rows):
    """rows: list of history rows (dicts). Returns your model (any Python object).
    TODO: replace this rule with a real model (scikit-learn is fine)."""
    return {"scale": 600.0}


def predict_proba(model, row):
    """Probability that this order will be late (0..1). row has only the FEATURES columns.
    The rule: the less slack in the greedy map plan, the higher the risk."""
    z = -row["plan_slack_s"] / model["scale"]
    return 1.0 / (1.0 + math.exp(-max(-50.0, min(50.0, z))))


def monitor(model, rows):
    """rows: the feature rows of a new period (no labels). Return {"alarm": True/False, "why": "..."}.
    TODO: a real drift check (see lecture 11). This one only checks that rows exist."""
    return {"alarm": False, "why": "no check yet (%d rows)" % len(rows)}


# ---------------------------------------------------------------------------------- the scheduler
RISK_SHIFT = 1200      # seconds: a risky order is handled as if its deadline were this much earlier


def greedy_with_risk(ctx, day, robots_now, orders):
    """The part B greedy, with one change: orders are taken in the order of (deadline - RISK_SHIFT x risk).
    ctx.risk(order_id) is None when the grader runs WITHOUT the model - then it is the plain baseline."""
    def key(o):
        p = ctx.risk(o.id)
        return o.deadline - (RISK_SHIFT * p if p is not None else 0)
    plan = {rid: [] for rid in robots_now}
    now = dict(robots_now)
    for o in sorted(orders, key=key):
        best = None
        for rid in now:
            r = base.try_order(ctx, day, now[rid], o)
            if r is None:
                continue
            tasks, after, t_drop, work = r
            score = o.weight * max(0, t_drop - o.deadline) + day.alpha * work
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
