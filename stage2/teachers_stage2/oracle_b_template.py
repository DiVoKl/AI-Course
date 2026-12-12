"""
oracle_b_template.py - your reference solver ("oracle") for TINY days, used to test your scheduler.

Write a SIMPLE, SLOW, obviously-correct search: try EVERY way to split the orders between the robots and
EVERY order in which each robot does its orders, and return the smallest cost.
For charging, use one fixed simple rule (for example the baseline's try_order). Say in your test log what
your oracle assumes: if your scheduler beats your oracle, either the oracle has a bug, or your scheduler uses
something the oracle does not try (e.g. smarter charging) - explain which.

oracle(day, ctx) must return the minimal cost (a number). Use ctx.simulate(plan) to get the cost of a plan.
Tiny days have 2 robots and 5 orders, so there are only 6!/1! = 720 ways (split + order) - easy to try all.

Used by:  py grader_b.py team07_b.py --tiny --seeds 1 2 3 4 5 --oracle my_oracle_b.py
"""
import itertools


def oracle(day, ctx):
    raise NotImplementedError("try all splits and orders here, return the best ctx.simulate(plan).cost")
