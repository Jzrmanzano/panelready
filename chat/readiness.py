#!/usr/bin/env python3
"""Compute per-question status and per-chapter readiness from a PanelReady ledger.

Usage: python3 readiness.py .defense/ledger.md [--map .defense/thesis-map.md]
       (Windows: py -3 readiness.py ...)

The ledger has a "Chapters:" line, a Questions table (QID | Chapter | Severity |
Map IDs | Question) and an Attempts table (QID | Chapter | Severity | Topic |
Session | Grade | Labels | Member). Tables are found by their header row, so
older ledgers (no Questions table, or no Labels and Member columns) still work.

- A registered question with no attempts is "unasked"; a high-severity one
  keeps its chapter NOT READY.
- A chapter on the Chapters line with no questions is NOT STARTED.
- Labels (the answer check's labels, e.g. NUMBER-MISMATCH) that recur across
  answers are reported as patterns; the Member column gives a table per member.
- With --map, it also reports which thesis map items were never asked about.
"""
import argparse
import os
import re
import sys
from collections import Counter, OrderedDict

GRADES = {"SOLID", "SHAKY", "FAILED"}
EVENTS = {"RESET", "RETIRED"}
SEVERITIES = {"high", "med", "low"}
LABELS = ["CONTRADICTS", "NUMBER-MISMATCH", "UNSUPPORTED", "OVERCLAIM", "OUTSIDE-THESIS", "EVASION"]
NO_LABEL = {"", "-", "NONE", "SUPPORTED"}
ATTEMPT_COLS = ["qid", "chapter", "severity", "topic", "session", "grade"]
OPTIONAL_COLS = ["labels", "member"]  # newer columns, in this order; older ledgers lack them
QUESTION_COLS = ["qid", "chapter", "severity", "map ids", "question"]
MAP_BLOCKS = [("O", "Objectives"), ("F", "Fix items"), ("R", "Related studies"), ("G", "Gap and contribution"),
              ("C", "Claims"), ("N", "Numbers"), ("M", "Method decisions"), ("P", "Plan"), ("L", "Limitations"),
              ("S", "Scope exclusions"), ("T", "Terms")]  # P: a proposal's timeline, budget, resources and access
SEV_ORDER = {"high": 0, "med": 1, "low": 2}


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def split_row(line):
    """Cells of a Markdown table row. An escaped pipe (\\|) stays inside its cell."""
    cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return [c.strip().replace("\\|", "|") for c in cells]


def chapter_key(name):
    """'Chapter 3', 'Ch. 3' and 'ch3' all group with 'Ch3'."""
    return re.sub(r"^(chapter|ch\.?)\s*", "ch", name.strip(), flags=re.I).lower()


def is_attempts_header(header):
    extra = header[len(ATTEMPT_COLS):]
    return (header[:len(ATTEMPT_COLS)] == ATTEMPT_COLS and len(set(extra)) == len(extra)
            and all(c in OPTIONAL_COLS for c in extra))


def parse_labels(cell, n, unknown):
    """None when nothing was recorded (an empty cell); otherwise the flagged labels."""
    if not cell.strip():
        return None
    found = []
    for token in re.split(r"[,;]+", cell):
        label = re.sub(r"\s+", "-", token.strip().strip("`*").strip()).upper()
        if label in NO_LABEL:
            continue
        if label in LABELS:
            found.append(label)
        else:
            unknown.setdefault(label, n)
    return tuple(found)


