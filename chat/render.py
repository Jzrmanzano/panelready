#!/usr/bin/env python3
"""Turn a PanelReady thesis map, or a revision matrix, into a Word document the student can open, print and share.

Usage: python3 render.py .defense/thesis-map.md [-o .defense/thesis-map.docx]   (Windows: py -3 render.py ...)
       python3 render.py .defense/revisions.md

Standard library only. The thesis map puts objectives, fixes and weak spots first, gives every
item its page, and uses Word headings, so the navigation pane lists every section. A revision
matrix (a file whose title is "Revision Matrix") becomes the table schools ask for after a
defense: each panel comment, the action taken and the page, grouped by panelist, with a
signature line for each panel member. Both open in Word, Google Docs, WPS and LibreOffice, on
a computer or a phone. A script writes them, so they cost the AI no tokens beyond this command.
"""
import argparse
import os
import re
import sys
import zipfile
from collections import OrderedDict
from xml.sax.saxutils import escape

OPEN_SECTIONS = ("objectives", "fix before the defense", "exposure list")
# An objective's status: answered in a final thesis, planned in a proposal. "Not ..." and "partly ..." come first.
STATUS = (("not answered", "no", "Not answered"), ("partial", "partial", "Partial"), ("answered", "ok", "Answered"),
          ("not planned", "no", "Not planned"), ("partly planned", "partial", "Partly planned"), ("planned", "ok", "Planned"))
LOCATOR_HEADERS = ("locator", "where answered", "where planned")
SEVERITY = {"high": "High", "med": "Medium", "low": "Low"}

INK, MUTED, RULE = "0E1525", "5B6472", "D7DCE3"
COLOR = {"ok": "15803D", "partial": "B45309", "no": "B91C1C", "high": "B91C1C", "med": "B45309", "low": MUTED}
WASH = {"ok": "EEF8F1", "partial": "FDF4E7", "no": "FCEFEF", "high": "FCEFEF", "med": "FDF4E7", "low": "F1F3F6"}
HEAD_FILL, FIX_FILL = "F1F3F6", "FCEFEF"
PAGE_W, MARGIN = 11906, 1134  # A4 in twentieths of a point, 2 cm margins
TEXT_W = PAGE_W - 2 * MARGIN
SMALL = 18  # table text, in half-points (9 pt)
SECTION_XML = ('<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="%d" w:h="16838"/>'
               '<w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" w:header="567" w:footer="567" w:gutter="0"/>'
               "</w:sectPr>" % (PAGE_W, MARGIN, MARGIN, MARGIN, MARGIN))

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
DOC_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WML = "application/vnd.openxmlformats-officedocument.wordprocessingml"


# ---------------------------------------------------------------- reading the map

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


def meta_dict(lines):
    meta = {}
    for line in lines:
        m = re.match(r"^-\s*([^:]+):\s*(.*)$", line.strip())
        if m and m.group(2).strip() and not m.group(2).strip().startswith("("):
            meta[m.group(1).strip().lower()] = m.group(2).strip()
    return meta


def table_rows(lines):
    """(header, body rows) of a Markdown table, without the template's example rows."""
    rows = [split_row(l) for l in lines if l.strip().startswith("|")]
    rows = [r for r in rows if not all(c and set(c) <= set("-: ") for c in r)]
    if not rows:
        return None, []
    head = rows[0]
    # An ID row with no main text, or any row with nothing in it, is the template's example.
    if head[0].lower() in ("id", ""):
        body = [r for r in rows[1:] if len(r) > 1 and r[1]]
    else:
        body = [r for r in rows[1:] if any(r)]
    return head, [r + [""] * (len(head) - len(r)) for r in body]


def list_items(lines):
    """[(text, [sub-items])] from a numbered or bulleted Markdown list."""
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
    return [i for i in items if i[0].strip() and not i[0].strip().startswith("[IDs]")]


# ---------------------------------------------------------------- writing Word XML
# Element order inside w:rPr, w:pPr, w:tcPr and w:tblPr follows the schema: Word rejects some files otherwise.

def clean(text):
    """Drop control characters, which XML (and so Word) cannot hold."""
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)


