#!/usr/bin/env python3
"""Turn PanelReady's files into Word documents the student can open, print and share.

Usage: python3 render.py .defense/thesis-map.md [-o .defense/thesis-map.docx]   (Windows: py -3 render.py ...)
       python3 render.py .defense/revisions.md
       python3 render.py .defense/ledger.md [--map .defense/thesis-map.md]
       python3 render.py .defense/answers.md

Standard library only. A thesis map gives two files:
- thesis-map.docx: objectives, fixes and weak spots first, every item with its page, in Word
  headings, so the navigation pane lists every section.
- defense-card.docx: one page for the night before: the contribution, each objective with its
  answer and page, the numbers to know by heart and the limitations to name first.
A revision matrix (a file whose title is "Revision Matrix") becomes the table schools ask for
after a defense: each panel comment, the action taken and the page, grouped by panelist, with a
signature line for each panel member. The ledger becomes progress-report.docx, for the adviser:
readiness per chapter, the fix items still open and the drill list. It needs readiness.py in
this script's folder. The student's saved answers (answers.md) become answers.docx, to read the
night before: the latest SOLID answer per question, in their own words, by chapter. All open in Word, Google Docs, WPS and LibreOffice, on a computer or a
phone. A script writes them, so they cost the AI no tokens beyond this command.
"""
import argparse
import datetime
import os
import re
import sys
import zipfile
from collections import OrderedDict
from xml.sax.saxutils import escape

OPEN_SECTIONS = ("objectives", "fix before the defense", "exposure list")
# An objective's status: answered in a final thesis, planned in a proposal, either in a pre-defense.
# "Not ..." and "partly ..." come first.
STATUS = (("not answered", "no", "Not answered"), ("partial", "partial", "Partial"), ("answered", "ok", "Answered"),
          ("not planned", "no", "Not planned"), ("partly planned", "partial", "Partly planned"), ("planned", "ok", "Planned"))
LOCATOR_HEADERS = ("locator", "where answered", "where planned")
# The defenses before the final one, where some or all objectives have no results yet and the plan is their answer.
STAGE_LABEL = {"proposal": "proposal defense", "pre-defense": "pre-defense"}
STAGE_NOTE = {"proposal": "Research proposal: objectives are traced to the plan.",
              "pre-defense": "Pre-defense: objectives with no results yet are traced to the plan."}
CARD_OBJECTIVES = {"proposal": ("Objectives and how you will answer them", "Plan"),
                   "pre-defense": ("Objectives: the answers so far, and the plan for the rest", "Answer or plan")}
SEVERITY = {"high": "High", "med": "Medium", "low": "Low"}

INK, MUTED, RULE = "0E1525", "5B6472", "D7DCE3"
COLOR = {"ok": "15803D", "partial": "B45309", "no": "B91C1C", "high": "B91C1C", "med": "B45309", "low": MUTED}
WASH = {"ok": "EEF8F1", "partial": "FDF4E7", "no": "FCEFEF", "high": "FCEFEF", "med": "FDF4E7", "low": "F1F3F6"}
HEAD_FILL, FIX_FILL = "F1F3F6", "FCEFEF"
PAGE_W, MARGIN = 11906, 1134  # A4 in twentieths of a point, 2 cm margins
TEXT_W = PAGE_W - 2 * MARGIN
SMALL = 18  # table text, in half-points (9 pt)


def section_xml(margin=MARGIN):
    return ('<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="%d" w:h="16838"/>'
            '<w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" w:header="567" w:footer="567" w:gutter="0"/>'
            "</w:sectPr>" % (PAGE_W, margin, margin, margin, margin))


SECTION_XML = section_xml()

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


