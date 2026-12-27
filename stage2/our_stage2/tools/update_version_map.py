#!/usr/bin/env python3
"""update_version_map.py OLD.pdf NEW.pdf - adds everything since 27.12 to the version map of 19.12 (its source is not in the project).
After a decision about a D plan: change its row in D_PLANS and run the script again.
Needs reportlab and pypdf. Get the old map with: git show fa6971e:docs/VERSION_MAP.pdf > old.pdf"""
import io, math, sys
from pypdf import PdfReader, PdfWriter, Transformation, PageObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as H, white

pdfmetrics.registerFont(TTFont("R", "C:/Windows/Fonts/segoeui.ttf")); pdfmetrics.registerFont(TTFont("B", "C:/Windows/Fonts/segoeuib.ttf"))
W, H0, EXTRA = 1191.12, 841.92, 905
TOP = H0 + EXTRA
RED, BLUE, TEST = ("#FCE0DF", "#C5221F", "x"), ("#DAE9FC", "#1A5CD0", "v"), ("#EFE4FB", "#7B3FC4", "o")

# code, title, what it does, result or reason, state: TEST = still open, RED = rejected, BLUE = in the current version
D_PLANS = [
    ("d1", "pool of 24 plans", "simulates many good plans at the end", "static public -1.5%, but hidden static +7%", RED),
    ("d2", "better C2", "3 reshuffled lists as extra starts", "public +1.4%, hidden +4.1%, 5 lost days", RED),
    ("d3", "better B15", "responder: 4+ robots, 10 min limit", "hidden +17%; never active on public days", RED),
    ("d4", "regret start", "first the order that loses most by waiting", "public +0.2%, hidden +4.9%, 4 lost days", RED),
    ("d5", "more restarts", "searches until the time is used", "stopped early: only 33 days run, no clear gain", RED),
    ("d6", "low-energy routes", "own router: battery costs time", "replaced by router2 (public +0.5%, team10 -4.7%)", RED),
    ("d7", "better B16", "safe charging as an extra option", "public +1.0%, hidden +10%, 4 lost days", RED),
    ("d8", "better A2", "spare time for priority orders only", "public +2.0%, hidden +4.8%, 6 lost days", RED),
    ("d9", "better B14", "ruin and recreate when stuck", "public -0.7%, hidden -1.1%: no real gain, 4 lost days", RED),
    ("d10", "both reserves", "low reserve as an extra option", "router2: public +0.6%, hidden static +7%", RED),
    ("d11", "d10 + 2 searches", "also searches with the low reserve", "replaced by d11v2: hidden static +9%", RED),
    ("d12", "helper robot", "d3, but takes one easy known order", "hidden +7.1%: better than d3, not than current", RED),
    ("d7v2", "d7 with a 5% rule", "safe charging only if clearly cheaper", "no test: d7 gave no real gain, hidden +10%", RED),
    ("d13", "B16 on some maps", "safe charging where chargers are far", "public -0.4%, hidden +12%, team10 +21%", RED),
    ("d1v2", "d1, static days only", "the pool where the simulator is exact", "replaced by d1v3, which failed too", RED),
    ("d10v2", "d10 with a 5% rule", "low reserve only if clearly cheaper", "no test: static days the same as d10 (+7%)", RED),
    ("d11v2", "d11 with a 5% rule", "one low-reserve search, dynamic only", "30 unseen hidden days +2.3%, 1 lost day", RED),
    ("d15", "safest near-equal plan", "within 2%: robots ready again first", "public +1.3%, hidden +6.2%, 6 lost days", RED),
    ("d16", "short next task", "price for busy robots: only the next task", "public -2.5%, hidden +12%, 5 lost days", RED),
    ("d17", "fast first", "small price while an order waits, next 3", "gain not repeated: hidden -2.5% (6 runs)", RED),
    ("d17v2", "fast first, stronger", "the same with a 3x higher price", "public -1.6%, hidden +6.0%, 7 lost days", RED),
    ("d17v3", "fast first, not if overloaded", "off when over half the orders would be late", "almost the same as d17: the switch rarely acts", RED),
    ("d17v4", "fast first, protected", "extra price in the last 10 minutes", "replaced by d17v6: same, but safe with 2 robots", RED),
    ("d17v5", "fast first, big fleets", "d17 only with 4 or more robots", "no gain on unseen hidden days (+0.7%)", RED),
    ("d1v3", "d1v2, only with spare time", "no extra work on days short of time", "100 static days +0.2%, hidden static +2.5%", RED),
    ("d17v6", "FINAL VERSION (27.12)", "d17v4 with 3+ robots, on fix + router2", "public -5% (200 days), unseen hidden -1.7%", BLUE),
    ("d11v2d17v6", "both together", "low reserve + fast first", "-4.0% in total: no better than d17v6 alone", RED),
    ("router2", "second router", "low energy: small battery or near chargers", "in current: public +0.3% (200 days), team10 -4.7%", BLUE),
]

buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, TOP))
Y = lambda y: TOP - y                                   # y is measured from the top, as on the old page

def box(x, y, w, h, title, lines, style, thick=1.2):
    fill, edge, mark = style
    c.setFillColor(H(fill)); c.setStrokeColor(H(edge)); c.setLineWidth(thick); c.roundRect(x, Y(y + h), w, h, 4, fill=1, stroke=1)
    c.setFillColor(H("#202124")); c.setFont("B", 9.6); c.drawString(x + 7, Y(y + 12.5), title)
    c.setFont("R", 8.2); c.setFillColor(H("#3C4043"))
    for i, t in enumerate(lines):
        assert pdfmetrics.stringWidth(t, "R", 8.2) < w - 10, t
        c.drawString(x + 7, Y(y + 23.5 + 10 * i), t)
    assert pdfmetrics.stringWidth(title, "B", 9.6) < w - 26, title
    mx, my = x + w - 11, Y(y + 9.5); c.setStrokeColor(H(edge)); c.setLineWidth(1.3)
    if mark == "x": c.line(mx - 3.5, my - 3.5, mx + 3.5, my + 3.5); c.line(mx - 3.5, my + 3.5, mx + 3.5, my - 3.5)
    elif mark == "o": c.circle(mx, my, 3.6, fill=0, stroke=1); c.line(mx, my, mx, my + 2.4); c.line(mx, my, mx + 1.8, my)
    else: c.line(mx - 4, my, mx - 1, my - 3.5); c.line(mx - 1, my - 3.5, mx + 4, my + 4)

def arrow(x1, y1, x2, y2, color="#8A8D91", lw=0.9):
    c.setStrokeColor(H(color)); c.setFillColor(H(color)); c.setLineWidth(lw); m = (x1 + x2) / 2; s = 6 if lw < 2 else 9
    c.bezier(x1, Y(y1), m, Y(y1), m, Y(y2), x2 - s, Y(y2))
    p = c.beginPath(); p.moveTo(x2, Y(y2)); p.lineTo(x2 - s, Y(y2) + s / 2.6); p.lineTo(x2 - s, Y(y2) - s / 2.6); p.close(); c.drawPath(p, fill=1, stroke=0)

# old page: B15 is tested now; the footer moves down
c.setFillColor(white); c.setStrokeColor(white)
c.rect(935, Y(645.5), 47, 5.5, fill=1, stroke=0); c.rect(0, Y(H0), W, 38, fill=1, stroke=0); c.rect(981, Y(666), 197, 46, fill=1, stroke=0)
arrow(932, 643, 985, 643)
box(985.6, 622.8, 188, 41.4, 'B15: "responder" robot (27.12)', ["public days +6.7%, worse days 3 to 7", "hidden size +4.5% (10 days x 2, only noise)"], RED)

# gray boxes of the old map: decided without a test
for x, y, title, lines in ((268, 736.6, 'B5 + B8 + B4 on "base" (16.12)', ["unneeded: base, B12 and B12 + B6", "cost the same, within 0.6%"]),
                           (507.7, 736.6, "B5 + B8 + B4 on B12 (16.12)", ["unneeded: base, B12 and B12 + B6", "cost the same, within 0.6%"]),
                           (986, 690, "Other B4 settings (16.12)", ["unneeded: the gain would be smaller", "than the noise, so nobody could see it"])):
    c.setFillColor(white); c.rect(x - 1, Y(y + 42.5), 190, 43.5, fill=1, stroke=0); box(x, y, 187.6, 41.4, title, lines, RED)