def run(text, bold=False, italic=False, strike=False, color=None, size=None, shade=None, mono=False):
    text = clean(text)
    if not text:
        return ""
    props = []
    if mono:
        props.append('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>')
    if bold:
        props.append("<w:b/>")
    if italic:
        props.append("<w:i/>")
    if strike:
        props.append("<w:strike/>")
    if color:
        props.append('<w:color w:val="%s"/>' % color)
    if size:
        props.append('<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size, size))
    if shade:
        props.append('<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % shade)
    rpr = "<w:rPr>%s</w:rPr>" % "".join(props) if props else ""
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(text))


TAB = "<w:r><w:tab/></w:r>"
INLINE = re.compile(r"`(?P<code>[^`]+)`|\*\*\[(?P<sev1>high|med|low)\]\*\*|\[(?P<sev2>high|med|low)\]"
                    r"|\*\*(?P<bold>[^*]+)\*\*|(?P<flag>NO JUSTIFICATION IN TEXT)")


def severity_run(sev, **base):
    return run(" %s " % SEVERITY[sev], **dict(base, bold=True, color=COLOR[sev], shade=WASH[sev])) + run(" ", **base)


def runs(text, **base):
    """Runs for one piece of map text: **bold**, `code`, severity tags and the no-justification flag."""
    out, pos = [], 0
    text = text.strip()
    for m in INLINE.finditer(text):
        out.append(run(text[pos:m.start()], **base))
        if m.group("code") == "NO JUSTIFICATION IN TEXT":
            out.append(run(m.group("code"), **dict(base, bold=True, color=COLOR["no"])))
        elif m.group("code"):
            out.append(run(m.group("code"), **dict(base, mono=True)))
        elif m.group("sev1") or m.group("sev2"):
            out.append(severity_run(m.group("sev1") or m.group("sev2"), **base))
        elif m.group("bold"):
            out.append(run(m.group("bold"), **dict(base, bold=True)))
        else:
            out.append(run(m.group("flag"), **dict(base, bold=True, color=COLOR["no"])))
        pos = m.end()
    out.append(run(text[pos:], **base))
    return "".join(out)


def para(content, style=None, keep_next=False, page_break=False, before=None, after=None, left=None, hanging=None,
         jc=None):
    props = []
    if style:
        props.append('<w:pStyle w:val="%s"/>' % style)
    if keep_next:
        props.append("<w:keepNext/>")
    if page_break:
        props.append("<w:pageBreakBefore/>")
    if before is not None or after is not None:
        props.append("<w:spacing%s%s/>" % (' w:before="%d"' % before if before is not None else "",
                                           ' w:after="%d"' % after if after is not None else ""))
    if left is not None:
        props.append('<w:ind w:left="%d"%s/>' % (left, ' w:hanging="%d"' % hanging if hanging else ""))
    if jc:
        props.append('<w:jc w:val="%s"/>' % jc)
    ppr = "<w:pPr>%s</w:pPr>" % "".join(props) if props else ""
    return "<w:p>%s%s</w:p>" % (ppr, content)


def cell_runs(text, header):
    """A table cell: status words become a coloured label, a removed item is struck through."""
    base = {"size": SMALL}
    low = text.strip().lower()
    if header.lower() == "status":
        for word, key, label in STATUS:
            if re.match(re.escape(word) + r"\b", low):
                return run(label, **dict(base, bold=True, color=COLOR[key], shade=WASH[key])) + runs(text.strip()[len(word):], **base)
    if re.match(r"^\[REMOVED v\d+\]", text.strip()):
        return runs(text, **dict(base, strike=True, color=MUTED))
    if header.lower() in LOCATOR_HEADERS or header.lower() == "id":
        return runs(text, **dict(base, color=MUTED))
    return runs(text, **base)


def column_widths(head, body, order):
    """Fixed widths for IDs, pages and status; the rest shares the line by how much text it holds."""
    fixed = {"id": 620, "locator": 1300, "status": 1350, "kind": 1250, "map ids": 1000, "answered by": 1000,
             "planned in": 1000}
    widths, weights = {}, {}
    for i in order:
        name = head[i].lower()
        if name in fixed:
            widths[i] = fixed[name]
        else:
            avg = sum(len(r[i]) for r in body) / max(len(body), 1)
            weights[i] = min(max(avg, len(head[i]), 8), 80)
    rest = TEXT_W - sum(widths.values())
    for i, w in weights.items():
        widths[i] = int(rest * w / sum(weights.values()))
    return [widths[i] for i in order]


def table(lines, head_fill=HEAD_FILL):
    head, body = table_rows(lines)
    if head is None:
        return ""
    if not body:
        return para(run("Nothing listed.", italic=True, color=MUTED))
    order = list(range(len(head)))
    loc = next((i for i, h in enumerate(head) if h.lower() in LOCATOR_HEADERS), None)
    if loc is not None:  # the page comes first, then the ID, so a printed copy reads like an index
        order = [loc] + [i for i in order if i != loc]
    widths = column_widths(head, body, order)
    border = '<w:%s w:val="single" w:sz="4" w:space="0" w:color="%s"/>'
    out = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblBorders>%s%s%s</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="50" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
           '<w:bottom w:w="50" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr>'
           % (TEXT_W, border % ("top", RULE), border % ("bottom", RULE), border % ("insideH", RULE)),
           "<w:tblGrid>%s</w:tblGrid>" % "".join('<w:gridCol w:w="%d"/>' % w for w in widths)]

    def cell(width, content, fill=None, jc=None):
        shade = '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % fill if fill else ""
        return '<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr>%s</w:tc>' % (
            width, shade, para(content, after=0, jc=jc))

    out.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>%s</w:tr>' % "".join(
        cell(w, run(head[i], bold=True, color=MUTED, size=SMALL), head_fill, "right" if i == loc else None)
        for i, w in zip(order, widths)))
    for r in body:
        out.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>%s</w:tr>" % "".join(
            cell(w, cell_runs(r[i], head[i]), None, "right" if i == loc else None) for i, w in zip(order, widths)))
    out.append("</w:tbl>")
    return "".join(out) + para("", after=0)  # Word needs a paragraph between two tables