def stage_of(meta):
    """The map's Stage: proposal, pre-defense or final (a map with no Stage line, or the template's, is final)."""
    stage = meta.get("stage", "").strip().lower()
    return stage if stage in STAGE_LABEL else "final"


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
    if stage_of(meta) in STAGE_NOTE:
        detail += " " + STAGE_NOTE[stage_of(meta)]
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
    label = defense[:1].upper() + defense[1:]
    if label and not label.lower().endswith("defense"):  # "Final defense", but "Pre-defense"
        label += " defense"
    when = ", ".join(x for x in (label,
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


# ---------------------------------------------------------------- shared by the defense card and the progress report

MAP_ID = re.compile(r"\b([OFRGCNMPLST]\d+)\b")


def section_lines(sections, prefix):
    """The lines of the first section whose title starts with prefix (lower case)."""
    return next((lines for t, lines in sections if t.lower().startswith(prefix)), [])


def records(lines):
    """A map table as [(ID, {lower-case header: cell, "_main": the item's text})], without removed items or template rows."""
    head, body = table_rows(lines)
    if head is None:
        return []
    keys = [h.lower() for h in head]
    out = []
    for r in body:
        item_id = r[0].strip().upper()
        if not MAP_ID.fullmatch(item_id) or any(c.strip().upper().startswith("[REMOVED") for c in r[1:]):
            continue
        rec = dict(zip(keys, r))
        rec["_main"] = r[1] if len(r) > 1 else ""
        out.append((item_id, rec))
    return out


def ids_in(text):
    """Map IDs mentioned in a piece of text, in order, once each."""
    return list(OrderedDict.fromkeys(MAP_ID.findall(text.upper())))


def badge(text, tone, size=SMALL):
    """A coloured label, like the status labels in the map."""
    return run(" %s " % text, bold=True, size=size, color=COLOR[tone], shade=WASH[tone])


def grid(widths, head, rows, align=None, width=TEXT_W):
    """A table from ready-made cell runs. align: {column: "center" or "right"}."""
    align = align or {}
    border = '<w:%s w:val="single" w:sz="4" w:space="0" w:color="%s"/>'
    out = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblBorders>%s%s%s</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
           '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>'
           % (width, border % ("top", RULE), border % ("bottom", RULE), border % ("insideH", RULE)),
           "<w:tblGrid>%s</w:tblGrid>" % "".join('<w:gridCol w:w="%d"/>' % w for w in widths)]

    def cell(w, content, fill, jc):
        shade = '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % fill if fill else ""
        return '<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr>%s</w:tc>' % (w, shade, para(content, after=0, jc=jc))
    out.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>%s</w:tr>' % "".join(
        cell(w, run(h, bold=True, color=MUTED, size=SMALL), HEAD_FILL, align.get(i)) for i, (w, h) in enumerate(zip(widths, head))))
    for r in rows:
        out.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>%s</w:tr>" % "".join(
            cell(w, content, None, align.get(i)) for i, (w, content) in enumerate(zip(widths, r))))
    out.append("</w:tbl>")
    return "".join(out) + para("", after=0)


def page_of(locator):
    """A "Where answered" cell split into the page and the note in brackets after it."""
    m = re.match(r"^(.*?)\s*\((.*)\)\s*$", locator.strip())
    page, note = (m.group(1), m.group(2)) if m else (locator.strip(), "")
    return ("" if page in ("-", "") else page), note


def number_text(rec):
    value, unit = rec.get("value", "").strip(), rec.get("unit", "").strip()
    if not unit or unit == "-":
        return value
    return value + unit if unit.startswith("%") else "%s %s" % (value, unit)


def wrap(body_xml, margin=MARGIN):
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="%s" xmlns:r="%s">'
            "<w:body>%s%s</w:body></w:document>" % (W_NS, R_NS, body_xml, section_xml(margin)))


# ---------------------------------------------------------------- the defense card

CARD_MARGIN = 850  # 1.5 cm
CARD_W = PAGE_W - 2 * CARD_MARGIN
CARD_HEIGHT = 720  # points the card may fill: an A4 page less its margins holds 757, and the estimate runs up to 5% low
# From the fullest card to the leanest: the first whose estimated height fits one page is used. "words" clips long cells.
CARD_LEVELS = (
    {"objectives": 8, "answers": 2, "numbers": 10, "limitations": 4, "contributions": 2, "words": 0},
    {"objectives": 8, "answers": 1, "numbers": 10, "limitations": 4, "contributions": 2, "words": 0},
    {"objectives": 8, "answers": 1, "numbers": 8, "limitations": 3, "contributions": 1, "words": 0},
    {"objectives": 8, "answers": 1, "numbers": 6, "limitations": 3, "contributions": 1, "words": 24},
    {"objectives": 8, "answers": 1, "numbers": 5, "limitations": 2, "contributions": 1, "words": 16},
    {"objectives": 8, "answers": 1, "numbers": 4, "limitations": 2, "contributions": 1, "words": 12},
    {"objectives": 6, "answers": 1, "numbers": 4, "limitations": 2, "contributions": 1, "words": 10},
)


def clip(text, words):
    parts = text.split()
    if not words or len(parts) <= words:
        return text
    short = " ".join(parts[:words]).rstrip(",;:") + "…"
    return short + '"' if text.startswith('"') else short


def sentence(text):
    return text if not text or text.endswith((".", "…", "?", "!")) else text + "."


