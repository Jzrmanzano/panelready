#!/usr/bin/env python3
"""Convert a .docx thesis or a .pptx slide deck to Markdown that keeps its structure.

Usage: python3 extract.py <file.docx|file.pptx> [-o out.md]   (Windows: py -3 extract.py ...)

Standard library only. It keeps what locators need:
- .docx: headings with their automatic numbering (e.g. "1.5 Scope"), captions,
  tables, list items and footnotes. Deleted tracked changes are left out.
- .pptx: one section per slide in presentation order, with the title, bullet levels,
  tables, chart data, picture alt text and speaker notes.
Old .doc and .ppt files are not supported: save them as .docx or .pptx (or PDF) first.
"""
import os
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def q(tag):
    prefix, name = tag.split(":")
    return "{%s}%s" % (NS[prefix], name)


def walk(el):
    """Yield el and its descendants, skipping mc:Fallback copies of the same content."""
    yield el
    for child in el:
        if child.tag != q("mc:Fallback"):
            yield from walk(child)


def read_xml(z, name):
    try:
        return ET.fromstring(z.read(name))
    except KeyError:
        return None


def rels(z, part):
    """Map relationship id -> target part path for a part such as ppt/slides/slide1.xml."""
    folder, base = posixpath.split(part)
    root = read_xml(z, posixpath.join(folder, "_rels", base + ".rels"))
    out = {}
    if root is not None:
        for rel in root.findall(q("pr:Relationship")):
            if rel.get("TargetMode") == "External":
                continue
            out[rel.get("Id")] = posixpath.normpath(posixpath.join(folder, rel.get("Target")))
    return out


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


def md_table(rows):
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not rows:
        return []
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(cell(c) for c in rows[0]) + " |", "|" + "---|" * width]
    lines += ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows[1:]]
    return lines


# ---------------------------------------------------------------- docx

