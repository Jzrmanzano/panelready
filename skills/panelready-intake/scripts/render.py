#!/usr/bin/env python3
"""Render a PanelReady thesis map as one readable, printable HTML page.

Usage: python3 render.py .defense/thesis-map.md [-o .defense/thesis-map.html]   (Windows: py -3 render.py ...)

Standard library only. The page puts objectives, fixes and weak spots first, sets every
item's page locator in the margin, folds the reference tables away, and has a search box.
It needs no internet: fonts, styles and script are all inside the file.
"""
import argparse
import html
import os
import re
import sys

OPEN_SECTIONS = ("objectives", "fix before the defense", "exposure list")
STATUS = (("not answered", "no", "Not answered"), ("partial", "partial", "Partial"), ("answered", "ok", "Answered"))
LOCATOR_HEADERS = ("locator", "where answered")
SEVERITY = {"high": "High", "med": "Medium", "low": "Low"}

CSS = """
:root{--ink:#0E1525;--paper:#FCFCFD;--muted:#5B6472;--rule:#D7DCE3;--ok:#15803D;--ok-wash:#EEF8F1;
--warn:#B45309;--warn-wash:#FDF4E7;--pen:#B91C1C;--pen-wash:#FCEFEF;--focus:#2563EB}
@media (prefers-color-scheme:dark){:root{--ink:#E6E9EF;--paper:#0E1525;--muted:#9AA3B2;--rule:#2A3446;
--ok:#4ADE80;--ok-wash:#11261A;--warn:#FBBF24;--warn-wash:#2A2110;--pen:#F87171;--pen-wash:#2B1518;--focus:#93C5FD}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
font-family:Charter,"Bitstream Charter","Sitka Text",Cambria,Georgia,serif;font-size:17px;line-height:1.6;
font-variant-numeric:tabular-nums}
main{max-width:62rem;margin:0 auto;padding:2.5rem 1.5rem 4rem}
.bar{position:sticky;top:0;z-index:2;background:var(--paper);border-bottom:1px solid var(--rule)}
.bar div{max-width:62rem;margin:0 auto;padding:.6rem 1.5rem;display:flex;gap:1rem;align-items:center;
font-family:system-ui,"Segoe UI",sans-serif;font-size:.9rem;color:var(--muted)}
.bar strong{color:var(--ink);font-weight:600}
.bar input{width:min(18rem,50vw);font:inherit;color:var(--ink);background:var(--paper);
border:1px solid var(--rule);border-radius:4px;padding:.35rem .6rem}
.bar output{margin-left:auto;text-align:right}
header{margin:1rem 0 2rem}
header h1{font-size:2.1rem;line-height:1.2;font-weight:600;margin:0 0 .6rem;max-width:34ch;letter-spacing:-.01em}
header p{margin:.2rem 0;color:var(--muted);max-width:70ch}
.glance{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:.4rem 2rem;margin:1.5rem 0 0;
padding:1rem 0 0;border-top:1px solid var(--rule);list-style:none}
.glance li{padding-left:1rem;position:relative}
.glance li::before{content:"";position:absolute;left:0;top:.65em;width:.45rem;height:.45rem;border-radius:50%;background:var(--rule)}
.glance li.wide{grid-column:1/-1;color:var(--muted)}
.glance li.ok::before{background:var(--ok)}.glance li.warn::before{background:var(--warn)}.glance li.no::before{background:var(--pen)}
h2{font-size:1.3rem;line-height:1.3;font-weight:600;margin:2.75rem 0 .9rem;padding-top:.9rem;border-top:2px solid var(--ink)}
section>p{max-width:70ch}
table{border-collapse:collapse;width:100%;margin:.5rem 0 1rem}
th,td{text-align:left;vertical-align:top;padding:.5rem .65rem;border-bottom:1px solid var(--rule)}
th{font-weight:600;font-size:.85rem;color:var(--muted)}
td.loc,th.loc{width:9.5rem;text-align:right;color:var(--muted);font-size:.9rem;border-right:1px solid var(--rule);padding:.5rem .9rem .5rem 0}
td.id{width:3.2rem;color:var(--muted);font-size:.88rem;white-space:nowrap}
.status{display:inline-block;font-weight:600;font-size:.92rem;padding:0 .45rem;border-radius:3px;white-space:nowrap}
.status.ok{color:var(--ok);background:var(--ok-wash)}.status.partial{color:var(--warn);background:var(--warn-wash)}
.status.no{color:var(--pen);background:var(--pen-wash)}
.flag{color:var(--pen);font-weight:600}
.removed{text-decoration:line-through;color:var(--muted)}
section.fix{border-left:4px solid var(--pen);background:var(--pen-wash);padding:0 1.25rem .5rem;margin-top:2.75rem}
section.fix h2{border-top:0;color:var(--pen);margin-top:0;padding-top:1.1rem}
section.fix td,section.fix th{border-bottom-color:color-mix(in srgb,var(--pen) 25%,transparent)}
section.fix td.loc{border-right-color:color-mix(in srgb,var(--pen) 25%,transparent)}
ol.ranked{padding-left:1.6rem;max-width:72ch}
ol.ranked>li{margin:0 0 1.1rem;padding-left:.3rem}
ol.ranked>li::marker{font-weight:600}
ol.ranked ul{margin:.3rem 0 0;padding-left:1.1rem;color:var(--muted)}
.sev{display:inline-block;font-weight:600;font-size:.85rem;padding:0 .45rem;margin-right:.4rem;border-radius:3px;vertical-align:.05em}
.sev.high{color:var(--pen);background:var(--pen-wash)}.sev.med{color:var(--warn);background:var(--warn-wash)}
.sev.low{color:var(--muted);background:color-mix(in srgb,var(--rule) 45%,transparent)}
details{border-top:1px solid var(--rule)}
details:last-of-type{border-bottom:1px solid var(--rule)}
summary{cursor:pointer;padding:.85rem 0;font-weight:600;font-size:1.08rem}
summary span{font-weight:400;color:var(--muted);margin-left:.4rem}
details[open] summary{padding-bottom:.4rem}
.reference h2{margin-bottom:.4rem}
code{font-size:.9em}
[hidden]{display:none!important}
mark{background:color-mix(in srgb,var(--warn) 30%,transparent);color:inherit}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
footer{margin-top:3rem;color:var(--muted);font-size:.9rem;max-width:70ch}
@media (max-width:40rem){body{font-size:16px}main{padding:1.5rem 1rem 3rem}header h1{font-size:1.6rem}
.bar div{padding:.5rem 1rem}.bar span,.bar output{display:none}.bar input{width:auto;flex:1;margin-left:.5rem}
table,tbody,tr,td{display:block;width:100%}thead{display:none}
tr{padding:.6rem 0;border-bottom:1px solid var(--rule)}td{border:0;padding:.15rem 0}
td.loc,td.id{width:auto;text-align:left;border:0;padding:0;display:inline-block;margin-right:.6rem}
td:not(.loc):not(.id)::before{content:attr(data-label);display:block;font-size:.8rem;color:var(--muted)}
section.fix{padding:0 .9rem .5rem}}
@media print{.bar{display:none}body{background:#fff;color:#000;font-size:11pt}main{padding:0;max-width:none}
section.fix{background:none}h2{break-after:avoid}tr,li{break-inside:avoid}summary span{display:none}}
"""

