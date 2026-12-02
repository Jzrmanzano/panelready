---
name: defense-ledger
description: Track every graded defense answer across sessions in an append-only ledger and compute per-chapter readiness with a script. Use when logging answers, or when the user asks "am I ready?", "show my progress" or runs /ledger.
---

# Defense Ledger

An append-only record of every graded attempt. Readiness is computed by `scripts/readiness.py`, not by opinion.

## File
`.defense/ledger.md` with this exact table header (create it from `templates/ledger.md` in this skill's folder if missing):

```
| QID | Chapter | Severity | Topic | Session | Grade |
|-----|---------|----------|-------|---------|-------|
```

- `QID`: stable ID for a question, e.g. `Q-C3-sample-size`. Reuse the same QID whenever the same question is asked again.
- `Chapter`: chapter label, e.g. `Ch3`.
- `Severity`: `high`, `med` or `low`.
- `Topic`: a few words.
- `Session`: date or session label, e.g. `2026-12-02-a`.
- `Grade`: `SOLID`, `SHAKY` or `FAILED`.

## Logging
Append one row per graded attempt. Never edit or delete old rows. If the user disputes a grade, add a new row rather than changing the old one, and note the dispute in the debrief.

## Readiness rules
Per question (looking at attempts in file order):
- `solid`: the latest two attempts are `SOLID` and are from **different sessions**.
- `failed`: the latest attempt is `FAILED`.
- `shaky`: anything else with at least one attempt.
- `untested`: no attempts.

Per chapter:
- `READY`: the chapter has at least one `high` question, every `high` question is `solid`, and no question at all is `failed`.
- `NOT READY`: otherwise.
- `NO HIGH-SEVERITY QUESTIONS YET`: the chapter has only `med` or `low` questions logged, so readiness cannot be judged.

## Running
Run the script bundled in this skill's folder:
```
python3 <this skill's folder>/scripts/readiness.py .defense/ledger.md
```
On Windows, use `py -3` (or `python`) if `python3` is not found. In a chat app with a code tool (e.g. ChatGPT), run the uploaded `readiness.py` on the uploaded ledger. If Python is not available at all, apply the rules by hand and say so. Present the output as a short table, then list the next three questions to drill (failed first, then shaky `high` items).

## Storage
- Coding agents: the ledger lives at `.defense/ledger.md` in the user's project.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): start from the ledger the user uploads. After logging, give them the full updated `ledger.md` to download (or one code block if you cannot create files) and tell them to replace their old copy. Never drop old rows.

## Rules
- Report what the script says. Do not soften a `NOT READY`.
- Readiness here means "your practice results are consistent". It is not a prediction of the real defense.