def to_roman(n):
    out = ""
    for value, sym in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                       (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= value:
            out, n = out + sym, n - value
    return out


def to_letter(n):
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def fmt_number(n, fmt):
    if fmt in ("upperRoman", "lowerRoman"):
        s = to_roman(n)
        return s if fmt == "upperRoman" else s.lower()
    if fmt in ("upperLetter", "lowerLetter"):
        s = to_letter(n)
        return s if fmt == "upperLetter" else s.lower()
    if fmt == "decimalZero":
        return "%02d" % n
    return str(n)


class Docx:
    def __init__(self, z):
        self.z = z
        self.styles = {}
        root = read_xml(z, "word/styles.xml")
        if root is not None:
            for st in root.findall(q("w:style")):
                sid = st.get(q("w:styleId"))
                name_el, based = st.find(q("w:name")), st.find(q("w:basedOn"))
                ppr = st.find(q("w:pPr"))
                self.styles[sid] = {
                    "name": (name_el.get(q("w:val")) if name_el is not None else sid or "").lower(),
                    "based": based.get(q("w:val")) if based is not None else None,
                    "outline": self._val(ppr, "w:outlineLvl"),
                    "num": self._numpr(ppr),
                }
        self.abstract, self.nums, self.counters, self.started = {}, {}, {}, set()
        root = read_xml(z, "word/numbering.xml")
        if root is not None:
            for an in root.findall(q("w:abstractNum")):
                levels = {}
                for lvl in an.findall(q("w:lvl")):
                    levels[int(lvl.get(q("w:ilvl")))] = {
                        "start": int(self._val(lvl, "w:start") or 1),
                        "fmt": self._val(lvl, "w:numFmt") or "decimal",
                        "text": self._val(lvl, "w:lvlText") or "",
                        "style": self._val(lvl, "w:pStyle"),
                        "legal": lvl.find(q("w:isLgl")) is not None,
                    }
                self.abstract[an.get(q("w:abstractNumId"))] = levels
            for num in root.findall(q("w:num")):
                overrides = {}
                for ov in num.findall(q("w:lvlOverride")):
                    start = self._val(ov, "w:startOverride")
                    if start is not None:
                        overrides[int(ov.get(q("w:ilvl")))] = int(start)
                self.nums[num.get(q("w:numId"))] = (self._val(num, "w:abstractNumId"), overrides)

    @staticmethod
    def _val(parent, tag):
        if parent is None:
            return None
        el = parent.find(q(tag))
        return el.get(q("w:val")) if el is not None else None

    def _numpr(self, ppr):
        if ppr is None or ppr.find(q("w:numPr")) is None:
            return None
        np_ = ppr.find(q("w:numPr"))
        ilvl = self._val(np_, "w:ilvl")
        return (self._val(np_, "w:numId"), int(ilvl) if ilvl is not None else None)

    def _style_chain(self, sid):
        seen = set()
        while sid and sid in self.styles and sid not in seen:
            seen.add(sid)
            yield sid, self.styles[sid]
            sid = self.styles[sid]["based"]

    def heading_level(self, ppr, sid):
        outline = self._val(ppr, "w:outlineLvl")
        for _, st in self._style_chain(sid):
            if outline is not None:
                break
            outline = st["outline"]
            m = re.match(r"heading (\d)$", st["name"])
            if outline is None and m:
                return int(m.group(1))
            if st["name"] == "title":
                return 1
        if outline is not None and int(outline) < 9:
            return int(outline) + 1
        return 0

    def number(self, ppr, sid):
        num = self._numpr(ppr)
        for style_id, st in self._style_chain(sid):
            if num is not None:
                break
            if st["num"] is not None:
                num = (st["num"][0], st["num"][1])
                if num[1] is None:  # level linked to the style in numbering.xml
                    abs_id = self.nums.get(num[0], (None, {}))[0]
                    match = [i for i, l in self.abstract.get(abs_id, {}).items() if l["style"] == style_id]
                    num = (num[0], match[0] if match else 0)
        if num is None or num[0] in (None, "0") or num[0] not in self.nums:
            return None, False
        num_id, ilvl = num[0], num[1] or 0
        abs_id, overrides = self.nums[num_id]
        levels = self.abstract.get(abs_id, {})
        if ilvl not in levels:
            return None, False
        count = self.counters.setdefault(abs_id, {})
        if ilvl in overrides and (num_id, ilvl) not in self.started:
            self.started.add((num_id, ilvl))
            count[ilvl] = overrides[ilvl]
        else:
            count[ilvl] = count[ilvl] + 1 if ilvl in count else levels[ilvl]["start"]
        for deeper in [k for k in count if k > ilvl]:
            del count[deeper]
        for upper in range(ilvl):
            if upper not in count and upper in levels:
                count[upper] = levels[upper]["start"]
        lvl = levels[ilvl]
        if lvl["fmt"] == "bullet":
            return None, True
        if lvl["fmt"] == "none":
            return None, False

        def sub(m):
            k = int(m.group(1)) - 1
            fmt = "decimal" if lvl["legal"] else levels.get(k, {}).get("fmt", "decimal")
            return fmt_number(count.get(k, 1), fmt)
        return re.sub(r"%(\d)", sub, lvl["text"]).strip(), False

    def text(self, el):
        parts = []
        for node in walk(el):
            tag = node.tag
            if tag in (q("w:t"), q("m:t")):
                parts.append(node.text or "")
            elif tag in (q("w:tab"), q("w:br"), q("w:cr")):
                parts.append(" ")
            elif tag == q("w:noBreakHyphen"):
                parts.append("-")
            elif tag == q("w:footnoteReference"):
                parts.append("[^%s]" % node.get(q("w:id")))
        return re.sub(r"[ \t]+", " ", "".join(parts)).strip()

    def paragraph(self, p):
        ppr = p.find(q("w:pPr"))
        sid = self._val(ppr, "w:pStyle")
        text = self.text(p)
        label, bullet = self.number(ppr, sid)
        if not text:
            return []
        level = self.heading_level(ppr, sid)
        if label:
            text = label + " " + text
        if level:
            return ["", "#" * min(level, 6) + " " + text, ""]
        names = [st["name"] for _, st in self._style_chain(sid)]
        if "caption" in names:
            return ["", "*" + text + "*", ""]
        ilvl = (self._numpr(ppr) or (None, 0))[1] or 0
        if bullet:
            return ["  " * ilvl + "- " + text]
        if label:
            return ["  " * ilvl + text]
        return ["", text, ""]

    def table(self, tbl):
        rows = []
        for tr in tbl.findall(q("w:tr")):
            row = []
            for tc in tr.findall(q("w:tc")):
                tcpr = tc.find(q("w:tcPr"))
                merged = tcpr is not None and tcpr.find(q("w:vMerge")) is not None \
                    and tcpr.find(q("w:vMerge")).get(q("w:val")) in (None, "continue")
                row.append("" if merged else " ".join(self.text(p) for p in tc.iter(q("w:p")) if self.text(p)))
                span = self._val(tcpr, "w:gridSpan")
                row += [""] * (int(span) - 1 if span else 0)
            rows.append(row)
        return [""] + md_table(rows) + [""]

    def block(self, el):
        if el.tag == q("w:p"):
            return self.paragraph(el)
        if el.tag == q("w:tbl"):
            return self.table(el)
        if el.tag == q("w:sdt"):
            content = el.find(q("w:sdtContent"))
            return [line for child in (content if content is not None else []) for line in self.block(child)]
        return []

    def convert(self):
        body = read_xml(self.z, "word/document.xml").find(q("w:body"))
        lines = [line for child in body for line in self.block(child)]
        notes = read_xml(self.z, "word/footnotes.xml")
        if notes is not None:
            items = [(fn.get(q("w:id")), self.text(fn)) for fn in notes.findall(q("w:footnote"))
                     if fn.get(q("w:type")) in (None, "normal")]
            items = [(i, t) for i, t in items if t]
            if items:
                lines += ["", "## Footnotes", ""] + ["[^%s]: %s" % (i, t) for i, t in items]
        return lines


# ---------------------------------------------------------------- pptx

SKIP_PLACEHOLDERS = {"dt", "sldNum", "ftr", "sldImg", "hdr"}


def a_text(el):
    parts = []
    for node in walk(el):
        if node.tag == q("a:t"):
            parts.append(node.text or "")
        elif node.tag == q("a:br"):
            parts.append(" ")
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def placeholder(sp):
    ph = sp.find(".//" + q("p:ph"))
    return None if ph is None else ph.get("type", "body")


def chart_lines(z, part):
    root = read_xml(z, part)
    if root is None:
        return []
    title = root.find(".//" + q("c:title"))
    lines = ["Chart" + (": " + a_text(title) if title is not None and a_text(title) else "")]

    def points(el):
        if el is None:
            return [], None
        fmt = el.find(".//" + q("c:formatCode"))
        pts = sorted(((int(pt.get("idx")), pt.findtext(q("c:v"))) for pt in el.iter(q("c:pt"))), key=lambda t: t[0])
        return [v for _, v in pts], (fmt.text if fmt is not None else None)

    for ser in root.iter(q("c:ser")):
        name = ser.find(q("c:tx"))
        name = (name.findtext(".//" + q("c:v")) if name is not None else None) or "Series"
        cats, _ = points(ser.find(q("c:cat")) if ser.find(q("c:cat")) is not None else ser.find(q("c:xVal")))
        vals, fmt = points(ser.find(q("c:val")) if ser.find(q("c:val")) is not None else ser.find(q("c:yVal")))
        shown = []
        for i, v in enumerate(vals):
            if fmt and "%" in fmt:
                try:
                    v = ("%g" % (float(v) * 100)) + "%"
                except ValueError:
                    pass
            label = cats[i] if i < len(cats) else str(i + 1)
            shown.append("%s = %s" % (label, v))
        lines.append("- %s: %s" % (name, ", ".join(shown)))
    return lines


def shape_lines(z, el, slide_rels):
    out = []
    for sh in el:
        if sh.tag == q("p:grpSp"):
            out += shape_lines(z, sh, slide_rels)
        elif sh.tag == q("p:sp"):
            kind = placeholder(sh)
            body = sh.find(q("p:txBody"))
            if kind in SKIP_PLACEHOLDERS or kind in ("title", "ctrTitle") or body is None:
                continue
            for para in body.findall(q("a:p")):
                text = a_text(para)
                if text:
                    ppr = para.find(q("a:pPr"))
                    lvl = int(ppr.get("lvl", "0")) if ppr is not None else 0
                    out.append("  " * lvl + "- " + text)
        elif sh.tag == q("p:graphicFrame"):
            tbl = sh.find(".//" + q("a:tbl"))
            chart = sh.find(".//" + q("c:chart"))
            if tbl is not None:
                rows = [[a_text(tc) for tc in tr.findall(q("a:tc"))] for tr in tbl.findall(q("a:tr"))]
                out += [""] + md_table(rows) + [""]
            elif chart is not None and chart.get(q("r:id")) in slide_rels:
                out += [""] + chart_lines(z, slide_rels[chart.get(q("r:id"))]) + [""]
        elif sh.tag == q("p:pic"):
            pr = sh.find(".//" + q("p:cNvPr"))
            alt = (pr.get("descr") or pr.get("title") or "").strip() if pr is not None else ""
            out.append("[Picture: %s]" % alt if alt else "[Picture without alt text: check it by eye]")
    return out


def convert_pptx(z):
    pres = "ppt/presentation.xml"
    pres_rels = rels(z, pres)
    lines = []
    ids = read_xml(z, pres).find(q("p:sldIdLst"))
    for n, sld in enumerate(ids if ids is not None else [], 1):
        part = pres_rels.get(sld.get(q("r:id")))
        root = read_xml(z, part) if part else None
        if root is None:
            continue
        slide_rels = rels(z, part)
        tree = root.find(".//" + q("p:spTree"))
        title = ""
        for sp in tree.iter(q("p:sp")):
            if placeholder(sp) in ("title", "ctrTitle"):
                title = a_text(sp)
                break
        lines += ["", "## Slide %d%s" % (n, ": " + title if title else ""), ""]
        lines += shape_lines(z, tree, slide_rels)
        notes_part = next((t for t in slide_rels.values() if "notesSlide" in t), None)
        notes = read_xml(z, notes_part) if notes_part else None
        if notes is not None:
            text = " ".join(a_text(sp) for sp in notes.iter(q("p:sp"))
                            if placeholder(sp) == "body" and a_text(sp))
            if text:
                lines += ["", "Notes: " + text]
    return lines


# ---------------------------------------------------------------- main

def convert(path):
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        sys.exit("%s is not a .docx or .pptx file. Old .doc/.ppt files: save as .docx/.pptx or PDF first." % path)
    names = set(z.namelist())
    if "word/document.xml" in names:
        body = Docx(z).convert()
    elif "ppt/presentation.xml" in names:
        body = convert_pptx(z)
    else:
        sys.exit("%s is not a Word or PowerPoint file." % path)
    lines = ["# " + os.path.basename(path), ""] + body
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"
    return text


def main(argv):
    if len(argv) not in (2, 4) or (len(argv) == 4 and argv[2] != "-o"):
        sys.exit("usage: extract.py <file.docx|file.pptx> [-o out.md]")
    text = convert(argv[1])
    if len(argv) == 4:
        os.makedirs(os.path.dirname(os.path.abspath(argv[3])), exist_ok=True)
        with open(argv[3], "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote %s" % argv[3])
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(text)


if __name__ == "__main__":
    main(sys.argv)