# Calibri's advance widths in thousandths of an em: lower-case letters, then a default for each kind of character.
CALIBRI = dict(zip("abcdefghijklmnopqrstuvwxyz", (479, 525, 423, 525, 498, 305, 471, 525, 229, 239, 455, 229, 799, 525,
                                                  527, 525, 525, 349, 391, 335, 525, 452, 715, 433, 453, 395)))


def text_width(text, pt):
    """The width of text in points, in Calibri at pt points."""
    return pt * sum(CALIBRI.get(c, 226 if c == " " else 507 if c.isdigit() else 590 if c.isupper()
                                else 260 if c in ".,;:'!()-/|" else 500) for c in text) / 1000


def line_count(text, width, pt, bold=False):
    """How many lines text fills in a column `width` twips wide (cell margins included), wrapped at spaces as Word does."""
    room = (width - 160) / 20 / (1.05 if bold else 1)
    space = text_width(" ", pt)
    lines, used = 1, 0.0
    for word in text.split():
        w = text_width(word, pt)
        if used and used + space + w > room:
            lines, used = lines + 1, 0.0
        used += w + (space if used else 0)
        while used > room:  # a word longer than the line breaks across lines
            lines, used = lines + 1, used - room
    return lines


def text_height(text, width, pt, bold=False):
    return line_count(text, width, pt, bold) * pt * 1.22 * 1.1  # Calibri's line height, at the styles' spacing of 1.1


MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def iso_date(text):
    """The first YYYY-MM-DD date in text, or None."""
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text or "")
    try:
        return datetime.date(*map(int, m.groups())) if m else None
    except ValueError:
        return None


def long_date(d):
    return "%s %d %s %d" % (WEEKDAYS[d.weekday()], d.day, MONTHS[d.month - 1], d.year)


def ledger_defense(folder):
    """The Defense date line of the ledger next to the map, for the card; None if there is none."""
    path = os.path.join(folder, "ledger.md")
    if not os.path.isfile(path):
        return None
    m = re.search(r"^[-*\s]*Defense date:\**\s*(.*)$", read_md(path), re.M | re.I)
    return iso_date(m.group(1)) if m else None


def card_heading(text):
    return para(run(text), style="Heading2", keep_next=True, before=200, after=60)


class Card:
    """The card's parts in Word XML, with a running estimate of their height in points."""

    HEADING = 28.5  # a Heading2 with its spacing

    def __init__(self):
        self.xml, self.height = [], 0.0

    def add(self, xml, height):
        self.xml.append(xml)
        self.height += height

    def table(self, widths, head, rows, align):
        """rows: [(runs, plain text)] per cell."""
        self.add(grid(widths, head, [[r for r, _ in row] for row in rows], align, CARD_W),
                 15.6 + 13.5 + sum(max(text_height(t, w, 9) for w, (_, t) in zip(widths, row)) + 4 for row in rows))


def card_data(md):
    """What the card can hold, most important first in each list."""
    _, sections = parse(md)
    meta = meta_dict(section_lines(sections, "meta"))
    items = OrderedDict()
    for _, lines in sections:
        for item_id, rec in records(lines):
            items.setdefault(item_id, rec)
    objectives = records(section_lines(sections, "objectives"))
    fixes = records(section_lines(sections, "fix before"))
    exposure = [i for text, _ in list_items(section_lines(sections, "exposure")) for i in ids_in(text)]
    stage = stage_of(meta)

    rows = []
    for oid, rec in objectives:
        ids = [i for i in ids_in(rec.get("answered by", rec.get("planned in", ""))) if i in items]
        # The answer: the claims that answer the objective, or else its numbers.
        answer = [items[i]["_main"] for i in ids if i[0] == "C"]
        answer = answer or ["%s: %s" % (items[i].get("meaning", ""), number_text(items[i])) for i in ids if i[0] == "N"]
        if stage in STAGE_LABEL:  # with no results yet, the plan is the answer. In a final thesis, a method is not one.
            answer = answer or [items[i]["_main"] for i in ids]
        page, note = page_of(rec.get("where answered", rec.get("where planned", "")))
        status = rec.get("status", "").strip().lower()
        mark = next(((text, tone) for word, tone, text in STATUS if re.match(re.escape(word) + r"\b", status)), None)
        # Mark what is not answered. In a pre-defense, also mark a planned objective: its plan is not a result.
        shown = mark and (mark[1] != "ok" or (stage == "pre-defense" and mark[0] == "Planned"))
        rows.append({"id": oid, "text": rec["_main"], "answer": answer, "page": page, "note": note,
                     "mark": mark if shown else None})

    numbers = [i for i in items if i[0] == "N"]
    fix_of = OrderedDict()
    for fid, rec in fixes:
        for nid in ids_in(rec.get("map ids", "")):
            fix_of.setdefault(nid, []).append(fid)
    # Numbers that answer objectives first, then those in a fix item or a weak spot, then the rest of the map.
    wanted = [i for _, rec in objectives for i in ids_in(rec.get("answered by", rec.get("planned in", "")))]
    wanted += list(fix_of) + exposure + numbers
    limitations = [i for i in items if i[0] == "L"]
    return {
        "meta": meta, "items": items, "stage": stage, "objectives": rows, "fixes": fixes, "fix_of": fix_of,
        "numbers": numbers, "number_rank": [i for i in OrderedDict.fromkeys(wanted) if i in numbers],
        # Limitations in the ranked weak spots are the ones a panelist is likeliest to raise: name those first.
        "limitations": [i for i in OrderedDict.fromkeys(exposure + limitations) if i in limitations],
        "contributions": [rec for i, rec in items.items() if i[0] == "G" and "contribution" in rec.get("kind", "").lower()],
    }


