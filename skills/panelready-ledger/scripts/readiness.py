#!/usr/bin/env python3
"""Compute per-question status and per-chapter readiness from a PanelReady ledger.

Usage: python3 readiness.py .defense/ledger.md [--map .defense/thesis-map.md] [--team .defense/team.md]
       python3 readiness.py .defense/ledger.md --map .defense/thesis-map.md --revisions .defense/revisions.md
       (Windows: py -3 readiness.py ...)

The ledger has a "Chapters:" line, a "Defense date:" line once the date is
known, a Questions table (QID | Chapter | Severity | Map IDs | Question) and an
Attempts table (QID | Chapter | Severity | Topic | Session | Grade | Labels |
Member). Tables are found by their header row, so
older ledgers (no Questions table, or no Labels and Member columns) still work.

- A registered question with no attempts is "unasked"; a high-severity one
  keeps its chapter NOT READY.
- A chapter on the Chapters line with no questions is NOT STARTED.
- Labels (the answer check's labels, e.g. NUMBER-MISMATCH) that recur across
  answers are reported as patterns; the Member column gives a table per member.
- With a defense date, it prints the days left and the pace that makes every
  chapter READY by then, and puts solid answers two weeks old or more back on
  the drill list for review.
- With --map, it also reports which thesis map items were never asked about.
- With --team, for a group capstone, it checks each member's self-ratings in the team file against their
  practice and shows, per topic area, who can defend it alone: single points of failure and blind spots.
- With --revisions, after the defense, it prints only how the panel's comments
  compare with the practice: which were practiced, which were in the question
  bank or the map's weak spots, and which nobody anticipated.
"""
import argparse
import datetime
import os
import re
import sys
from collections import Counter, OrderedDict

GRADES = {"SOLID", "SHAKY", "FAILED"}
EVENTS = {"RESET", "RETIRED"}
SEVERITIES = {"high", "med", "low"}
LABELS = ["CONTRADICTS", "NUMBER-MISMATCH", "UNSUPPORTED", "OVERCLAIM", "OUTSIDE-THESIS", "EVASION", "INCOMPLETE"]
NO_LABEL = {"", "-", "NONE", "SUPPORTED"}
ATTEMPT_COLS = ["qid", "chapter", "severity", "topic", "session", "grade"]
OPTIONAL_COLS = ["labels", "member"]  # newer columns, in this order; older ledgers lack them
QUESTION_COLS = ["qid", "chapter", "severity", "map ids", "question"]
MAP_BLOCKS = [("O", "Objectives"), ("F", "Fix items"), ("R", "Related studies"), ("G", "Gap and contribution"),
              ("C", "Claims"), ("N", "Numbers"), ("M", "Method decisions"), ("P", "Plan"), ("L", "Limitations"),
              ("S", "Scope exclusions"), ("T", "Terms")]  # P: a proposal's timeline, budget, resources and access