def item_list(lines, ranked):
    items = list_items(lines)
    if not items:
        return para(run("Nothing listed.", italic=True, color=MUTED))
    out = []
    for n, (text, subs) in enumerate(items, 1):
        mark = run("%d." % n, bold=True) if ranked else run("•")
        # keep_next holds an item and its "Why" and "Likely question" lines on one page.
        out.append(para(mark + TAB + runs(text), keep_next=bool(subs), left=360, hanging=360, after=40 if subs else 120))
        for k, sub in enumerate(subs):
            last = k == len(subs) - 1
            label = re.match(r"^([A-Z][\w ]{0,24}):\s*(.*)$", sub)
            body = run(label.group(1) + ": ", bold=True, color=MUTED) + runs(label.group(2)) if label else runs(sub)
            out.append(para(body, keep_next=not last, left=360, after=120 if last else 40))
    return "".join(out)


def body(lines, ranked=False, head_fill=HEAD_FILL):
    """Paragraphs, tables and lists, in the order they appear."""
    out, text, i = [], [], 0

    def flush():
        if text:
            out.append(para(runs(" ".join(text))))
            text.clear()
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("|"):
            flush()
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            out.append(table(block, head_fill))
            continue
        if re.match(r"^(\d+\.|-)\s", line.strip()):
            flush()
            block = []
            while i < len(lines) and (re.match(r"^(\d+\.|-)\s", lines[i].strip()) or lines[i].startswith((" ", "\t"))):
                block.append(lines[i])
                i += 1
            out.append(item_list(block, ranked))
            continue
        if line.strip() and line.strip() != "-":  # a lone "-" is the template's empty list item
            text.append(line.strip())
        else:
            flush()
        i += 1
    flush()
    return "".join(out)


def glance(lines):
    out = []
    for line in lines:
        text = line.strip()[2:].strip() if line.strip().startswith("- ") else ""
        if not text:
            continue
        low = text.lower()
        tone = None
        if low.startswith("objectives"):
            tone = ("no" if re.search(r"[1-9]\d* not (answered|planned)", low)
                    else "partial" if re.search(r"[1-9]\d* (partial|partly planned)", low) else "ok")
        elif low.startswith("fix before"):
            tone = "no" if re.search(r":\s*[1-9]", low) else "ok"
        elif low.startswith("weak spots"):
            tone = "partial"
        dot = run("●", color=COLOR[tone]) if tone else run("●", color=RULE)
        out.append(para(dot + TAB + runs(text, color=None if tone else MUTED), left=280, hanging=280, after=40))
    return "".join(out)


