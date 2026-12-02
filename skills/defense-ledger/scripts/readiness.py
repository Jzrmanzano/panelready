#!/usr/bin/env python3
"""Compute per-question status and per-chapter readiness from a PanelReady ledger.

Usage: python3 readiness.py .defense/ledger.md   (Windows: py -3 readiness.py ...)
"""
import sys
from collections import OrderedDict

GRADES = {"SOLID", "SHAKY", "FAILED"}
SEVERITIES = {"high", "med", "low"}


def parse(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) != 6 or cells[0] in ("QID",) or set(cells[0]) <= {"-"}:
                continue
            qid, chapter, severity, topic, session, grade = cells
            severity, grade = severity.lower(), grade.upper()
            if severity not in SEVERITIES or grade not in GRADES:
                print(f"warning: line {n} skipped (bad severity/grade)", file=sys.stderr)
                continue
            rows.append((qid, chapter, severity, topic, session, grade))
    return rows


def question_status(attempts):
    """attempts: list of (session, grade) in file order."""
    if not attempts:
        return "untested"
    if attempts[-1][1] == "FAILED":
        return "failed"
    if len(attempts) >= 2:
        (s1, g1), (s2, g2) = attempts[-2], attempts[-1]
        if g1 == "SOLID" and g2 == "SOLID" and s1 != s2:
            return "solid"
    return "shaky"


def main(path):
    rows = parse(path)
    questions = OrderedDict()
    for qid, chapter, severity, topic, session, grade in rows:
        q = questions.setdefault(qid, {"chapter": chapter, "severity": severity, "topic": topic, "attempts": []})
        q["severity"] = severity  # latest wins
        q["attempts"].append((session, grade))

    chapters = OrderedDict()
    for qid, q in questions.items():
        q["status"] = question_status(q["attempts"])
        chapters.setdefault(q["chapter"], []).append((qid, q))

    print(f"{'Chapter':<10}{'Questions':>10}{'Solid':>7}{'Shaky':>7}{'Failed':>7}  Readiness")
    for chapter, items in chapters.items():
        c = {s: sum(1 for _, q in items if q["status"] == s) for s in ("solid", "shaky", "failed")}
        highs = [q for _, q in items if q["severity"] == "high"]
        if not highs:
            verdict = "NO HIGH-SEVERITY QUESTIONS YET"
        elif all(q["status"] == "solid" for q in highs) and c["failed"] == 0:
            verdict = "READY"
        else:
            verdict = "NOT READY"
        print(f"{chapter:<10}{len(items):>10}{c['solid']:>7}{c['shaky']:>7}{c['failed']:>7}  {verdict}")

    order = {"failed": 0, "shaky": 1}
    sev = {"high": 0, "med": 1, "low": 2}
    todo = [(qid, q) for qid, q in questions.items() if q["status"] in order]
    todo.sort(key=lambda t: (order[t[1]["status"]], sev[t[1]["severity"]]))
    if todo:
        print("\nDrill next:")
        for qid, q in todo[:3]:
            print(f"  {qid} [{q['status']}, {q['severity']}] {q['topic']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: readiness.py <ledger.md>")
    main(sys.argv[1])