def card_layout(data, limit, source_name):
    items, words, small, muted = data["items"], limit["words"], {"size": SMALL}, {"color": MUTED, "size": SMALL}
    card = Card()
    title = data["meta"].get("title", "Thesis map")
    facts = [f for f in (data["meta"].get("version", ""), STAGE_LABEL.get(data["stage"], "")) if f]
    intro = "Read it the night before. Every item comes from your thesis map, with its page%s." % (
        " (map %s)" % ", ".join(facts) if facts else "")
    kicker = "DEFENSE CARD" + (" · " + long_date(data["defense"]).upper() if data.get("defense") else "")
    card.add(para(run(kicker, bold=True, color=MUTED, size=16), after=0), 10.4)
    card.add(para(runs(title, bold=True, size=26), after=40), text_height(title, CARD_W, 13, bold=True) + 2)
    card.add(para(run(intro, **muted), after=0), text_height(intro, CARD_W, 9))

    # The contribution in the thesis's own words: the Chair's "your contribution in one sentence".
    card.add(card_heading("Your contribution"), Card.HEADING)
    if data["contributions"]:
        for rec in data["contributions"][:limit["contributions"]]:
            text = clip(rec["_main"], words and words * 2)
            card.add(para(runs(text, size=22) + run("  " + rec.get("locator", ""), **muted), after=60),
                     text_height(text + "  " + rec.get("locator", ""), CARD_W, 11) + 3)
    else:
        text = (" Your thesis states no contribution. Prepare one sentence: what does your study add that the studies "
                "in Chapter 2 do not?")
        card.add(para(badge("Not stated", "no") + run(text, **small), after=60), text_height("Not stated" + text, CARD_W, 9) + 3)

    heading, answer_head = CARD_OBJECTIVES.get(data["stage"], ("Objectives and their answers", "Answer"))
    card.add(card_heading(heading), Card.HEADING)
    shown = data["objectives"][:limit["objectives"]]
    if shown:
        rows = []
        for o in shown:
            answer = clip("; ".join(o["answer"][:limit["answers"]]), words)
            note = " (%s)" % clip(o["note"], words) if o["note"] else ""
            mark = o["mark"]
            cell = (badge(mark[0], mark[1]) + run(" ", **small) if mark else "") + runs(answer, **small)
            cell += run(note, italic=True, color=MUTED, size=SMALL) if note else ""
            text = clip(o["text"], words)
            rows.append([(run(o["id"] + " ", bold=True, **muted) + runs(text, **small), o["id"] + " " + text),
                         (cell, (mark[0] + " " if mark else "") + answer + note), (run(o["page"], **muted), o["page"])])
        card.table([3300, CARD_W - 5000, 1700], ["Objective", answer_head, "Page"], rows,
                   {2: "right"})
        if len(data["objectives"]) > len(shown):
            card.add(para(run("And %d more objectives in thesis-map.docx." % (len(data["objectives"]) - len(shown)),
                              italic=True, **muted), after=0), 11.6)
    else:
        card.add(para(run("No objectives in the map.", italic=True, **muted)), 17.6)

    chosen = set(data["number_rank"][:limit["numbers"]])
    if chosen:
        card.add(card_heading("Numbers to know by heart"), Card.HEADING)
        rows = []
        for nid in [i for i in data["numbers"] if i in chosen]:  # in the map's order, which follows the thesis
            rec, flags = items[nid], data["fix_of"].get(nid, [])
            meaning = clip(rec.get("meaning", ""), words)
            what = runs(meaning, **small) + "".join(run(" ", **small) + badge("Check " + fid, "no") for fid in flags)
            rows.append([(run(number_text(rec), bold=True, size=SMALL), number_text(rec)),
                         (what, meaning + "".join(" Check " + f for f in flags)),
                         (run(rec.get("locator", ""), **muted), rec.get("locator", ""))])
        card.table([2100, CARD_W - 3800, 1700], ["Number", "What it is", "Page"], rows, {2: "right"})
        for fid, rec in data["fixes"]:
            if any(fid in data["fix_of"].get(n, []) for n in chosen):
                problem = clip(rec["_main"], words)
                evidence = ": " + clip(rec["evidence"], words) if rec.get("evidence") else ""
                tail = sentence(problem + evidence)[len(problem + evidence):] + " Correct it, or be ready to say so before the panel does."
                card.add(para(badge(fid, "no") + run(" ", **small) + runs(problem, **small) + run(evidence + tail, **muted),
                              after=40), text_height(fid + " " + problem + evidence + tail, CARD_W, 9) + 2)

    card.add(card_heading("Limitations to name first"), Card.HEADING)
    if data["limitations"]:
        card.add(para(run("Say these yourself, before a panelist raises them.", **muted), after=60), 14.6)
        rows = [[(runs(clip(items[i]["_main"], words), **small), clip(items[i]["_main"], words)),
                 (run(items[i].get("locator", ""), **muted), items[i].get("locator", ""))]
                for i in data["limitations"][:limit["limitations"]]]
        card.table([CARD_W - 1700, 1700], ["Limitation", "Page"], rows, {1: "right"})
    else:
        text = " Your thesis states no limitations. Expect the panel to ask for them."
        card.add(para(badge("None listed", "partial") + run(text, **small)), text_height("None listed" + text, CARD_W, 9) + 6)

    card.add(para(run("Made by PanelReady from %s. Practice material: check each item against your thesis." % source_name,
                      italic=True, color=MUTED, size=16), before=160, after=0), 18.4)
    return title, card


