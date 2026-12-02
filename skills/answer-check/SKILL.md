---
name: answer-check
description: Check a student's spoken or typed defense answer against their own thesis map and return verdicts (contradiction, number mismatch, unsupported, overclaim, outside thesis) with locators, plus a SOLID/SHAKY/FAILED grade. Use when the user answers a panel question, says "check my answer", or runs /check.
---

# Answer Check

Panels often catch a student contradicting their own thesis, quoting the wrong number, or claiming more than the evidence shows. This skill checks for exactly that.

## Inputs
- The question (panel question or user-supplied).
- The student's answer, typed or transcribed.
- `.defense/thesis-map.md` (in a chat app: the `thesis-map.md` the user uploaded). If it does not exist, run `thesis-intake` first.

## Procedure
1. Restate the question in one line and list the map items it touches (e.g. `C3, N2, M1`).
2. Split the answer into separate assertions (one fact or claim each).
3. Check each assertion against the map and label it:

| Label | Meaning |
|---|---|
| `SUPPORTED` | Matches the thesis. Cite the locator. |
| `CONTRADICTS` | Conflicts with something the thesis says. Cite both. |
| `NUMBER-MISMATCH` | A figure differs from the thesis. Give both values and locators. |
| `UNSUPPORTED` | A claim the thesis makes no evidence for, or the student offered no evidence. |
| `OVERCLAIM` | Stronger than the thesis evidence or wording allows. |
| `OUTSIDE-THESIS` | Not in the thesis. Not wrong, but the panel may ask where it comes from. |
| `EVASION` | Does not answer what was asked. |

4. Grade the answer:
   - `FAILED`: any `CONTRADICTS`, `NUMBER-MISMATCH`, or `EVASION` on a point central to the question.
   - `SHAKY`: any `UNSUPPORTED`, `OVERCLAIM`, or `OUTSIDE-THESIS` central to the question, or heavy hedging.
   - `SOLID`: everything central is `SUPPORTED` and the question is actually answered.
5. Write feedback in this order:
   - Grade and the one-line reason.
   - A table of flagged assertions with labels and locators (short quotes only).
   - **Fix**: what the student should say instead, in plain guidance. Do not write a full model answer unless the student asks. If they ask, build it only from map items and cite them.
   - If the student's answer touched a listed limitation or scope exclusion, point to it (`L2`, `S1`). Naming a limitation first is usually a strong move.
6. Record the attempt in the ledger (see `defense-ledger`): question ID, chapter, severity, session, grade.

## Rules
- Judge against the thesis text in the map, not against what is true in the world. If the student is right but the thesis says otherwise, flag it as `OUTSIDE-THESIS` or `CONTRADICTS` and say so.
- If the map has no entry for something the answer relies on, say "not found in the map" rather than guessing.
- Be specific and calm. Never insult. Never write the answer for the student by default: this is practice, and the answer must be theirs.
- Short quotes only (under 15 words) when citing the thesis.