c.setFillColor(white); c.rect(1046, Y(43), 120, 22, fill=1, stroke=0)                  # legend: gray is not used any more
c.setFillColor(H(TEST[0])); c.setStrokeColor(H(TEST[1])); c.setLineWidth(1.2); c.roundRect(1053, Y(39.5), 19, 15, 3, fill=1, stroke=1)
c.circle(1062.5, Y(32), 3.6, fill=0, stroke=1); c.line(1062.5, Y(32), 1062.5, Y(32) + 2.4); c.line(1062.5, Y(32), 1064.3, Y(32))
c.setFillColor(H("#202124")); c.setFont("R", 10.4); c.drawString(1077, Y(35.6), "Still open")
c.setFillColor(white); c.rect(746.5, Y(667), 189, 45, fill=1, stroke=0)               # the version of 16.12 is not the current one any more
box(748, 624, 185.6, 41, "SUBMITTED VERSION (16.12)", ["B12 + B6 + B5 + B8 + B4, promise 90%", "static -5.6%, dynamic +0.5%, worse 7 to 3"], BLUE, 2.4)

# new section
y0 = 812
c.setFont("B", 10.5); c.setFillColor(H("#5F6368")); c.drawString(29, Y(y0 + 3.5), "27 December"); c.setStrokeColor(H("#DADCE0")); c.setLineWidth(1); c.line(110, Y(y0), 1159, Y(y0))
a, b = y0 + 18, y0 + 76; h = 42
box(29, (a + b) / 2, 200, h, "SUBMITTED VERSION (16.12)", ["from the map above", "missed an order on 2 days of team 10"], BLUE, 2.4)
box(283, a, 232, h, "Submitted + reserve fix + router2", ["fix: real minimum battery for blocked orders;", "router2: low-energy routes on some maps"], BLUE, 2.4)
box(283, b, 232, h, "Minimum reserve for all orders", ["also delivers both orders,", "but +1.8% over 159 days"], RED)
box(569, a, 250, h, "C1: reshuffle by work time + responder", ["the responder holds only one order, no search", "public +112%, hidden +141%, worse days 3 to 42"], RED)
box(569, b, 250, h, "C2: reshuffle by work time, all robots", ["no responder, no search", "public +76%, hidden +137%, worse days 3 to 32"], RED)
box(873, a, 286, h, "B15 + C1", ["C1's plan as an extra start of B15's search", "public +41%, hidden +36%, worse days 3 to 18; wins day 8036"], RED)
box(873, b, 286, h, "B15 + C2", ["C2's plan as an extra start of B15's search", "public +6.2%, hidden +9.6% (noise), worse days 3 to 7"], RED)
mid = (a + b) / 2 + h / 2
arrow(229, mid, 283, a + h / 2, "#1A5CD0", 2.4); arrow(229, mid, 283, b + h / 2)
arrow(515, a + h / 2, 569, a + h / 2); arrow(515, a + h / 2, 569, b + h / 2)
arrow(819, a + h / 2, 873, a + h / 2); arrow(819, b + h / 2, 873, b + h / 2)
# the D plans as a tree: code -> (column, row, parent). Rows may be halves, to put a parent in the middle of its children.
COL = {0: (29, 160), 1: (232, 236), 2: (511, 236), 3: (790, 236)}              # x and width; the last box ends at 1026
RIGHT = {0: (790, 128), 1: (948, 215)}
ROW = 48.5
TREE = {"d1": (1, 0, "current"), "d1v2": (2, 0, "d1"), "d1v3": (3, 0, "d1v2"),
        "d6": (1, 1, "current"), "router2": (2, 1, "d6"),
        "d10": (1, 2.5, "current"), "d10v2": (2, 2, "d10"), "d11": (2, 3, "d10"), "d11v2": (3, 3, "d11"),
        "d17": (1, 5.5, "current"), "d17v2": (2, 4, "d17"), "d17v3": (2, 5, "d17"), "d17v5": (2, 6, "d17"),
        "d17v4": (2, 7, "d17"), "d17v6": (3, 7, "d17v4"), "d11v2d17v6": (3, 5, "d11v2")}
OLD = {"d7": (1, 0, "B16"), "d7v2": (2, 0, "d7"), "d13": (1, 1, "B16"), "d3": (1, 2, "B15"), "d12": (2, 2, "d3"),
       "d2": (1, 3, "C2"), "d8": (1, 4, "A2"), "d9": (1, 5, "B14")}
NEW = {"d4": 0, "d5": 1, "d15": 2, "d16": 3}
INFO = {code: (title, what, result, state) for code, title, what, result, state in D_PLANS}
assert set(INFO) == set(TREE) | set(OLD) | set(NEW), set(INFO) ^ (set(TREE) | set(OLD) | set(NEW))