def card_document(md, source_name, defense=None):
    """One page for the night before, from the map alone: what to say first, and what to know by heart."""
    data = card_data(md)
    data["defense"] = defense
    for limit in CARD_LEVELS:
        title, card = card_layout(data, limit, source_name)
        if card.height <= CARD_HEIGHT:
            break
    return title, wrap("".join(card.xml), CARD_MARGIN)


# ---------------------------------------------------------------- the progress report

VERDICT = {"READY": ("Ready", "ok"), "NOT READY": ("Not ready", "no"), "NOT STARTED": ("Not started", "low"),
           "NO HIGH-SEVERITY QUESTIONS YET": ("No high-severity questions yet", "partial")}
PRACTICE = {"solid": ("Solid", "ok"), "shaky": ("Shaky", "partial"), "failed": ("Failed", "no"),
            "stale": ("Practice again: the thesis changed", "partial"), "unasked": ("Not practiced yet", "low"),
            "retired": ("Retired", "low"), "review": ("Review: solid %d days ago", "low")}
DRILL_LIMIT = 10


# ---------------------------------------------------------------- the student's own answers

ANSWER_LINE = re.compile(r"^[-*]\s*(chapter|severity|question|session|answer)\s*:\s*(.*)$", re.I)


def is_answers(md):
    return parse(md)[0].strip().lower().startswith("your answers")


def answer_records(sections):
    """The latest saved answer per question. Each section is headed by its QID, with Chapter, Severity, Question,
    Session and Answer lines; the answer runs to the end of the section. A question saved again later in the file
    replaces the earlier one, so the file can grow by appending."""
    latest = OrderedDict()
    for qid, lines in sections:
        rec, key = {"qid": qid.strip()}, None
        for line in lines:
            m = ANSWER_LINE.match(line.strip())
            if m and key != "answer":
                key = m.group(1).lower()
                rec[key] = m.group(2).strip()
            elif key == "answer":
                rec["answer"] += "\n" + line.rstrip()
        if rec.get("answer", "").strip():
            latest.pop(rec["qid"], None)
            latest[rec["qid"]] = rec
    return list(latest.values())