SEV_ORDER = {"high": 0, "med": 1, "low": 2}
MAP_ID = re.compile(r"\b([OFRGCNMPLST]\d+)\b")
WEAK_SECTIONS = ("fix before", "exposure")  # the map's weak spots: Fix items and the Exposure list
REVIEW_DAYS = 14  # with a defense date, a solid answer this old is due for review
PANEL_QID = re.compile(r"-pc\d+(-|$)", re.I)  # a question /revisions registered from a panel comment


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
    out = {"bank": OrderedDict(), "attempts": [], "chapters": [], "defense": "", "has_bank": False,
           "chapters_line": False, "short_header": False, "unknown_labels": {}}
    header = None
    with open(path, encoding="utf-8-sig") as f:  # -sig: editors such as Notepad may add a BOM
        for n, raw in enumerate(f, 1):
            line = raw.strip()
            if not line.startswith("|"):
                header = None
                plain = line.lstrip("-* ").replace("**", "")
                if plain.lower().startswith("defense date:"):
                    out["defense"] = plain.split(":", 1)[1].strip()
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
    """The thesis map's IDs per block (leaving out removed items and empty template rows), and the IDs its
    weak spots (Fix items and the Exposure list) touch."""
    ids = OrderedDict((letter, []) for letter, _ in MAP_BLOCKS)
    weak, section = set(), ""
    with open(path, encoding="utf-8-sig") as f:
        for raw in f:
            line = raw.strip()
            if line.startswith("#"):
                section = line.lstrip("#").strip().lower()
                continue
            if not line.startswith("|"):
                if section.startswith(WEAK_SECTIONS):
                    weak.update(MAP_ID.findall(line))
                continue
            row = split_row(line)
            m = re.fullmatch(r"([OFRGCNMPLST])(\d+)", row[0].upper())
            if not m or len(row) < 2 or not row[1] or any(c.upper().startswith("[REMOVED") for c in row[1:]):
                continue
            if section.startswith(WEAK_SECTIONS):
                weak.update(MAP_ID.findall(" ".join(row)))
            if row[0].upper() not in ids[m.group(1)]:
                ids[m.group(1)].append(row[0].upper())
    return {"ids": ids, "weak": weak}


def parse_date(text):
    """The first YYYY-MM-DD date in text, or None."""
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text or "")
    try:
        return datetime.date(*map(int, m.groups())) if m else None
    except ValueError:
        return None


def session_date(session):
    """The date a session label starts with (2026-12-02-a), or None (map-v2)."""
    return parse_date(session) if re.match(r"\d{4}-\d{2}-\d{2}", session) else None


def since_event(rows):
    """The rows after the latest RESET or RETIRED: the attempts that still count."""
    last_event = max((i for i, (_, g) in enumerate(rows) if g in EVENTS), default=None)
    return rows if last_event is None else rows[last_event + 1:]


def spaced(s1, s2, defense=None):
    """Whether two sittings show the answer was remembered: they are on different days. Two sittings on one day
    count only when a session label has no date, or on the day before the defense or the day itself."""
    if s1 == s2:
        return False
    d1, d2 = session_date(s1), session_date(s2)
    if not d1 or not d2 or d1 != d2:
        return True
    return bool(defense) and d2 >= defense - datetime.timedelta(days=1)


def same_day_solids(rows, defense=None):
    """The latest two attempts are SOLID, in two sittings on one day that do not count as spaced."""
    after = since_event(rows)
    if len(after) < 2:
        return False
    (s1, g1), (s2, g2) = after[-2], after[-1]
    return g1 == g2 == "SOLID" and s1 != s2 and not spaced(s1, s2, defense)


def question_status(rows, defense=None):
    """rows: list of (session, grade) in file order, events included."""
    after = since_event(rows)
    if not after:
        return "retired" if rows[-1][1] == "RETIRED" else "stale"
    if after[-1][1] == "FAILED":
        return "failed"
    if len(after) >= 2:
        (s1, g1), (s2, g2) = after[-2], after[-1]
        if g1 == "SOLID" and g2 == "SOLID" and spaced(s1, s2, defense):
            return "solid"
    return "shaky"


def short(text, limit=60):
    return text if len(text) <= limit else text[:limit - 3].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def id_list(ids, limit=10):
    return ", ".join(ids[:limit]) + (f" and {len(ids) - limit} more" if len(ids) > limit else "")


def build_questions(bank, attempts, defense=None):
    """Each question's rows and status. render.py uses it too."""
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
        q["status"] = question_status(q["rows"], defense)
        q["same_day"] = same_day_solids(q["rows"], defense)
        after = since_event(q["rows"])
        q["last"] = session_date(after[-1][0]) if after else None
    # A registered question that was never asked (one intake or /slides added) still counts:
    # a high-severity one keeps its chapter NOT READY until it is answered.
    for qid, b in bank.items():
        if qid not in questions:
            questions[qid] = {"chapter": b["chapter"], "severity": b["severity"], "topic": short(b["question"]),
                              "rows": [], "status": "unasked", "last": None}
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


