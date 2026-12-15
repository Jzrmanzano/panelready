---
name: panelready-ledger
description: PanelReady thesis defense prep. Use this whenever a PanelReady answer has been graded and needs logging, or the user asks whether they are ready for their defense, wants their defense progress or what to drill next, or runs /ledger. Keeps the question bank and the append-only record of graded answers, and computes per-chapter readiness with a script.
---

# PanelReady: Defense Ledger

`.defense/ledger.md` holds:
- A **Chapters** line: the thesis's body chapters, in order, e.g. `Chapters: Ch1, Ch2, Ch3, Ch4, Ch5`. Intake fills it in.
- A **Defense date** line, e.g. `Defense date: 2026-12-18`. Whenever the user gives their defense date, or says it moved, set it (add the line under `Chapters:` if it is missing).
- A **Panel** line: each real panel member's name, role and field, and what they are known to ask about, separated by semicolons, e.g. `Panel: Dr. Ana Santos, chair, statistics; Engr. Ben Cruz, software engineering, asks about privacy`. Whenever the user names their panel, or it changes, set it (add the line under `Defense date:` if it is missing).
- **Questions**: the question bank. It makes sure the same question always keeps the same ID, which readiness depends on. Intake registers the thesis map's weak spots here before any practice, so readiness counts them from the start.
- **Attempts**: an append-only log of every graded answer.

Readiness is computed by `scripts/readiness.py`, not by opinion. Create the file from `templates/ledger.md` in this skill's folder if it is missing.

## Questions table
```
| QID | Chapter | Severity | Map IDs | Question |
|-----|---------|----------|---------|----------|
```
- One row per distinct question. Register a question the first time it is asked or checked, before logging its attempt.
- **Same question, same QID.** Before registering, look for a row in the same chapter whose Map IDs and concern match. If there is one, reuse its QID, even if the new wording is different.
- `QID`: chapter plus a short slug, e.g. `Q-C3-sample-size`. Never rename, reuse or delete a QID. You may improve the wording in the Question cell.
- `Chapter`: a label from the Chapters line (`Ch3`).
- `Map IDs`: the thesis map items the question targets, comma-separated (e.g. `M2, N1`).
- `Severity`: `high`, `med` or `low`. Readiness uses this value.
- Never put a `|` character inside a cell.

## Attempts table
```
| QID | Chapter | Severity | Topic | Session | Grade | Labels | Member |
|-----|---------|----------|-------|---------|-------|--------|--------|
```
- Append one row per graded attempt at the end of the file. Never edit or delete rows. If the user disputes a grade, add a new row and note the dispute in the debrief.
- Copy `Chapter` and `Severity` from the Questions table. `Topic`: a few words.
- `Session`: date plus a letter, e.g. `2026-12-02-a`. Use one label for a whole sitting, and the next letter for another sitting on the same day.
- `Grade`: `SOLID`, `SHAKY` or `FAILED`, or an event that `panelready-intake` writes when the thesis is revised:
  - `RESET`: the thesis changed under this question, so earlier attempts no longer count.
  - `RETIRED`: everything the question was about was removed, or its weak spot was fixed before it was ever asked, so it no longer counts.
- `Labels`: every label the answer check gave other than `SUPPORTED`, comma-separated (e.g. `NUMBER-MISMATCH, OVERCLAIM`), or `-` if there were none. Leave it empty on `RESET` and `RETIRED` rows.
- `Member`: in team mode, the member who answered. Otherwise leave it empty.
- **An older ledger** whose Attempts header ends at `Grade`: add `Labels | Member |` to the header row and `--------|--------|` to its separator before appending. That is the one edit allowed above the last row; never change the old rows themselves.

## Readiness rules
Per question, counting only attempts after its latest `RESET` or `RETIRED` event:
- `retired`: the latest event is `RETIRED` and there is no attempt after it. Ignored for readiness.
- `unasked`: registered in the Questions table but never attempted (e.g. a weak spot intake registered, or a question `panelready-slides` added).
- `stale`: reset, with no attempt since.
- `failed`: the latest attempt is `FAILED`.
- `solid`: the latest two attempts are `SOLID` and are from **different days**, so the answer was remembered, not just repeated. On the day before the defense and the day itself, different sessions are enough.
- `shaky`: anything else.

With a defense date, a `solid` question last answered 14 or more days ago goes back on the drill list as `review`. It still counts as solid.

Per chapter, ignoring retired questions:
- `READY`: the chapter has at least one `high` question, every `high` question is `solid`, and no question at all is `failed`. A registered `high` question that was never asked is not `solid`, so it keeps the chapter `NOT READY`.
- `NOT READY`: otherwise.
- `NO HIGH-SEVERITY QUESTIONS YET`: the chapter has only `med` or `low` questions, so readiness cannot be judged.
- `NOT STARTED`: the chapter is on the Chapters line but has no questions at all.

## Running
Run the script bundled in this skill's folder, with the thesis map:
```
python3 <this skill's folder>/scripts/readiness.py .defense/ledger.md --map .defense/thesis-map.md
```
For a group capstone with `.defense/team.md`, add `--team .defense/team.md`. On Windows, use `py -3` (or `python`) if `python3` is not found. In a chat app with a code tool (e.g. ChatGPT), run the uploaded `readiness.py` on the uploaded ledger and map. If Python is not available at all, apply the rules by hand and say so.

Present, in this order and leaving out any part the script did not print:
1. The defense date and the pace: the days left, and how many solid answers a day make every chapter READY in time.
2. The readiness table.
3. The "Drill next" list (failed first, then stale, then unasked, then shaky, then review; higher severity first).
4. **Patterns**: labels flagged in two or more answers, across sessions. Put each into words (e.g. "NUMBER-MISMATCH in 5 answers, 4 of them in Ch4: your Chapter 4 figures drift. Memorize Table 4.2.").
5. **By member** and **Team coverage** (team mode): each member's own results and what they should drill, and the areas only one member, or nobody, can defend alone (see `panelready-team`).
6. **Map coverage**: the map items no question has touched yet. Mention the objectives and method decisions not yet asked about; the panel can ask about any of them.

If the script prints **Warnings**, act on them, then run it again:
- A graded QID that is not registered: add its row to the Questions table.
- Possible duplicate questions (same chapter and Map IDs): tell the user, and use the older QID from now on.
- No chapter list: the ledger was started before intake registered the thesis map's weak spots. Register them now, as `panelready-intake` describes under **Registering the weak spots**, reading only the thesis map (its Fix and Exposure lists hold everything needed; do not read the thesis again). If the Exposure list gives no severities (an older map), use `high` for objectives that are `NOT ANSWERED` or `PARTIAL` and for the top five items, and `med` for the rest. Tell the user that readiness now counts these weak spots, so chapters that looked READY may not be any more.
- Rows with more cells than the header: add the missing columns to the header row (see **Attempts table**).
- An unknown label: use the label names from `panelready-check` from now on. Do not edit the old row.
- A defense date that is not a date: rewrite the line as `Defense date: YYYY-MM-DD`, asking the user if you do not know the date.

## Progress report
For a Word progress report for the adviser, or the one-page defense card, read `parts/report.md` in this skill's folder and follow it.

## Storage
- Coding agents: the ledger lives at `.defense/ledger.md` in the user's project.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): start from the ledger the user uploads. After logging, give them the full updated `ledger.md` to download (or one code block if you cannot create files) and tell them to replace their old copy. Never drop old rows.

## Rules
- Report what the script says. Do not soften a `NOT READY` or a `NOT STARTED`.
- Readiness here means "your practice results are consistent". It is not a prediction of the real defense.