def changed_since(ledger_path, recs):
    """{QID: "RESET" or "RETIRED"} for each saved answer the thesis changed under after it was given, from the
    ledger next to the answers. Empty without a ledger or readiness.py."""
    if not os.path.isfile(ledger_path):
        return {}
    try:
        import readiness
    except ImportError:
        return {}
    attempts = readiness.parse(ledger_path)["attempts"]
    out = {}
    for rec in recs:
        rows = [a for a in attempts if a["qid"] == rec["qid"]]
        saved = [i for i, a in enumerate(rows) if a["session"] == rec.get("session") and a["grade"] == "SOLID"]
        later = [a["grade"] for a in rows[saved[-1] + 1:] if a["grade"] in readiness.EVENTS] if saved else []
        if later:
            out[rec["qid"]] = later[-1]
    return out


def answers_document(md, changed):
    _, sections = parse(md)
    recs = answer_records(sections)

    def order(rec):
        m = re.search(r"\d+", rec.get("chapter", ""))
        return (int(m.group()) if m else 99, {"high": 0, "med": 1, "low": 2}.get(rec.get("severity", "").lower(), 3))

    out = [para(run("Your answers"), style="Title"),
           para(run("Your own words from answers graded SOLID in practice, the latest for each question. Read them the "
                    "night before to remember what you said, not to recite it.", color=MUTED), after=120)]
    if not recs:
        out.append(para(run("No answers saved yet.", italic=True, color=MUTED)))
    chapter = None
    for rec in sorted(recs, key=order):
        ch = rec.get("chapter", "").strip() or "Other questions"
        if ch != chapter:
            out.append(para(run(re.sub(r"^Ch\s*(\d+)$", r"Chapter \1", ch)), style="Heading1"))
            chapter = ch
        sev = rec.get("severity", "").strip().lower()
        head = (severity_run(sev) if sev in SEVERITY else "") + runs(rec.get("question") or rec["qid"], bold=True)
        out.append(para(head, keep_next=True, before=160, after=60))
        if rec["qid"] in changed:
            note = ("The thesis changed under this question after you gave this answer. Check it against the thesis "
                    "before you rely on it." if changed[rec["qid"]] == "RESET" else
                    "This question was retired after you gave this answer: the thesis no longer has what it asked about.")
            out.append(para(badge("Check again", "partial") + run(" " + note, size=SMALL), keep_next=True, after=60))
        for text in re.split(r"\n\s*\n", rec["answer"].strip()):
            out.append(para(run(" ".join(text.split())), keep_next=True, after=60))
        out.append(para(run("%s · SOLID in session %s" % (rec["qid"], rec.get("session") or "?"), color=MUTED,
                            size=SMALL), after=120))
    return "Your answers", ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="%s" xmlns:r="%s">'
                            "<w:body>%s%s</w:body></w:document>" % (W_NS, R_NS, "".join(out), SECTION_XML))


def is_ledger(md):
    return (parse(md)[0].strip().lower().startswith("defense ledger")
            or re.search(r"^\|\s*QID\s*\|\s*Chapter\s*\|\s*Severity\s*\|", md, re.M | re.I) is not None)


def load_readiness():
    """readiness.py from this script's folder: the report counts readiness exactly as /ledger does."""
    try:
        import readiness
    except ImportError:
        sys.exit("The progress report needs readiness.py in the same folder as render.py. In a chat app, attach "
                 "readiness.py in this chat as well; in an agent, run the render.py in panelready-ledger's scripts folder.")
    return readiness


def countdown_text(rd, questions, defense, today):
    """The defense date, the days left and the pace, in a sentence or two; marks solid questions due for review."""
    c = rd.countdown(questions, defense, today)
    if c["days"] < 0:
        return "Defense: %s. This date has passed; if the defense moved, update it in the ledger." % long_date(defense)
    if c["days"] == 0:
        return "Defense: today, %s." % long_date(defense)
    text = "Defense: %s, %s." % (long_date(defense), "tomorrow" if c["days"] == 1 else "in %d days" % c["days"])
    if not c["questions"]:
        return text + " No question keeps a chapter from ready."
    n = c["questions"]
    return text + (" %d question%s a chapter from ready: at least %d more solid answer%s, about %d a day."
                   % (n, "s keep" if n != 1 else " keeps", c["answers"], "s" if c["answers"] != 1 else "", c["per_day"]))