SCRIPT = """
const q=document.getElementById('q'),out=document.getElementById('n');
q.addEventListener('input',()=>{const t=q.value.trim().toLowerCase();let n=0;
document.querySelectorAll('[data-item]').forEach(el=>{const hit=!t||el.textContent.toLowerCase().includes(t);
el.hidden=!hit;if(hit&&t){n++;const d=el.closest('details');if(d)d.open=true;}});
out.textContent=t?(n+(n===1?' match':' matches')):'';});
window.addEventListener('beforeprint',()=>document.querySelectorAll('details').forEach(d=>d.open=true));
"""


def esc(text):
    return html.escape(text, quote=False)


def inline(text):
    """Escape, then apply the little Markdown the map uses: **bold**, `code` and severity tags."""
    out = esc(text.strip())
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*\[(high|med|low)\]\*\*|\[(high|med|low)\]",
                 lambda m: '<span class="sev {0}">{1}</span>'.format(
                     m.group(1) or m.group(2), SEVERITY[m.group(1) or m.group(2)]), out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = out.replace("NO JUSTIFICATION IN TEXT", '<span class="flag">NO JUSTIFICATION IN TEXT</span>')
    return out


def cell_html(text, header=""):
    low = text.strip().lower()
    for word, cls, label in STATUS if header.lower() == "status" else ():
        if re.match(re.escape(word) + r"\b", low):
            rest = text.strip()[len(word):]
            return '<span class="status %s">%s</span>%s' % (cls, label, inline(rest))
    removed = re.match(r"^\[REMOVED v\d+\]", text.strip())
    if removed:
        return '<span class="removed">%s</span>' % inline(text)
    return inline(text)