def parse(path):
    """Return a dict: questions (the bank), attempts, chapters, and what was found."""
    out = {"bank": OrderedDict(), "attempts": [], "chapters": [], "has_bank": False,
           "chapters_line": False, "short_header": False, "unknown_labels": {}}
    header = None
    with open(path, encoding="utf-8-sig") as f:  # -sig: editors such as Notepad may add a BOM
        for n, raw in enumerate(f, 1):
            line = raw.strip()
            if not line.startswith("|"):
                header = None
                plain = line.lstrip("-* ").replace("**", "")
                if plain.lower().startswith("chapters:"):
                    out["chapters_line"] = True
                    for name in plain[len("chapters:"):].split(","):
                        name = name.strip()
                        if name and not name.startswith("(") and chapter_key(name) not in map(chapter_key, out["chapters"]):
                            out["chapters"].append(name)
                continue
            row = split_row(line)
            if all(c and set(c) <= set("-: ") for c in row):
                continue  # separator row
            if header is None:
                header = [c.lower() for c in row]
                if header == QUESTION_COLS:
                    out["has_bank"] = True
                continue
            attempts = is_attempts_header(header)
            if not attempts and header != QUESTION_COLS:
                continue  # some other table
            cols = header
            if attempts and len(ATTEMPT_COLS) <= len(row) < len(header):
                row = row + [""] * (len(header) - len(row))  # an older row without the newer columns
            elif attempts and len(row) > len(header):
                missing = [c for c in OPTIONAL_COLS if c not in header]
                if len(row) <= len(header) + len(missing):
                    cols = header + missing[:len(row) - len(header)]
                    out["short_header"] = True
            if len(row) != len(cols):
                warn(f"line {n} skipped (expected {len(cols)} cells; is there a '|' inside a cell?)")
                continue
            rec = dict(zip(cols, row))
            severity = rec["severity"].lower()
            if severity not in SEVERITIES:
                warn(f"line {n} skipped (severity must be high, med or low)")
                continue
            if not attempts:
                if rec["qid"] in out["bank"]:
                    warn(f"line {n}: {rec['qid']} is registered twice; the first row is used")
                    continue
                ids = frozenset(i.upper() for i in re.split(r"[,;\s]+", rec["map ids"]) if i)
                out["bank"][rec["qid"]] = {"chapter": rec["chapter"], "severity": severity, "map_ids": ids,
                                           "question": rec["question"]}
            else:
                grade = rec["grade"].upper()
                if grade not in GRADES | EVENTS:
                    warn(f"line {n} skipped (grade must be SOLID, SHAKY, FAILED, RESET or RETIRED)")
                    continue
                out["attempts"].append({
                    "qid": rec["qid"], "chapter": rec["chapter"], "severity": severity, "topic": rec["topic"],
                    "session": rec["session"], "grade": grade, "member": rec.get("member", "").strip(),
                    "labels": parse_labels(rec.get("labels", ""), n, out["unknown_labels"]) if grade in GRADES else None,
                })
    return out


def parse_map(path):
    """IDs per block from the thesis map's tables, leaving out removed items and empty template rows."""
    ids = OrderedDict((letter, []) for letter, _ in MAP_BLOCKS)
    with open(path, encoding="utf-8-sig") as f:
        for raw in f:
            if not raw.strip().startswith("|"):
                continue
            row = split_row(raw)
            m = re.fullmatch(r"([OFRGCNMPLST])(\d+)", row[0].upper())
            if not m or len(row) < 2 or not row[1] or any(c.upper().startswith("[REMOVED") for c in row[1:]):
                continue
            if row[0].upper() not in ids[m.group(1)]:
                ids[m.group(1)].append(row[0].upper())
    return ids


def question_status(rows):
    """rows: list of (session, grade) in file order, events included."""
    last_event = max((i for i, (_, g) in enumerate(rows) if g in EVENTS), default=None)
    after = rows if last_event is None else rows[last_event + 1:]
    if not after:
        return "retired" if rows[last_event][1] == "RETIRED" else "stale"
    if after[-1][1] == "FAILED":
        return "failed"
    if len(after) >= 2:
        (s1, g1), (s2, g2) = after[-2], after[-1]
        if g1 == "SOLID" and g2 == "SOLID" and s1 != s2:
            return "solid"
    return "shaky"


def short(text, limit=60):
    return text if len(text) <= limit else text[:limit - 3].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def id_list(ids, limit=10):
    return ", ".join(ids[:limit]) + (f" and {len(ids) - limit} more" if len(ids) > limit else "")


def build_questions(bank, attempts):
    questions = OrderedDict()
    for a in attempts:
        q = questions.setdefault(a["qid"], {"chapter": a["chapter"], "topic": a["topic"], "rows": []})
        q["severity"] = a["severity"]  # latest row wins unless the bank says otherwise
        if a["grade"] not in EVENTS:
            q["topic"] = a["topic"]
        q["rows"].append((a["session"], a["grade"]))
    for qid, q in questions.items():
        if qid in bank:
            q["chapter"], q["severity"] = bank[qid]["chapter"], bank[qid]["severity"]
        q["status"] = question_status(q["rows"])
    # A registered question that was never asked (one intake or /slides added) still counts:
    # a high-severity one keeps its chapter NOT READY until it is answered.
    for qid, b in bank.items():
        if qid not in questions:
            questions[qid] = {"chapter": b["chapter"], "severity": b["severity"], "topic": short(b["question"]),
                              "rows": [], "status": "unasked"}
    return questions


