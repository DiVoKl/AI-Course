#!/usr/bin/env python3
"""build_pdfs.py - builds the PDFs we hand in from their .md sources, into docs/stage2/submission/.
Needs Chrome, pypdf and reportlab. Test tool, NOT part of the submission.   python tools/build_pdfs.py"""
import html, io, os, re, subprocess, tempfile
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
DOCS = os.path.join(ROOT, "docs", "stage2")
OUT = os.path.join(DOCS, "submission")
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
REFS = "References: [a]-[l] = bug-hunt report, part 2, change a-l (problem, fix, before and after)"
# source, footer, font size in points, most pages allowed
JOBS = [("our_stage2/DESIGN.md", REFS, 10.5, 3), ("our_stage2/BUG_HUNT.md", "Team 09 - bug hunt", 10.5, None),
        ("../logs/LOG_A.md", "Team 09 - test log", 10.5, None),
        ("our_stage2/PREDICTIONS_ANALYSIS.md", "Team 09 - predictions vs measurements", 10.5, None),
        ("../../teamwork/stage2/answer_to_team10/team09_response_to_team10.md", "Team 09 - response to team 10", 10, None)]
CSS = """@page{size:A4;margin:17mm 19mm 20mm 19mm}
body{font:%(size)spt/1.32 Calibri,Arial,sans-serif;color:#111;margin:0}
h1{font-size:1.45em;margin:0 0 5px}h2{font-size:1.17em;margin:11px 0 5px;border-bottom:1px solid #999;padding-bottom:2px;break-after:avoid}
h3{font-size:1.05em;margin:9px 0 3px;break-after:avoid}p{margin:4px 0}ul,ol{margin:3px 0;padding-inline-start:18px}li{margin:1.5px 0}
table{border-collapse:collapse;margin:5px 0;font-size:.93em}td,th{border:1px solid #aaa;padding:2.5px 5px;text-align:start;vertical-align:top}
th{background:#ececec;text-align:center}tr{break-inside:avoid}thead{break-after:avoid}
code{font:.9em Consolas,monospace}pre{font:.84em/1.3 Consolas,monospace;background:#f5f5f5;border:1px solid #ddd;padding:5px 7px;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:avoid}
hr{border:0;border-top:1px solid #bbb;margin:10px 0}
[dir=rtl]{font-family:Arial,sans-serif;line-height:1.42}[dir=rtl] code{direction:ltr;unicode-bidi:isolate}[dir=rtl] th{background:#e2eaf6}
[dir=rtl] h1,[dir=rtl] h2{color:#1f3050}[dir=rtl] h2{border-bottom:2px solid #c5d3e8}pre{direction:ltr;text-align:left}"""


def inline(text):
    parts = re.split(r"(`[^`]+`)", text)
    for i, p in enumerate(parts):
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            parts[i] = "<code>%s</code>" % html.escape(p[1:-1])
        else:
            p = html.escape(p, quote=False).replace("-&gt;", "&rarr;")
            p = re.sub(r"\[([^\]]+)\]\([^)\s]+\)", r"\1", p)
            parts[i] = p
    s = "".join(parts)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<i>\1</i>", s)


def to_html(md):
    lines, out, i = md.replace("\r\n", "\n").split("\n"), [], 0
    start = re.compile(r"^(#{1,4} |- |\d+\. |\||```|---$|</?div)")
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
        elif l.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append("<pre>%s</pre>" % html.escape("\n".join(lines[i + 1:j])))
            i = j + 1
        elif re.match(r"</?div", l):
            out.append(l)
            i += 1
        elif l == "---":
            out.append("<hr>")
            i += 1
        elif l.startswith("#"):
            n = len(l) - len(l.lstrip("#"))
            out.append("<h%d>%s</h%d>" % (n, inline(l[n:].strip()), n))
            i += 1
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows[2:])
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % ("".join("<th>%s</th>" % inline(c) for c in rows[0]), body))
        elif re.match(r"- |\d+\. ", l):
            tag, items = ("ul" if l.startswith("- ") else "ol"), []
            pat = r"- " if tag == "ul" else r"\d+\. "
            while i < len(lines) and re.match(pat, lines[i]):
                item = [re.sub("^" + pat, "", lines[i])]
                i += 1
                while i < len(lines) and lines[i].strip() and not start.match(lines[i]):
                    item.append(lines[i].strip())
                    i += 1
                items.append("<li>%s</li>" % inline(" ".join(item)))
            out.append("<%s>%s</%s>" % (tag, "".join(items), tag))
        else:
            par = [l.strip()]
            i += 1
            while i < len(lines) and lines[i].strip() and not start.match(lines[i]):
                par.append(lines[i].strip())
                i += 1
            out.append("<p>%s</p>" % inline(" ".join(par)))
    return "\n".join(out)


def build(source, footer, size, limit):
    name = os.path.splitext(os.path.basename(source))[0].replace("LOG_A", "TEST_LOG")      # handed in as TEST_LOG.pdf
    with open(os.path.join(DOCS, source), encoding="utf-8") as f:
        body = to_html(f.read())
    with tempfile.TemporaryDirectory() as tmp:
        page, raw = os.path.join(tmp, "p.html"), os.path.join(tmp, "p.pdf")
        with open(page, "w", encoding="utf-8") as f:
            f.write("<!DOCTYPE html><meta charset=utf-8><title>%s</title><style>%s</style>%s" % (name, CSS % {"size": size}, body))
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + os.path.join(tmp, "c"),
                        "--print-to-pdf=" + raw, "file:///" + page.replace("\\", "/")], check=True, capture_output=True)
        with open(raw, "rb") as f:
            pages = PdfReader(io.BytesIO(f.read())).pages
    out = PdfWriter()
    for n, source_page in enumerate(pages, 1):
        p = out.add_page(source_page)
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(float(p.mediabox.width), float(p.mediabox.height)))
        c.setStrokeGray(.75); c.line(51, 42, 544, 42); c.setFont("Helvetica", 8); c.setFillGray(.3)
        c.drawString(51, 31, footer); c.drawRightString(544, 31, "page %d of %d" % (n, len(pages)))
        c.save(); buf.seek(0)
        p.merge_page(PdfReader(buf).pages[0])
    out.add_metadata({"/Title": name, "/Author": "Team 09"})
    with open(os.path.join(OUT, name + ".pdf"), "wb") as f:
        out.write(f)
    print("%-32s %d pages%s" % (name + ".pdf", len(pages), "  TOO LONG, limit %d" % limit if limit and len(pages) > limit else ""))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for job in JOBS:
        build(*job)