def split_row(line):
    """Cells of a Markdown table row. An escaped pipe (\\|) stays inside its cell."""
    cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return [c.strip().replace("\\|", "|") for c in cells]


def parse(md):
    """Return (title_line, sections). Each section: (title, [lines])."""
    sections, title, current = [], "", None
    for line in md.replace("\r\n", "\n").split("\n"):
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            current = (line[3:].strip(), [])
            sections.append(current)
        elif current is not None:
            current[1].append(line)
    return title, sections


def table_html(lines):
    rows = [split_row(l) for l in lines if l.strip().startswith("|")]
    rows = [r for r in rows if not all(c and set(c) <= set("-: ") for c in r)]
    if not rows:
        return ""
    head = rows[0]
    # Drop the template's example rows: an ID row with no main text, or any row with nothing in it.
    if head[0].lower() in ("id", ""):
        body = [r for r in rows[1:] if len(r) > 1 and r[1]]
    else:
        body = [r for r in rows[1:] if any(r)]
    if not body:
        return '<p class="empty">Nothing listed.</p>'
    order = list(range(len(head)))
    loc = next((i for i, h in enumerate(head) if h.lower() in LOCATOR_HEADERS), None)
    if loc is not None:  # the page goes in the left margin, then the ID
        order = [loc] + [i for i in order if i != loc]

    def cls(i):
        if i == loc:
            return ' class="loc"'
        if i == 0 and head[0].lower() == "id":
            return ' class="id"'
        return ""
    out = ["<table><thead><tr>"] + ["<th%s>%s</th>" % (cls(i), esc(head[i])) for i in order] + ["</tr></thead><tbody>"]
    for r in body:
        r = r + [""] * (len(head) - len(r))
        out.append("<tr data-item>" + "".join('<td%s data-label="%s">%s</td>' % (cls(i), html.escape(head[i]), cell_html(r[i], head[i]))
                                              for i in order) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def list_html(lines, ranked):
    items, current = [], None
    for line in lines:
        m = re.match(r"^(\d+)\.\s+(.*)$", line.strip()) if not line.startswith((" ", "\t")) else None
        if m:
            current = [m.group(2), []]
            items.append(current)
        elif line.strip().startswith("- ") and current is not None and line.startswith((" ", "\t")):
            current[1].append(line.strip()[2:])
        elif line.strip().startswith("- "):
            current = [line.strip()[2:], []]
            items.append(current)
        elif line.strip() and current is not None:
            current[0] += " " + line.strip()
    items = [i for i in items if i[0].strip() and not i[0].strip().startswith("[IDs]")]
    if not items:
        return '<p class="empty">Nothing listed.</p>'
    tag = "ol" if ranked else "ul"
    out = ['<%s class="%s">' % (tag, "ranked" if ranked else "plain")]
    for text, subs in items:
        out.append("<li data-item>" + inline(text))
        if subs:
            out.append("<ul>" + "".join("<li>%s</li>" % inline(s) for s in subs) + "</ul>")
        out.append("</li>")
    out.append("</%s>" % tag)
    return "".join(out)


def body_html(lines, ranked=False):
    """Paragraphs, then a table or a list, in the order they appear."""
    out, para, block = [], [], []

    def flush_para():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            para.clear()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("|"):
            flush_para()
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            out.append(table_html(block))
            continue
        if re.match(r"^(\d+\.|-)\s", line.strip()):
            flush_para()
            block = []
            while i < len(lines) and (re.match(r"^(\d+\.|-)\s", lines[i].strip()) or lines[i].startswith((" ", "\t"))):
                block.append(lines[i])
                i += 1
            out.append(list_html(block, ranked))
            continue
        if line.strip() and line.strip() != "-":  # a lone "-" is an empty list item in the template
            para.append(line.strip())
        else:
            flush_para()
        i += 1
    flush_para()
    return "".join(out)


def meta_dict(lines):
    meta = {}
    for line in lines:
        m = re.match(r"^-\s*([^:]+):\s*(.*)$", line.strip())
        if m and m.group(2).strip() and not m.group(2).strip().startswith("("):
            meta[m.group(1).strip().lower()] = m.group(2).strip()
    return meta


def glance_html(lines):
    items = []
    for line in lines:
        text = line.strip()[2:].strip() if line.strip().startswith("- ") else ""
        if not text:
            continue
        low = text.lower()
        tone = ""
        if low.startswith("objectives"):
            tone = "no" if re.search(r"[1-9]\d* not answered", low) else "warn" if re.search(r"[1-9]\d* partial", low) else "ok"
        elif low.startswith("fix before"):
            tone = "no" if re.search(r":\s*[1-9]", low) else "ok"
        elif low.startswith("weak spots"):
            tone = "warn"
        elif low.startswith("mapped"):
            tone = "wide"
        items.append('<li class="%s">%s</li>' % (tone, inline(text)))
    return '<ul class="glance">%s</ul>' % "".join(items) if items else ""


def render(md, source_name="thesis-map.md"):
    _, sections = parse(md)
    by_name = {t.lower(): (t, lines) for t, lines in sections}
    meta = meta_dict(by_name.get("meta", ("", []))[1])
    title = meta.get("title", "Thesis map")
    facts = [meta.get("level", ""), meta.get("discipline", "")]
    subtitle = " in ".join(f for f in facts if f and "|" not in f)
    detail = []
    if meta.get("version"):
        detail.append("Map %s" % meta["version"])
    if meta.get("source file"):
        detail.append("from %s" % meta["source file"])
    lines = [
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">",
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">",
        "<title>%s: thesis map</title><style>%s</style></head><body>" % (esc(title), CSS),
        '<div class="bar"><div><strong>PanelReady</strong><span>Thesis map</span>'
        '<output id="n" aria-live="polite"></output>'
        '<input id="q" type="search" placeholder="Find a number, page or word" aria-label="Find in the map">'
        '</div></div><main>',
        "<header><h1>%s</h1>" % esc(title),
    ]
    if subtitle:
        lines.append("<p>%s.</p>" % esc(subtitle[0].upper() + subtitle[1:]))
    if detail:
        lines.append("<p>%s.</p>" % esc(" ".join(detail)))
    if meta.get("read"):
        lines.append("<p>Read: %s</p>" % inline(meta["read"]))
    if "at a glance" in by_name:
        lines.append(glance_html(by_name["at a glance"][1]))
    lines.append("</header>")

    shown = {"meta", "at a glance"}
    for key in OPEN_SECTIONS:
        match = next((k for k in by_name if k.startswith(key)), None)
        if not match:
            continue
        shown.add(match)
        name, body = by_name[match]
        cls = ' class="fix"' if key == "fix before the defense" else ""
        heading = "Weak spots the panel is likely to probe" if key == "exposure list" else name
        lines.append("<section%s><h2>%s</h2>%s</section>" % (cls, esc(heading), body_html(body, ranked=(key == "exposure list"))))

    rest = [(t, b) for t, b in sections if t.lower() not in shown]
    if rest:
        lines.append('<section class="reference"><h2>The rest of the map</h2>')
        for name, body in rest:
            count = sum(1 for l in body if l.strip().startswith("|") and re.match(r"^\|\s*[A-Z]\d+\s*\|", l.strip())
                        and any(c for c in split_row(l)[1:]))
            label = esc(re.sub(r"\s*\(.*\)$", "", name))
            lines.append("<details><summary>%s%s</summary>%s</details>" % (
                label, "<span>%d</span>" % count if count else "", body_html(body)))
        if meta.get("appendices"):
            lines.append("<details><summary>Appendices</summary><p>%s</p></details>" % inline(meta["appendices"]))
        lines.append("</section>")

    lines.append("<footer>Made by PanelReady from %s. The map records what the thesis says, with the page "
                 "for each item. It is practice material, not a verdict on the thesis.</footer>" % esc(source_name))
    lines.append("</main><script>%s</script></body></html>" % SCRIPT)
    return "\n".join(lines) + "\n"


def main(argv):
    ap = argparse.ArgumentParser(prog="render.py", description="Render a PanelReady thesis map as an HTML page.")
    ap.add_argument("map", help="the thesis map, usually .defense/thesis-map.md")
    ap.add_argument("-o", "--out", help="where to write the page (default: next to the map, .html)")
    args = ap.parse_args(argv[1:])
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isfile(args.map):
        sys.exit("%s: file not found. Run the intake first." % args.map)
    with open(args.map, encoding="utf-8-sig") as f:  # -sig: editors such as Notepad may add a BOM
        md = f.read()
    out = args.out or os.path.splitext(args.map)[0] + ".html"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(render(md, os.path.basename(args.map)))
    print("wrote %s" % out)


if __name__ == "__main__":
    main(sys.argv)