def document(md, source_name):
    _, sections = parse(md)
    by_name = {t.lower(): (t, lines) for t, lines in sections}
    meta = meta_dict(by_name.get("meta", ("", []))[1])
    title = meta.get("title", "Thesis map")
    facts = [f for f in (meta.get("level", ""), meta.get("discipline", "")) if f and "|" not in f]
    detail = " in ".join(facts)
    detail = detail[:1].upper() + detail[1:] + "." if detail else ""
    approach = meta.get("approach", "")
    if approach and "|" not in approach:
        detail += " %s study." % (approach[:1].upper() + approach[1:])
    if meta.get("stage", "").lower() == "proposal":
        detail += " Research proposal: objectives are traced to the plan."
    if meta.get("version"):
        detail += " Map %s%s." % (meta["version"], " from " + meta["source file"] if meta.get("source file") else "")
    out = [para(run(title), style="Title")]
    if detail.strip():
        out.append(para(run(detail.strip(), color=MUTED), after=40))
    if meta.get("read"):
        out.append(para(run("Read: ", color=MUTED) + runs(meta["read"], color=MUTED), after=40))
    if "at a glance" in by_name:
        out.append(para("", after=60) + glance(by_name["at a glance"][1]))

    shown = {"meta", "at a glance"}
    for key in OPEN_SECTIONS:
        match = next((k for k in by_name if k.startswith(key)), None)
        if not match:
            continue
        shown.add(match)
        name, lines = by_name[match]
        fix = key == "fix before the defense"
        heading = "Weak spots the panel is likely to probe" if key == "exposure list" else name
        out.append(para(run(heading, color=COLOR["no"] if fix else None), style="Heading1"))
        out.append(body(lines, ranked=key == "exposure list", head_fill=FIX_FILL if fix else HEAD_FILL))

    rest = [(t, b) for t, b in sections if t.lower() not in shown]
    if rest:
        # The reference tables start on a new page, so the first pages are what to fix and practise.
        out.append(para(run("The rest of the map"), style="Heading1", page_break=True))
        for name, lines in rest:
            count = sum(1 for l in lines if re.match(r"^\|\s*[A-Z]\d+\s*\|", l.strip()) and any(split_row(l)[1:]))
            label = re.sub(r"\s*\(.*\)$", "", name) + (" (%d)" % count if count else "")
            out.append(para(run(label), style="Heading2"))
            out.append(body(lines))
        if meta.get("appendices"):
            out.append(para(run("Appendices"), style="Heading2") + para(runs(meta["appendices"])))

    out.append(para(run("Made by PanelReady from %s. The map records what the thesis says, with the page for each "
                        "item. It is practice material, not a verdict on the thesis." % source_name,
                        italic=True, color=MUTED), before=360))
    return title, ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="%s" xmlns:r="%s">'
                   "<w:body>%s%s</w:body></w:document>" % (W_NS, R_NS, "".join(out), SECTION_XML))


# ---------------------------------------------------------------- the revision matrix

# A comment that is not done yet shows a label in place of a finished action. ADDRESSED and EXPLAINED show the action only.
NOT_DONE = {"open": ("Open", "low"), "partly addressed": ("Partly addressed", "partial"),
            "not addressed": ("Not yet addressed", "no")}


def is_matrix(md):
    return parse(md)[0].strip().lower().startswith("revision matrix")


def matrix_records(lines):
    """The Comments table as dicts keyed by lower-case header, without the template's empty row."""
    rows = [split_row(l) for l in lines if l.strip().startswith("|")]
    rows = [r for r in rows if not all(c and set(c) <= set("-: ") for c in r)]
    if not rows:
        return []
    head = [h.lower() for h in rows[0]]
    records = [dict(zip(head, r + [""] * (len(head) - len(r)))) for r in rows[1:]]
    return [r for r in records if r.get("comment", "").strip()]