def report_document(ledger_path, map_md, map_name, today):
    rd = load_readiness()
    led = rd.parse(ledger_path)
    questions = rd.build_questions(led["bank"], led["attempts"], rd.parse_date(led["defense"]))
    _, sections = parse(map_md or "")
    meta = meta_dict(section_lines(sections, "meta"))
    title = meta.get("title", "")

    out = [para(run("Defense progress report"), style="Title")]
    if title:
        out.append(para(runs(title, bold=True), after=40))
    facts = [x for x in ("Map %s" % meta["version"] if meta.get("version") else "",
                         STAGE_LABEL.get(stage_of(meta), ""), today.isoformat()) if x]
    out.append(para(run(" · ".join(facts), color=MUTED), after=120))

    graded = [a for a in led["attempts"] if a["grade"] in rd.GRADES]
    sessions = list(OrderedDict.fromkeys(a["session"] for a in graded))
    dates = sorted(s[:10] for s in sessions if re.match(r"\d{4}-\d{2}-\d{2}", s))
    chapters = rd.chapter_rows(questions, led["chapters"])
    if graded:
        counts = {g: sum(1 for a in graded if a["grade"] == g) for g in ("SOLID", "SHAKY", "FAILED")}
        span = (" (%s)" % dates[0] if dates[0] == dates[-1] else " (%s to %s)" % (dates[0], dates[-1])) if dates else ""
        summary = ("Practice so far: %d session%s%s, %d answer%s graded: %d solid, %d shaky, %d failed."
                   % (len(sessions), "" if len(sessions) == 1 else "s", span, len(graded), "" if len(graded) == 1 else "s",
                      counts["SOLID"], counts["SHAKY"], counts["FAILED"]))
    else:
        summary = "No answers graded yet: the questions below come from the weak spots PanelReady found in the thesis."
    ready = sum(1 for *_, v in chapters if v == "READY")
    out.append(para(run(summary)))
    if chapters:
        out.append(para(run("Chapters ready: %d of %d." % (ready, len(chapters)), bold=True)))
    defense = iso_date(led["defense"])
    if defense:
        out.append(para(run(countdown_text(rd, questions, defense, today))))

    out.append(para(run("Readiness by chapter"), style="Heading1"))
    if chapters:
        rows = []
        for name, n, c, verdict in chapters:
            text, tone = VERDICT[verdict]
            rows.append([run(name, size=SMALL)] + [run(str(x), size=SMALL) for x in
                                                   (n, c["solid"], c["shaky"], c["failed"], c["stale"] + c["unasked"])]
                        + [badge(text, tone)])
        out.append(grid([1700, 1100, 900, 900, 900, 1300, TEXT_W - 6800], ["Chapter", "Questions", "Solid", "Shaky",
                                                                            "Failed", "To practice", "Readiness"],
                        rows, {i: "center" for i in range(1, 6)}))
    else:
        out.append(para(run("No questions in the ledger yet.", italic=True, color=MUTED)))
    out.append(para(run("A chapter is ready when each of its high-severity questions was answered solidly on two "
                        "different days and no question in it failed. To practice: questions not practiced yet, and "
                        "questions to practice again because the thesis changed under them.", color=MUTED, size=SMALL)))

    fixes = records(section_lines(sections, "fix before"))
    out.append(para(run("Errors to fix before the defense" + (" (%d still open)" % len(fixes) if fixes else ""),
                        color=COLOR["no"] if fixes else None), style="Heading1"))
    if map_md is None:
        out.append(para(run("No thesis map was found next to the ledger, so this list is missing. Make the report again "
                            "with --map.", italic=True, color=MUTED)))
    elif not fixes:
        out.append(para(run("None. The latest thesis map (%s) lists no figures that do not add up and no statements that "
                            "contradict each other." % map_name, color=MUTED)))
    else:
        out.append(para(run("Errors inside the thesis that a panelist can catch on the spot. The student should correct "
                            "them before the defense or be ready to acknowledge them.", color=MUTED, size=SMALL)))
        rows = []
        for fid, rec in fixes:
            asked = [questions[q]["status"] for q, b in led["bank"].items() if fid in b["map_ids"] and q in questions]
            text, tone = PRACTICE[asked[0]] if asked else ("Not in the question bank", "low")
            rows.append([run(rec.get("locator", ""), color=MUTED, size=SMALL),
                         run(fid + " ", bold=True, color=MUTED, size=SMALL) + runs(rec["_main"], size=SMALL),
                         runs(rec.get("evidence", ""), size=SMALL), badge(text, tone)])
        out.append(grid([1500, 3200, TEXT_W - 1500 - 3200 - 1900, 1900], ["Page", "Problem", "Evidence", "Practice"], rows,
                        {0: "right"}))

    drill = rd.drill_list(questions)
    out.append(para(run("What to drill next"), style="Heading1"))
    if drill:
        rows = []
        for n, (qid, q) in enumerate(drill[:DRILL_LIMIT], 1):
            status = rd.drill_status(q)
            text, tone = PRACTICE[status]
            if status == "shaky" and q["rows"][-1][1] == "SOLID":
                text = "Solid once: needs a second session"
            elif status == "review":
                text = text % (today - q["last"]).days
            question = led["bank"][qid]["question"] if qid in led["bank"] else q["topic"]
            rows.append([run(str(n), color=MUTED, size=SMALL), run(q["chapter"], size=SMALL), runs(question, size=SMALL),
                         badge(SEVERITY[q["severity"]], q["severity"]), badge(text, tone)])
        out.append(grid([500, 900, TEXT_W - 500 - 900 - 1000 - 2300, 1000, 2300],
                        ["No.", "Chapter", "Question", "Severity", "Status"], rows))
        if len(drill) > DRILL_LIMIT:
            out.append(para(run("And %d more in the ledger." % (len(drill) - DRILL_LIMIT), italic=True, color=MUTED)))
        review = any(rd.drill_status(q) == "review" for _, q in drill)
        out.append(para(run("Failed first, then no valid answer yet, then shaky, then solid ones not practiced for two "
                            "weeks; higher severity first." if review else "Failed questions first, then questions with "
                            "no valid answer yet, then shaky ones; higher severity first.", color=MUTED, size=SMALL)))
    else:
        out.append(para(run("Nothing left to drill: every question was answered solidly on two different days.",
                            color=MUTED)))

    out.append(para(run("Made by PanelReady from %s%s on %s. Readiness means the student's practice answers are "
                        "consistent with the thesis. It does not predict the defense."
                        % (os.path.basename(ledger_path), " and " + map_name if map_md is not None else "", today.isoformat()),
                        italic=True, color=MUTED), before=360))
    return title or "Defense progress report", wrap("".join(out))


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


