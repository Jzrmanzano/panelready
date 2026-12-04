#!/usr/bin/env python3
"""Compute per-question status and per-chapter readiness from a PanelReady ledger.

Usage: python3 readiness.py .defense/ledger.md   (Windows: py -3 readiness.py ...)

The ledger has a Questions table (QID | Chapter | Severity | Map IDs | Question)
and an Attempts table (QID | Chapter | Severity | Topic | Session | Grade).
Tables are found by their header row, so a ledger with only an Attempts table
(the older format) still works. A registered question with no attempts is
"unasked"; a high-severity one keeps its chapter NOT READY.
"""
import os
import re
import sys
from collections import OrderedDict

GRADES = {"SOLID", "SHAKY", "FAILED"}
EVENTS = {"RESET", "RETIRED"}
SEVERITIES = {"high", "med", "low"}
ATTEMPT_COLS = ["qid", "chapter", "severity", "topic", "session", "grade"]
QUESTION_COLS = ["qid", "chapter", "severity", "map ids", "question"]


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def split_row(line):
    """Cells of a Markdown table row. An escaped pipe (\\|) stays inside its cell."""
    cells = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return [c.strip().replace("\\|", "|") for c in cells]


def parse(path):
    """Return (questions, attempts, has_bank)."""
    questions, attempts = OrderedDict(), []
    header, has_bank = None, False
    with open(path, encoding="utf-8-sig") as f:  # -sig: editors such as Notepad may add a BOM
        for n, raw in enumerate(f, 1):
            line = raw.strip()
            if not line.startswith("|"):
                header = None
                continue
            row = split_row(line)
            if all(c and set(c) <= set("-: ") for c in row):
                continue  # separator row
            if header is None:
                header = [c.lower() for c in row]
                if header == QUESTION_COLS:
                    has_bank = True
                continue
            if header not in (ATTEMPT_COLS, QUESTION_COLS):
                continue  # some other table
            if len(row) != len(header):
                warn(f"line {n} skipped (expected {len(header)} cells; is there a '|' inside a cell?)")
                continue
            rec = dict(zip(header, row))
            severity = rec["severity"].lower()
            if severity not in SEVERITIES:
                warn(f"line {n} skipped (severity must be high, med or low)")
                continue
            if header == QUESTION_COLS:
                if rec["qid"] in questions:
                    warn(f"line {n}: {rec['qid']} is registered twice; the first row is used")
                    continue
                ids = frozenset(i.upper() for i in re.split(r"[,;\s]+", rec["map ids"]) if i)
                questions[rec["qid"]] = {"chapter": rec["chapter"], "severity": severity, "map_ids": ids,
                                         "question": rec["question"]}
            else:
                grade = rec["grade"].upper()
                if grade not in GRADES | EVENTS:
                    warn(f"line {n} skipped (grade must be SOLID, SHAKY, FAILED, RESET or RETIRED)")
                    continue
                attempts.append((rec["qid"], rec["chapter"], severity, rec["topic"], rec["session"], grade))
    return questions, attempts, has_bank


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


def main(path):
    bank, rows, has_bank = parse(path)

    questions = OrderedDict()
    for qid, chapter, severity, topic, session, grade in rows:
        q = questions.setdefault(qid, {"chapter": chapter, "topic": topic, "rows": []})
        q["severity"] = severity  # latest row wins unless the bank says otherwise
        if grade not in EVENTS:
            q["topic"] = topic
        q["rows"].append((session, grade))
    for qid, q in questions.items():
        if qid in bank:
            q["chapter"], q["severity"] = bank[qid]["chapter"], bank[qid]["severity"]
        q["status"] = question_status(q["rows"])
    # A registered question that was never asked (e.g. one /slides added) still counts:
    # a high-severity one keeps its chapter NOT READY until it is answered.
    for qid, b in bank.items():
        if qid not in questions:
            text = b["question"] if len(b["question"]) <= 60 else b["question"][:57].rsplit(" ", 1)[0].rstrip(",;:") + "..."
            questions[qid] = {"chapter": b["chapter"], "severity": b["severity"], "topic": text,
                              "rows": [], "status": "unasked"}

    chapters = OrderedDict()
    for qid, q in questions.items():
        if q["status"] != "retired":
            chapters.setdefault(q["chapter"], []).append(q)

    if not questions:
        print("No questions yet. Readiness appears after the first mock panel, answer check or slide check.")
        return

    statuses = ("solid", "shaky", "failed", "stale", "unasked")
    width = max([10] + [len(c) + 2 for c in chapters])
    print(f"{'Chapter':<{width}}{'Questions':>10}{'Solid':>7}{'Shaky':>7}{'Failed':>7}{'Stale':>7}{'Unasked':>9}  Readiness")
    for chapter, items in chapters.items():
        c = {s: sum(1 for q in items if q["status"] == s) for s in statuses}
        highs = [q for q in items if q["severity"] == "high"]
        if not highs:
            verdict = "NO HIGH-SEVERITY QUESTIONS YET"
        elif all(q["status"] == "solid" for q in highs) and c["failed"] == 0:
            verdict = "READY"
        else:
            verdict = "NOT READY"
        print(f"{chapter:<{width}}{len(items):>10}{c['solid']:>7}{c['shaky']:>7}{c['failed']:>7}{c['stale']:>7}{c['unasked']:>9}  {verdict}")

    retired = [qid for qid, q in questions.items() if q["status"] == "retired"]
    if retired:
        print(f"\nRetired (not counted): {', '.join(retired)}")

    # Failed first, then questions with no valid answer yet (stale, unasked), then shaky ones.
    order = {"failed": 0, "stale": 1, "unasked": 2, "shaky": 3}
    sev = {"high": 0, "med": 1, "low": 2}
    todo = [(qid, q) for qid, q in questions.items() if q["status"] in order]
    todo.sort(key=lambda t: (order[t[1]["status"]], sev[t[1]["severity"]]))
    if todo:
        print("\nDrill next:")
        for qid, q in todo[:3]:
            print(f"  {qid} [{q['status']}, {q['severity']}] {q['topic']}")

    warnings = []
    if not has_bank:
        warnings.append("No Questions table, so question IDs cannot be checked. Add one (see templates/ledger.md).")
    else:
        for qid in questions:
            if qid not in bank:
                warnings.append(f"{qid} is graded but not registered in the Questions table.")
        groups = OrderedDict()
        for qid, b in bank.items():
            if b["map_ids"]:
                groups.setdefault((b["chapter"], b["map_ids"]), []).append(qid)
        for qids in groups.values():
            if len(qids) > 1:
                warnings.append(f"Possible duplicate questions (same chapter and map IDs): {', '.join(qids)}. Keep using {qids[0]}.")
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  {w}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: readiness.py <ledger.md>")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows pipes default to a code page that lacks "→"
    if not os.path.isfile(sys.argv[1]):
        sys.exit(f"{sys.argv[1]}: file not found. A ledger starts after the first graded answer.")
    main(sys.argv[1])