def matrix_table(records):
    widths = [650, 3880, 3880, TEXT_W - 650 - 2 * 3880]
    border = '<w:%s w:val="single" w:sz="4" w:space="0" w:color="%s"/>'
    out = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblBorders>%s</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
           '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr>'
           % (TEXT_W, "".join(border % (side, RULE) for side in ("top", "left", "bottom", "right", "insideH", "insideV"))),
           "<w:tblGrid>%s</w:tblGrid>" % "".join('<w:gridCol w:w="%d"/>' % w for w in widths)]

    def cell(width, content, fill=None, span=1):
        props = '<w:tcW w:w="%d" w:type="dxa"/>' % width
        if span > 1:
            props += '<w:gridSpan w:val="%d"/>' % span
        if fill:
            props += '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % fill
        return "<w:tc><w:tcPr>%s</w:tcPr>%s</w:tc>" % (props, para(content, after=0))

    out.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>%s</w:tr>' % "".join(
        cell(w, run(h, bold=True, size=SMALL), HEAD_FILL)
        for w, h in zip(widths, ("No.", "Comment or suggestion", "Action taken", "Page"))))
    # Comments grouped by panelist, in the order each panelist first appears.
    groups = OrderedDict()
    for r in records:
        groups.setdefault(r.get("panelist", "").strip() or "panel", []).append(r)
    show_names = list(groups) != ["panel"]
    for n, (panelist, rows) in enumerate(groups.items()):
        if show_names:
            name = "Panel" if panelist.lower() == "panel" else panelist
            out.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>%s</w:tr>'
                       % cell(TEXT_W, run(name, bold=True, size=SMALL), "F7F8FA", span=4))
        for r in rows:
            number = re.sub(r"^[A-Za-z]+", "", r.get("id", "").strip()) or r.get("id", "")
            status = r.get("status", "").strip().lower()
            action = runs(r.get("action taken", ""), size=SMALL)
            if status in NOT_DONE:
                label, tone = NOT_DONE[status]
                action = run(" %s " % label, bold=True, size=SMALL, color=COLOR[tone], shade=WASH[tone]) + (
                    run(" ", size=SMALL) + action if action else "")
            out.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>%s</w:tr>" % "".join((
                cell(widths[0], run(number, size=SMALL, color=MUTED)),
                cell(widths[1], runs(r.get("comment", ""), size=SMALL)),
                cell(widths[2], action),
                cell(widths[3], runs(r.get("page", ""), size=SMALL)))))
    out.append("</w:tbl>")
    return "".join(out)


def matrix_document(md):
    _, sections = parse(md)
    by_name = {t.lower(): lines for t, lines in sections}
    meta = meta_dict(by_name.get("meta", []))
    records = matrix_records(by_name.get("comments", []))
    out = [para(run("Revision Matrix"), style="Title")]
    if meta.get("thesis"):
        out.append(para(runs(meta["thesis"], bold=True), after=40))
    defense = meta.get("defense", "") if "|" not in meta.get("defense", "") else ""
    when = ", ".join(x for x in ((defense[:1].upper() + defense[1:] + " defense") if defense else "",
                                 meta.get("date of defense", "")) if x)
    if when:
        out.append(para(run(when, color=MUTED), after=40))
    out.append(para("", after=120))
    out.append(matrix_table(records) if records else para(run("No comments recorded yet.", italic=True, color=MUTED)))

    members = [m.strip() for m in meta.get("panel", "").split(";") if m.strip()]
    if not members:
        members = [p for p in OrderedDict.fromkeys(r.get("panelist", "").strip() for r in records)
                   if p and p.lower() not in ("panel", "-")]
    if members:
        out.append(para(run("Panel members", bold=True), before=480, after=0, keep_next=True))
        for k, member in enumerate(members):
            last = k == len(members) - 1
            out.append(para(run("_" * 40, color=MUTED), before=600, after=0, keep_next=True))
            out.append(para(runs(member), after=0, keep_next=True))
            out.append(para(run("Signature over printed name          Date: ______________", color=MUTED, size=SMALL),
                            after=0, keep_next=not last))
    title = meta.get("thesis") or "Revision matrix"
    return title, ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="%s" xmlns:r="%s">'
                   "<w:body>%s%s</w:body></w:document>" % (W_NS, R_NS, "".join(out), SECTION_XML))


STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{w}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/>
<w:color w:val="{ink}"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:after="120" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:b/><w:sz w:val="40"/><w:szCs w:val="40"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:pBdr><w:top w:val="single" w:sz="12" w:space="6" w:color="{ink}"/></w:pBdr><w:spacing w:before="400" w:after="160"/>
<w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="280" w:after="100"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Footer"><w:name w:val="footer"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:after="0"/><w:jc w:val="right"/></w:pPr><w:rPr><w:color w:val="{muted}"/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr></w:style>
</w:styles>""".format(w=W_NS, ink=INK, muted=MUTED)

def footer(label):
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="%s"><w:p><w:pPr><w:pStyle w:val="Footer"/></w:pPr>'
            '<w:r><w:t xml:space="preserve">%s · page </w:t></w:r>'
            '<w:fldSimple w:instr=" PAGE "><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p></w:ftr>' % (W_NS, escape(label)))

SETTINGS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings xmlns:w="%s"><w:compat>'
            '<w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/>'
            "</w:compat></w:settings>" % W_NS)  # without it, Word opens the file in "Compatibility Mode"


def write_docx(path, title, document_xml, kind="thesis map", footer_label="PanelReady thesis map"):
    parts = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" ContentType="%s.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="%s.styles+xml"/>'
            '<Override PartName="/word/settings.xml" ContentType="%s.settings+xml"/>'
            '<Override PartName="/word/footer1.xml" ContentType="%s.footer+xml"/>'
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
            "</Types>" % (WML, WML, WML, WML)),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="%s">'
            '<Relationship Id="rId1" Type="%s/officeDocument" Target="word/document.xml"/>'
            '<Relationship Id="rId2" Type="%s/metadata/core-properties" Target="docProps/core.xml"/>'
            "</Relationships>" % (PKG_REL, DOC_REL, PKG_REL)),
        "docProps/core.xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>%s</dc:title><dc:creator>PanelReady</dc:creator>'
            "</cp:coreProperties>" % escape(clean("%s: %s" % (title, kind)))),
        "word/_rels/document.xml.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="%s">'
            '<Relationship Id="rId1" Type="%s/styles" Target="styles.xml"/>'
            '<Relationship Id="rId2" Type="%s/footer" Target="footer1.xml"/>'
            '<Relationship Id="rId3" Type="%s/settings" Target="settings.xml"/>'
            "</Relationships>" % (PKG_REL, DOC_REL, DOC_REL, DOC_REL)),
        "word/document.xml": document_xml,
        "word/styles.xml": STYLES,
        "word/settings.xml": SETTINGS,
        "word/footer1.xml": footer(footer_label),
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data.encode("utf-8"))


def main(argv):
    ap = argparse.ArgumentParser(prog="render.py", description="Turn a PanelReady thesis map or revision matrix into a Word document.")
    ap.add_argument("map", help="the thesis map (.defense/thesis-map.md) or the revision matrix (.defense/revisions.md)")
    ap.add_argument("-o", "--out", help="where to write it (default: next to the map, .docx)")
    args = ap.parse_args(argv[1:])
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isfile(args.map):
        sys.exit("%s: file not found. Run the intake first (or, for a revision matrix, record the panel's comments)." % args.map)
    with open(args.map, encoding="utf-8-sig") as f:  # -sig: editors such as Notepad may add a BOM
        md = f.read()
    out = args.out or os.path.splitext(args.map)[0] + ".docx"
    if is_matrix(md):
        title, document_xml = matrix_document(md)
        kind, label = "revision matrix", "Revision matrix"
    else:
        title, document_xml = document(md, os.path.basename(args.map))
        kind, label = "thesis map", "PanelReady thesis map"
    try:
        write_docx(out, title, document_xml, kind, label)
    except PermissionError:
        sys.exit("Could not write %s: it is probably open in Word. Close it and run this again." % out)
    print("wrote %s" % out)
    # Earlier versions wrote an HTML page; remove it so an outdated copy is not opened by mistake.
    old = os.path.splitext(out)[0] + ".html"
    if os.path.isfile(old):
        with open(old, encoding="utf-8", errors="replace") as f:
            ours = "<strong>PanelReady</strong>" in f.read()
        if ours:
            os.remove(old)
            print("removed %s (an older HTML copy of the map)" % old)


if __name__ == "__main__":
    main(sys.argv)