def save(path, title, document_xml, kind, footer_label):
    try:
        write_docx(path, title, document_xml, kind, footer_label)
    except PermissionError:
        sys.exit("Could not write %s: it is probably open in Word. Close it and run this again." % path)
    print("wrote %s" % path)


def read_md(path):
    with open(path, encoding="utf-8-sig") as f:  # -sig: editors such as Notepad may add a BOM
        return f.read()


def main(argv):
    ap = argparse.ArgumentParser(prog="render.py", description="Turn a PanelReady thesis map, revision matrix, ledger or saved answers into Word documents.")
    ap.add_argument("source", metavar="file", help="the thesis map (.defense/thesis-map.md), the revision matrix "
                    "(.defense/revisions.md), the ledger (.defense/ledger.md) or the saved answers (.defense/answers.md)")
    ap.add_argument("-o", "--out", help="where to write it (default: next to the file, .docx)")
    ap.add_argument("--map", help="with the ledger: the thesis map that lists the fix items (default: thesis-map.md next to the ledger)")
    ap.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today(),
                    help="with the ledger: count the days to the defense from this date (YYYY-MM-DD) instead of today")
    args = ap.parse_args(argv[1:])
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isfile(args.source):
        sys.exit("%s: file not found. Run the intake first (or, for a revision matrix, record the panel's comments)." % args.source)
    md = read_md(args.source)
    folder = os.path.dirname(args.source)
    if is_matrix(md):
        title, document_xml = matrix_document(md)
        save(args.out or os.path.splitext(args.source)[0] + ".docx", title, document_xml, "revision matrix", "Revision matrix")
        return
    if is_answers(md):
        changed = changed_since(os.path.join(folder, "ledger.md"), answer_records(parse(md)[1]))
        title, document_xml = answers_document(md, changed)
        save(args.out or os.path.splitext(args.source)[0] + ".docx", title, document_xml, "your answers",
             "PanelReady: your answers")
        return
    if is_ledger(md):
        map_path = args.map or os.path.join(folder, "thesis-map.md")
        map_md = read_md(map_path) if os.path.isfile(map_path) else None
        if map_md is None:
            print("note: %s not found, so the report leaves out the fix items" % map_path, file=sys.stderr)
        title, document_xml = report_document(args.source, map_md, os.path.basename(map_path), args.today)
        save(args.out or os.path.join(folder, "progress-report.docx"), title, document_xml, "progress report",
             "PanelReady progress report")
        return
    out = args.out or os.path.splitext(args.source)[0] + ".docx"
    title, document_xml = document(md, os.path.basename(args.source))
    save(out, title, document_xml, "thesis map", "PanelReady thesis map")
    title, document_xml = card_document(md, os.path.basename(args.source), ledger_defense(folder))
    save(os.path.join(os.path.dirname(out), "defense-card.docx"), title, document_xml, "defense card", "PanelReady defense card")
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