def chapter_rows(questions, chapter_list):
    """[(chapter, question count, counts per status, verdict)], in the Chapters line's order. render.py uses it too."""
    chapters = OrderedDict((chapter_key(c), (c, [])) for c in chapter_list)
    for q in questions.values():
        key = chapter_key(q["chapter"])
        chapters.setdefault(key, (q["chapter"], []))
        if q["status"] != "retired":
            chapters[key][1].append(q)
    rows = []
    for name, items in chapters.values():
        c = {s: sum(1 for q in items if q["status"] == s) for s in ("solid", "shaky", "failed", "stale", "unasked")}
        highs = [q for q in items if q["severity"] == "high"]
        if not items:
            verdict = "NOT STARTED"
        elif not highs:
            verdict = "NO HIGH-SEVERITY QUESTIONS YET"
        elif all(q["status"] == "solid" for q in highs) and c["failed"] == 0:
            verdict = "READY"
        else:
            verdict = "NOT READY"
        rows.append((name, len(items), c, verdict))
    return rows


def print_chapters(questions, chapter_list):
    rows = chapter_rows(questions, chapter_list)
    width = max([10] + [len(name) + 2 for name, *_ in rows])
    print(f"{'Chapter':<{width}}{'Questions':>10}{'Solid':>7}{'Shaky':>7}{'Failed':>7}{'Stale':>7}{'Unasked':>9}  Readiness")
    for name, n, c, verdict in rows:
        print(f"{name:<{width}}{n:>10}{c['solid']:>7}{c['shaky']:>7}{c['failed']:>7}{c['stale']:>7}{c['unasked']:>9}  {verdict}")


# Failed first, then questions with no valid answer yet (stale, unasked), then shaky ones; higher severity first.
DRILL_ORDER = {"failed": 0, "stale": 1, "unasked": 2, "shaky": 3}


def drill_list(questions):
    """[(qid, question)] still to drill, most urgent first. render.py uses it too."""
    todo = [(qid, q) for qid, q in questions.items() if q["status"] in DRILL_ORDER]
    return sorted(todo, key=lambda t: (DRILL_ORDER[t[1]["status"]], SEV_ORDER[t[1]["severity"]]))


def print_patterns(attempts):
    """Labels flagged in two or more graded answers, across all sessions."""
    seen = OrderedDict()
    for a in attempts:
        for label in set(a["labels"] or ()):
            p = seen.setdefault(label, {"answers": 0, "sessions": set(), "chapters": Counter(), "last": ""})
            p["answers"] += 1
            p["sessions"].add(a["session"])
            p["chapters"][a["chapter"]] += 1
            p["last"] = a["session"]
    recurring = [(label, p) for label, p in seen.items() if p["answers"] >= 2]
    if not recurring:
        return
    recurring.sort(key=lambda t: (-t[1]["answers"], LABELS.index(t[0])))
    print("\nPatterns (labels flagged in two or more answers):")
    width = max(len(label) for label, _ in recurring) + 2
    for label, p in recurring:
        where = ", ".join(f"{ch} {k}" for ch, k in p["chapters"].most_common())
        sessions = len(p["sessions"])
        print(f"  {label:<{width}}{p['answers']} answers in {sessions} session{'s' if sessions != 1 else ''}, "
              f"last {p['last']} ({where})")


