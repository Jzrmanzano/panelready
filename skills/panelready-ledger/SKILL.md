---
name: panelready-ledger
description: PanelReady thesis defense prep. Use this whenever a PanelReady answer has been graded and needs logging, or the user asks whether they are ready for their defense, wants their defense progress or what to drill next, or runs /ledger. Keeps the question bank and the append-only record of graded answers, and computes per-chapter readiness with a script.
---

# PanelReady: Defense Ledger

`.defense/ledger.md` holds two tables:
- **Questions**: the question bank. It makes sure the same question always keeps the same ID, which readiness depends on.
- **Attempts**: an append-only log of every graded answer.

Readiness is computed by `scripts/readiness.py`, not by opinion. Create the file from `templates/ledger.md` in this skill's folder if it is missing. An older ledger with only an Attempts table still works: add the Questions section above it.

## Questions table
```
| QID | Chapter | Severity | Map IDs | Question |
|-----|---------|----------|---------|----------|
```
- One row per distinct question. Register a question the first time it is asked or checked, before logging its attempt.
- **Same question, same QID.** Before registering, look for a row in the same chapter whose Map IDs and concern match. If there is one, reuse its QID, even if the new wording is different.
- `QID`: chapter plus a short slug, e.g. `Q-C3-sample-size`. Never rename, reuse or delete a QID. You may improve the wording in the Question cell.
- `Map IDs`: the thesis map items the question targets, comma-separated (e.g. `M2, N1`).
- `Severity`: `high`, `med` or `low`. Readiness uses this value.
- Never put a `|` character inside a cell.

## Attempts table
```
| QID | Chapter | Severity | Topic | Session | Grade |
|-----|---------|----------|-------|---------|-------|
```
- Append one row per graded attempt at the end of the file. Never edit or delete rows. If the user disputes a grade, add a new row and note the dispute in the debrief.
- Copy `Chapter` and `Severity` from the Questions table. `Topic`: a few words.
- `Session`: date plus a letter, e.g. `2026-12-02-a`. Use one label for a whole sitting, and the next letter for another sitting on the same day.
- `Grade`: `SOLID`, `SHAKY` or `FAILED`, or an event that `panelready-intake` writes when the thesis is revised:
  - `RESET`: the thesis changed under this question, so earlier attempts no longer count.
  - `RETIRED`: everything the question was about was removed, so it no longer counts.

## Readiness rules
Per question, counting only attempts after its latest `RESET` or `RETIRED` event:
- `retired`: the latest event is `RETIRED` and there is no attempt after it. Ignored for readiness.
- `unasked`: registered in the Questions table but never attempted (e.g. a question `panelready-slides` added).
- `stale`: reset, with no attempt since.
- `failed`: the latest attempt is `FAILED`.
- `solid`: the latest two attempts are `SOLID` and are from **different sessions**.
- `shaky`: anything else.

Per chapter, ignoring retired questions:
- `READY`: the chapter has at least one `high` question, every `high` question is `solid`, and no question at all is `failed`. A registered `high` question that was never asked is not `solid`, so it keeps the chapter `NOT READY`.
- `NOT READY`: otherwise.
- `NO HIGH-SEVERITY QUESTIONS YET`: the chapter has only `med` or `low` questions, so readiness cannot be judged.

## Running
Run the script bundled in this skill's folder:
```
python3 <this skill's folder>/scripts/readiness.py .defense/ledger.md
```
On Windows, use `py -3` (or `python`) if `python3` is not found. In a chat app with a code tool (e.g. ChatGPT), run the uploaded `readiness.py` on the uploaded ledger. If Python is not available at all, apply the rules by hand and say so.

Present the readiness table, then the "Drill next" list (failed first, then stale, then unasked, then shaky; higher severity first). If the script prints **Warnings**, act on them:
- A graded QID that is not registered: add its row to the Questions table.
- Possible duplicate questions (same chapter and Map IDs): tell the user, and use the older QID from now on.

## Storage
- Coding agents: the ledger lives at `.defense/ledger.md` in the user's project.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): start from the ledger the user uploads. After logging, give them the full updated `ledger.md` to download (or one code block if you cannot create files) and tell them to replace their old copy. Never drop old rows.

## Rules
- Report what the script says. Do not soften a `NOT READY`.
- Readiness here means "your practice results are consistent". It is not a prediction of the real defense.