# Failed first, then questions with no valid answer yet (stale, unasked), then shaky ones, then solid ones due
# for review; higher severity first.
DRILL_ORDER = {"failed": 0, "stale": 1, "unasked": 2, "shaky": 3, "review": 4}


def drill_status(q):
    return "review" if q["status"] == "solid" and q.get("due") else q["status"]


def drill_list(questions):
    """[(qid, question)] still to drill, most urgent first. render.py uses it too."""
    todo = [(qid, q) for qid, q in questions.items() if drill_status(q) in DRILL_ORDER]
    return sorted(todo, key=lambda t: (DRILL_ORDER[drill_status(t[1])], SEV_ORDER[t[1]["severity"]]))


def answers_needed(q):
    """Solid answers, each in a new session, before the question is solid: one if the latest one was solid."""
    after = since_event(q["rows"])
    return 1 if after and after[-1][1] == "SOLID" else 2


def countdown(questions, defense, today):
    """Days to the defense and the pace that makes every chapter READY by then. With days left, it also marks
    solid questions last answered REVIEW_DAYS or more ago as due, so drill_list puts them back for review.
    render.py uses it too."""
    days = (defense - today).days
    # What keeps a chapter from READY: a failed question, or a high-severity one not yet solid.
    todo = [q for q in questions.values()
            if q["status"] == "failed" or (q["severity"] == "high" and q["status"] not in ("solid", "retired"))]
    answers = sum(answers_needed(q) for q in todo)
    if days >= 1:
        for q in questions.values():
            if q["status"] == "solid" and q["last"] and (today - q["last"]).days >= REVIEW_DAYS:
                q["due"] = True
    return {"days": days, "questions": len(todo), "answers": answers,
            "per_day": -(-answers // days) if days >= 1 else None}


def print_countdown(defense, c):
    if c["days"] < 0:
        print(f"Defense date {defense} has passed. If the defense moved, update the Defense date line in the ledger.\n")
        return
    if c["days"] == 0:
        print(f"Defense: today ({defense}).\n")
        return
    print(f"Defense: {defense}, {'tomorrow' if c['days'] == 1 else 'in %d days' % c['days']}.")
    if c["questions"]:
        n = c["questions"]
        print(f"Pace: {n} question{'s keep' if n != 1 else ' keeps'} a chapter from READY (high severity and not yet "
              f"solid, or failed). {'They need' if n != 1 else 'It needs'} at least {c['answers']} more solid "
              f"answer{'s' if c['answers'] != 1 else ''}: {c['per_day']} a day.\n")
    else:
        print("Pace: no question keeps a chapter from READY. Keep the solid answers fresh.\n")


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


def member_statuses(attempts, member, defense=None):
    """The status of each question a member answered, from their own attempts and the events (RESET, RETIRED)
    that apply to everyone. Retired questions are left out."""
    statuses = OrderedDict()
    for qid in OrderedDict.fromkeys(a["qid"] for a in attempts if a["member"] == member and a["grade"] in GRADES):
        rows = [(a["session"], a["grade"]) for a in attempts
                if a["qid"] == qid and (a["grade"] in EVENTS or a["member"] == member)]
        status = question_status(rows, defense)
        if status != "retired":
            statuses[qid] = status
    return statuses


def print_members(attempts, bank, questions, defense=None):
    """Per member: status of each question that member answered, events (RESET, RETIRED) included."""
    members = list(OrderedDict.fromkeys(a["member"] for a in attempts if a["member"] and a["grade"] in GRADES))
    if not members:
        return
    print("\nBy member:")
    width = max([8] + [len(m) + 2 for m in members])
    print(f"{'Member':<{width}}{'Questions':>10}{'Solid':>7}{'Shaky':>7}{'Failed':>7}{'Stale':>7}  Drill next")
    order = {"failed": 0, "stale": 1, "shaky": 2}
    for member in members:
        statuses = member_statuses(attempts, member, defense)
        c = Counter(statuses.values())
        todo = sorted((qid for qid, s in statuses.items() if s in order),
                      key=lambda qid: (order[statuses[qid]], SEV_ORDER[questions[qid]["severity"]]))
        drill = ", ".join(todo[:2]) or "-"
        print(f"{member:<{width}}{len(statuses):>10}{c['solid']:>7}{c['shaky']:>7}{c['failed']:>7}{c['stale']:>7}  {drill}")


def parse_team(path):
    """The team file's ownership matrix (Area | Map IDs | Owner | one column per member): the member names and,
    per topic area, its map IDs and each member's self-rating (0, 1 or 2; None if the cell has none)."""
    out = {"members": [], "areas": []}
    header, first = None, 0
    with open(path, encoding="utf-8-sig") as f:
        for n, raw in enumerate(f, 1):
            line = raw.strip()
            if not line.startswith("|"):
                header = None
                continue
            row = split_row(line)
            if all(c and set(c) <= set("-: ") for c in row):
                continue
            if header is None:
                header = [c.lower() for c in row]
                if header[:2] == ["area", "map ids"]:
                    first = 3 if header[2:3] == ["owner"] else 2
                    out["members"] = row[first:]
                continue
            if header[:2] != ["area", "map ids"]:
                continue
            if len(row) != len(header):
                warn(f"{path} line {n} skipped (expected {len(header)} cells; is there a '|' inside a cell?)")
                continue
            ids = list(OrderedDict.fromkeys(MAP_ID.findall(row[1].upper())))
            if row[0] and ids:
                ratings = {}
                for name, cell in zip(out["members"], row[first:]):
                    m = re.match(r"\s*([012])\b", cell)
                    ratings[name] = int(m.group(1)) if m else None
                out["areas"].append({"area": row[0], "ids": ids, "ratings": ratings})
    return out


def team_coverage(team, attempts, bank, defense=None):
    """Each topic area's self-ratings, checked against each member's practice on the questions about that area:
    a member who rated it 2 but failed one of them counts as 1, and a member who rated it lower but is solid on
    every one they answered counts as 2. Returns the rows and the changes, in words."""
    in_ledger = {a["member"].lower(): a["member"] for a in attempts if a["member"] and a["grade"] in GRADES}
    practice = {name: member_statuses(attempts, in_ledger[name.lower()], defense) if name.lower() in in_ledger else {}
                for name in team["members"]}
    rows, changes = [], []
    for area in team["areas"]:
        qids = [qid for qid, b in bank.items() if b["map_ids"] & set(area["ids"])]
        cells = OrderedDict()
        for name in team["members"]:
            rated = area["ratings"].get(name)
            mine = OrderedDict((qid, practice[name][qid]) for qid in qids if qid in practice[name])
            failed = [qid for qid, s in mine.items() if s == "failed"]
            counted = rated
            if rated == 2 and failed:
                counted = 1
                changes.append(f"{name}, {area['area']}: rated 2, but failed {', '.join(failed)} in practice. "
                               "Counted as 1.")
            elif rated is not None and rated < 2 and mine and all(s == "solid" for s in mine.values()):
                counted = 2
                changes.append(f"{name}, {area['area']}: rated {rated}, but solid on {', '.join(mine)} in practice. "
                               "Counted as 2.")
            cells[name] = (rated, counted)
        rows.append((area, cells, [name for name, (_, c) in cells.items() if c == 2]))
    return rows, changes, any(practice.values())


def print_team(team, attempts, bank, defense=None):
    rows, changes, practiced = team_coverage(team, attempts, bank, defense)
    print("\nTeam coverage (self-ratings: 2 = could defend it alone; a -> shows the count after practice):")
    area_w = max([6] + [len(short(a["area"], 40)) for a, _, _ in rows]) + 2
    ids_w = max([9] + [len(", ".join(a["ids"])) for a, _, _ in rows]) + 2
    widths = [max(len(name), 4) + 2 for name in team["members"]]
    print(f"  {'Area':<{area_w}}{'Map IDs':<{ids_w}}"
          + "".join(f"{name:<{w}}" for name, w in zip(team["members"], widths)) + "Can defend it alone")
    for area, cells, alone in rows:
        shown = []
        for (rated, counted), w in zip(cells.values(), widths):
            text = "-" if rated is None else str(rated) if counted == rated else f"{rated}->{counted}"
            shown.append(f"{text:<{w}}")
        cover = ("nobody: blind spot" if not alone else f"{alone[0]} only: single point of failure"
                 if len(alone) == 1 else ", ".join(alone))
        print(f"  {short(area['area'], 40):<{area_w}}{', '.join(area['ids']):<{ids_w}}" + "".join(shown) + cover)
    if changes:
        print("Practice changed these counts:")
        for line in changes:
            print(f"  {line}")
    elif not practiced:
        print("No team-mode answers in the ledger yet, so these are the members' own ratings.")


def parse_revisions(path):
    """The revision matrix's date of defense and its comments: [(ID, map IDs)]."""
    out = {"date": "", "comments": []}
    header = None
    with open(path, encoding="utf-8-sig") as f:
        for n, raw in enumerate(f, 1):
            line = raw.strip()
            if not line.startswith("|"):
                header = None
                plain = line.lstrip("-* ").replace("**", "")
                if plain.lower().startswith("date of defense:"):
                    out["date"] = plain.split(":", 1)[1].strip()
                continue
            row = split_row(line)
            if all(c and set(c) <= set("-: ") for c in row):
                continue
            if header is None:
                header = [c.lower() for c in row]
                continue
            if header[:1] != ["id"] or "map ids" not in header or "comment" not in header:
                continue
            if len(row) != len(header):
                warn(f"line {n} skipped (expected {len(header)} cells; is there a '|' inside a cell?)")
                continue
            rec = dict(zip(header, row))
            if re.fullmatch(r"PC\d+", rec["id"], re.I) and rec["comment"]:
                ids = list(OrderedDict.fromkeys(MAP_ID.findall(rec["map ids"].upper())))
                out["comments"].append((rec["id"].upper(), ids))
    return out


def print_panel(rev, led, bank, weak, defense):
    """After the defense: each panel comment on a thesis map item, against the practice before the defense."""
    practiced, banked = set(), set()
    for qid, b in bank.items():
        if not PANEL_QID.search(qid):  # questions registered from these very comments do not count
            banked |= b["map_ids"]
    for a in led["attempts"]:
        d = session_date(a["session"])
        if a["grade"] in GRADES and a["qid"] in bank and not PANEL_QID.search(a["qid"]) and not (defense and d and d > defense):
            practiced |= bank[a["qid"]]["map_ids"]
    groups = OrderedDict((k, []) for k in ("practiced", "flagged", "missed", "off"))
    for cid, ids in rev["comments"]:
        if not ids:
            groups["off"].append((cid, ids))
        elif practiced & set(ids):
            groups["practiced"].append((cid, ids))
        elif (weak | banked) & set(ids):
            groups["flagged"].append((cid, ids))
        else:
            groups["missed"].append((cid, ids))
    when = f"defense {defense}" if defense else "no date of defense, so all practice counts"
    print(f"Panel comments and your practice ({when}):")
    if not rev["comments"]:
        print("  No panel comments recorded yet.")
        return
    on_map = len(rev["comments"]) - len(groups["off"])
    if on_map:
        seen = len(groups["practiced"]) + len(groups["flagged"])
        print(f"  {len(groups['practiced'])} of {on_map} comments on thesis map items were practiced before the defense; "
              f"{seen} of {on_map} were in the question bank or the map's weak spots.")
    labels = {"practiced": "Practiced", "flagged": "Flagged, not practiced", "missed": "Not anticipated",
              "off": "Not on the thesis map"}
    width = max(len(v) for v in labels.values()) + 2
    for key, items in groups.items():
        if items:
            shown = ", ".join(cid if key in ("practiced", "off") else f"{cid} ({', '.join(ids)})" for cid, ids in items)
            print(f"  {labels[key] + ':':<{width}}{shown}")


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


def main(path, map_path=None, revisions_path=None, today=None, team_path=None):
    led = parse(path)
    bank = led["bank"]
    questions = build_questions(bank, led["attempts"], parse_date(led["defense"]))
    the_map = parse_map(map_path) if map_path else {"ids": None, "weak": set()}
    defense = parse_date(led["defense"])
    warnings = []
    if led["defense"] and not defense and not led["defense"].startswith("("):
        warnings.append(f"Defense date '{led['defense']}' is not a date like 2026-12-18, so the days left are not shown.")

    if revisions_path:
        rev = parse_revisions(revisions_path)
        print_panel(rev, led, bank, the_map["weak"], parse_date(rev["date"]) or defense)
        return

    if defense:
        print_countdown(defense, countdown(questions, defense, today or datetime.date.today()))

    team = parse_team(team_path) if team_path else None
    if team and not team["areas"]:
        warnings.append(f"{team_path} has no ownership matrix (Area | Map IDs | Owner | one column per member), "
                        "so team coverage is not shown. Rewrite it from the team template.")
        team = None

    if not questions and not led["chapters"]:
        print("No questions yet. Readiness appears after intake registers the thesis map's weak spots, "
              "or after the first mock panel, answer check or slide check.")
        if team:
            print_team(team, led["attempts"], bank, defense)
        for w in warnings:
            print(f"\nWarning: {w}")
        return

    print_chapters(questions, led["chapters"])

    retired = [qid for qid, q in questions.items() if q["status"] == "retired"]
    if retired:
        print(f"\nRetired (not counted): {', '.join(retired)}")

    todo = drill_list(questions)
    if todo:
        print("\nDrill next:")
        for qid, q in todo[:3]:
            last = f" (last solid {q['last']})" if drill_status(q) == "review" else ""
            if q.get("same_day"):
                last = " (solid twice on one day: answer it again on another day)"
            print(f"  {qid} [{drill_status(q)}, {q['severity']}] {q['topic']}{last}")

    print_patterns(led["attempts"])
    print_members(led["attempts"], bank, questions, defense)
    if team:
        print_team(team, led["attempts"], bank, defense)
    if map_path:
        print_coverage(the_map["ids"], bank, questions)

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
    parser.add_argument("--revisions", help="after the defense: the revision matrix, e.g. .defense/revisions.md, to "
                        "compare the panel's comments with the practice")
    parser.add_argument("--today", type=datetime.date.fromisoformat, help="count days from this date (YYYY-MM-DD) "
                        "instead of today")
    parser.add_argument("--team", help="a group capstone's team file, e.g. .defense/team.md, to check each member's "
                        "self-ratings against their practice")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Windows pipes default to a code page that lacks "→"
    if not os.path.isfile(args.ledger):
        sys.exit(f"{args.ledger}: file not found. A ledger starts after intake or the first graded answer.")
    map_path = args.map
    if map_path and not os.path.isfile(map_path):
        warn(f"{map_path}: file not found, so map coverage is skipped")
        map_path = None
    if args.revisions and not os.path.isfile(args.revisions):
        sys.exit(f"{args.revisions}: file not found. Record the panel's comments first (panelready-revisions).")
    team_path = args.team
    if team_path and not os.path.isfile(team_path):
        warn(f"{team_path}: file not found, so team coverage is skipped")
        team_path = None
    main(args.ledger, map_path, args.revisions, args.today, team_path)