def heading(y, text):
    c.setFont("B", 10.5); c.setFillColor(H("#5F6368")); c.drawString(29, Y(y + 3.5), text)
    x = 29 + pdfmetrics.stringWidth(text, "B", 10.5) + 14
    c.setStrokeColor(H("#DADCE0")); c.setLineWidth(1); c.line(x, Y(y), 1159, Y(y))


def link(x1, y1, x2, y2, blue=False):
    arrow(x1, y1, x2, y2, *(("#1A5CD0", 2.4) if blue else ()))


def tree(plans, roots, top):
    """Draw arrows first, then boxes. roots: name -> (row, title, lines, style)."""
    place = {name: (*COL[0], top + row * ROW) for name, (row, *_rest) in roots.items()}
    place.update({code: (*COL[col], top + row * ROW) for code, (col, row, _p) in plans.items()})
    for code, (_col, _row, parent) in plans.items():
        px, pw, py = place[parent]
        x, w, y = place[code]
        if x == px:                                         # built on the box right above it
            c.setStrokeColor(H("#8A8D91")); c.setLineWidth(0.9); c.line(x + w / 2, Y(py + h), x + w / 2, Y(y - 6))
            q = c.beginPath(); q.moveTo(x + w / 2, Y(y)); q.lineTo(x + w / 2 - 2.4, Y(y - 6)); q.lineTo(x + w / 2 + 2.4, Y(y - 6)); q.close()
            c.setFillColor(H("#8A8D91")); c.drawPath(q, fill=1, stroke=0)
            continue
        link(px + pw, py + h / 2, x, y + h / 2, INFO[code][3] is BLUE or any(INFO[k][3] is BLUE and v[2] == code for k, v in plans.items()))
    for name, (_row, title, lines, style) in roots.items():
        x, w, y = place[name]
        box(x, y, w, h, title, lines, style, 2.4 if style is BLUE else 1.2)
    for code in plans:
        x, w, y = place[code]
        title, what, result, state = INFO[code]
        box(x, y, w, h, "%s: %s" % (code, title), [what, result], state)


y1 = b + h + 24
heading(y1, "Plans d1 to d17 and router2: new ideas (27 December)")
tree(TREE, {"current": (3.5, "Submitted + fix", ["the version of 27.12;", "router2 joined it later"], BLUE)}, y1 + 14)
y2 = y1 + 14 + 8 * ROW + 16
heading(y2, "Rejected plans improved, and ideas that stopped after one step (27 December)")
FROM = {"B16": (0.5, "B16", ["safe charging,", "rejected 17.12"], RED), "B15": (2, "B15", ["responder robot,", "rejected 27.12"], RED),
        "C2": (3, "C2", ["reshuffle by work time,", "rejected 27.12"], RED), "A2": (4, "A2", ["spare time,", "rejected 15.12"], RED),
        "B14": (5, "B14", ["ruin and recreate,", "rejected 15.12"], RED)}
tree(OLD, FROM, y2 + 14)
rx, rw = RIGHT[0]
ry = y2 + 14 + 1.5 * ROW
for code, row in NEW.items():
    link(rx + rw, ry + h / 2, RIGHT[1][0], y2 + 14 + row * ROW + h / 2)
box(rx, ry, rw, h, "Sub. + fix", ["submitted + fix,", "+ router2 later"], BLUE, 2.4)
for code, row in NEW.items():
    title, what, result, state = INFO[code]
    box(RIGHT[1][0], y2 + 14 + row * ROW, RIGHT[1][1], h, "%s: %s" % (code, title), [what, result], state)
assert y2 + 14 + 6 * ROW < TOP - 40, "make EXTRA larger: the last row would touch the footer"
c.setFont("R", 8.6); c.setFillColor(H("#5F6368"))
c.drawString(29, Y(TOP - 29), "Percentages: change in total cost against the last accepted version at that time; lower is better. Public dynamic days unless the box says otherwise. Worse: dearer than the lecturer (16-17.12 and 27.12 data).")
c.drawString(29, Y(TOP - 17), "Losses: more than 10% dearer (older data). 27.12: 100 public dynamic days (8001-8100), one run each; hidden: 10 hidden-size days, two runs each. State of 27.12.2026.")
c.save(); buf.seek(0)

old = PdfReader(sys.argv[1]).pages[0]
page = PageObject.create_blank_page(width=W, height=TOP)
page.merge_transformed_page(old, Transformation().translate(0, EXTRA)); page.merge_page(PdfReader(buf).pages[0])
out = PdfWriter(); out.add_page(page); out.add_metadata({"/Title": "Team 09 version map"})
with open(sys.argv[2], "wb") as f: out.write(f)