def print_members(attempts, bank, questions):
    """Per member: status of each question that member answered, events (RESET, RETIRED) included."""
    members = list(OrderedDict.fromkeys(a["member"] for a in attempts if a["member"] and a["grade"] in GRADES))
    if not members:
        return
    print("\nBy member:")
    width = max([8] + [len(m) + 2 for m in members])
    print(f"{'Member':<{width}}{'Questions':>10}{'Solid':>7}{'Shaky':>7}{'Failed':>7}{'Stale':>7}  Drill next")
    order = {"failed": 0, "stale": 1, "shaky": 2}
    for member in members:
        statuses = OrderedDict()
        for qid in OrderedDict.fromkeys(a["qid"] for a in attempts if a["member"] == member and a["grade"] in GRADES):
            rows = [(a["session"], a["grade"]) for a in attempts
                    if a["qid"] == qid and (a["grade"] in EVENTS or a["member"] == member)]
            status = question_status(rows)
            if status != "retired":
                statuses[qid] = status
        c = Counter(statuses.values())
        todo = sorted((qid for qid, s in statuses.items() if s in order),
                      key=lambda qid: (order[statuses[qid]], SEV_ORDER[questions[qid]["severity"]]))
        drill = ", ".join(todo[:2]) or "-"
        print(f"{member:<{width}}{len(statuses):>10}{c['solid']:>7}{c['shaky']:>7}{c['failed']:>7}{c['stale']:>7}  {drill}")


def print_coverage(map_ids, bank, questions):
    asked = set()
    for qid, q in questions.items():
        if q["status"] in ("solid", "shaky", "failed") and qid in bank:
            asked |= bank[qid]["map_ids"]
    rows = [(name, map_ids[letter]) for letter, name in MAP_BLOCKS if map_ids[letter]]
    if not rows:
        return
    print("\nMap coverage (items asked about at least once):")
    width = max(len(name) for name, _ in rows) + 2
    for name, ids in rows:
        done = [i for i in ids if i in asked]
        todo = [i for i in ids if i not in asked]
        line = f"  {name:<{width}}{len(done):>3} of {len(ids):<4}"
        print((line + f"not yet: {id_list(todo)}") if todo else line.rstrip())


def main(path, map_path=None):
    led = parse(path)
    bank = led["bank"]
    questions = build_questions(bank, led["attempts"])

    if not questions and not led["chapters"]:
        print("No questions yet. Readiness appears after intake registers the thesis map's weak spots, "
              "or after the first mock panel, answer check or slide check.")
        return

    print_chapters(questions, led["chapters"])

    retired = [qid for qid, q in questions.items() if q["status"] == "retired"]
    if retired:
        print(f"\nRetired (not counted): {', '.join(retired)}")

    todo = drill_list(questions)
    if todo:
        print("\nDrill next:")
        for qid, q in todo[:3]:
            print(f"  {qid} [{q['status']}, {q['severity']}] {q['topic']}")

    print_patterns(led["attempts"])
    print_members(led["attempts"], bank, questions)
    if map_path:
        print_coverage(parse_map(map_path), bank, questions)

    warnings = []
    if not led["has_bank"]:
        warnings.append("No Questions table, so question IDs cannot be checked. Add one (see templates/ledger.md).")
    else:
        for qid in questions:
            if qid not in bank:
                warnings.append(f"{qid} is graded but not registered in the Questions table.")
        groups = OrderedDict()
        for qid, b in bank.items():
            if b["map_ids"]:
                groups.setdefault((chapter_key(b["chapter"]), b["map_ids"]), []).append(qid)
        for qids in groups.values():
            if len(qids) > 1:
                warnings.append(f"Possible duplicate questions (same chapter and map IDs): {', '.join(qids)}. Keep using {qids[0]}.")
    if not led["chapters"]:
        warnings.append("No chapter list, so chapters nobody has practiced are not shown, and the thesis map's weak "
                        "spots may not be in the question bank yet: a chapter can look READY too early. Register them "
                        "and fill in the 'Chapters:' line (see panelready-ledger).")
    if led["short_header"]:
        warnings.append("Some Attempts rows have more cells than the table's header row. Add the missing columns "
                        "(Labels, Member) to the header row and its separator.")
    for label, n in led["unknown_labels"].items():
        warnings.append(f"Line {n}: unknown label '{label}'. Use: {', '.join(LABELS)}, or '-' for none.")
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  {w}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Readiness per chapter from a PanelReady ledger.")
    parser.add_argument("ledger", help="the ledger, e.g. .defense/ledger.md")
    parser.add_argument("--map", help="the thesis map, e.g. .defense/thesis-map.md, to report map coverage")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows pipes default to a code page that lacks "→"
    if not os.path.isfile(args.ledger):
        sys.exit(f"{args.ledger}: file not found. A ledger starts after intake or the first graded answer.")
    map_path = args.map
    if map_path and not os.path.isfile(map_path):
        warn(f"{map_path}: file not found, so map coverage is skipped")
        map_path = None
    main(args.ledger, map_path)
