---
name: panelready-check
description: PanelReady thesis defense prep. Use this whenever the user wants an answer to a thesis or capstone defense question checked, graded or reviewed against their thesis, including answers given during a PanelReady mock panel, especially when a .defense/ folder exists, or runs /check. Labels each claim in the answer (contradiction, number mismatch, unsupported, overclaim, outside the thesis, evasion) with locators, grades it SOLID, SHAKY or FAILED, and logs it. Not for homework, exam answers or code.
---

# PanelReady: Answer Check

Panels often catch a student contradicting their own thesis, quoting the wrong number, or claiming more than the evidence shows. This skill checks for exactly that.

## Inputs
- The question (panel question or user-supplied).
- The student's answer, typed or transcribed.
- `.defense/thesis-map.md` (in a chat app: the `thesis-map.md` the user uploaded). If it does not exist, or its `Read:` line starts with `in progress`, run `panelready-intake` first.

## Procedure
1. Restate the question in one line and list the map items it touches (e.g. `O2, C3, N2`).
2. Split the answer into separate assertions (one fact or claim each).
3. Check each assertion against the map and label it:

| Label | Meaning |
|---|---|
| `SUPPORTED` | Matches the thesis. Cite the locator. Also use it when the student points to a limitation or scope exclusion that the map lists (`L`, `S`) and that covers the question. |
| `CONTRADICTS` | Conflicts with something the thesis says. Cite both. |
| `NUMBER-MISMATCH` | A figure differs from the thesis. Give both values and locators. |
| `UNSUPPORTED` | A claim the thesis makes no evidence for, or the student offered no evidence. Also use it when the student says something is out of scope or a limitation, but the map lists no such `L` or `S` item. |
| `OVERCLAIM` | Stronger than the thesis evidence or wording allows. |
| `OUTSIDE-THESIS` | Not in the thesis. Not wrong, but the panel may ask where it comes from. |
| `EVASION` | Does not answer what was asked, and does not point to a listed limitation or scope exclusion either. |
| `INCOMPLETE` | Answers some parts of a question with several parts ("how many, and how did you get that number?") but leaves one out. Give it to the part left out. |

4. Grade the answer:
   - `FAILED`: any `CONTRADICTS`, `NUMBER-MISMATCH`, or `EVASION` on a point central to the question.
   - `SHAKY`: any `UNSUPPORTED`, `OVERCLAIM`, or `OUTSIDE-THESIS` central to the question; any `INCOMPLETE`; any `CONTRADICTS` or `NUMBER-MISMATCH` anywhere else in the answer, because a panelist catches a wrong figure said in passing as quickly as one in the main point; or heavy hedging.
   - `SOLID`: everything central is `SUPPORTED`, nothing in the answer contradicts the thesis or misstates its figures, and every part of the question is answered or correctly deferred to a listed limitation or scope exclusion.
5. Record the attempt in `.defense/ledger.md` (see `panelready-ledger`) before you write the feedback:
   - Find the question in the Questions table: same chapter, same map IDs, same concern. Reuse its QID even if the wording differs. If there is none, register a new row first, in this format:
     ```
     | QID | Chapter | Severity | Map IDs | Question |
     | Q-C3-sample-size | Ch3 | high | M2, N1 | How many respondents did you have, and how did you get that number? |
     ```
     QID: `Q-` plus the chapter and a short slug, as in the example.
   - Append the attempt to the Attempts table: QID, chapter, severity, topic, session, grade, labels (every label you gave other than `SUPPORTED`, comma-separated, e.g. `NUMBER-MISMATCH, OVERCLAIM`, or `-` if none) and member (in team mode, the member who answered; otherwise empty). If the table's header row ends at `Grade` (an older ledger), add the Labels and Member columns to it first (see `panelready-ledger`).
6. End your reply with the feedback, so it is the last thing the student reads, in this order:
   - Grade and the one-line reason.
   - A table of flagged assertions with labels and locators (short quotes only). Use the label names exactly as written above.
   - **Fix**: what the student should say instead, in plain guidance. Do not write a full model answer unless the student asks. If they ask, build it only from map items and cite them.
   - If the answer touched a listed limitation or scope exclusion, point to it (`L2`, `S1`). Naming a limitation first is usually a strong move.
   - One line saying which QID the attempt was logged under.
7. If the student keeps their answers for the night before (`.defense/answers.md` exists, `panelready-answers.md` is in a chat app's Project, or they ask to keep them), read `parts/answers.md` in this skill's folder and follow it.

## Follow-ups in a mock panel
A panel question and its follow-ups are one attempt: grade the whole exchange once, after the last follow-up, and log one row.
- Label every assertion in every answer. An error the student corrects only after a follow-up keeps its label: the panel heard it. A slip the student corrects unprompted, in the same answer, is not flagged.
- If the student corrected an error only after a follow-up challenged it, the grade is `SHAKY` at best, even though the correction is right (a central `CONTRADICTS` or `NUMBER-MISMATCH` is still `FAILED`). In the feedback, say the correction was right, and that the panel should not have had to ask.
- A follow-up that only asked for more detail, after an answer with nothing flagged, does not limit the grade.
- In team mode, a follow-up put to another member is that member's own attempt, logged with their name.

## Limitations and scope
"We did not study that, and Section 1.5 says so" is a good defense answer, not a dodge. When the student defers to a limitation or scope exclusion:
- Listed in the map and covering the question: `SUPPORTED`. The answer can be `SOLID`, especially if the student says what the limit means for the results.
- Not listed in the map: `UNSUPPORTED`. The panel will ask where the thesis says so.
- Listed, but the question is about something the thesis does claim: the deferral does not answer it. Label the dodge `EVASION`.

When the answer reaches past a limitation instead of deferring to it (the trial used one college, the answer says "every student"), label it `OVERCLAIM`, not `CONTRADICTS`: a limitation says the evidence stops short, not that the opposite is true. Use `CONTRADICTS` only when the thesis states the opposite, such as a scope exclusion (`S`) the answer claims to cover.

## Study approach
In a qualitative, mixed-methods, developmental or feasibility study (the map's `Approach`; in an older map with none, judge from the method decisions), read the matching part in this skill's folder before grading, and apply it with the rules here: `parts/qualitative.md` for `qualitative` or `mixed methods`, `parts/developmental.md` for `developmental`, `parts/feasibility.md` for `feasibility`. If the map's `Stage` is `proposal` or `pre-defense`, also read `parts/proposal.md` or `parts/pre-defense.md`, to match. In a mock panel, read it once for the session.

## Related work and what is new
"What is new compared with X?" is judged against the map's Related studies (`R`) and Research gap and contribution (`G`) blocks:
- `SUPPORTED`: the difference the student names is the one the thesis states (the R item's stated difference, or a G item).
- `CONTRADICTS`: the student says a related study lacks something the thesis says it has, or calls new something a related study in the thesis already does.
- `UNSUPPORTED`: a gap or contribution the thesis never states.
- `OVERCLAIM`: "the first", "the only" or "nobody has done this" when the thesis states a narrower gap, or when the claim rests only on the studies the thesis reviewed, even if the thesis itself says "the first". Suggest the narrower wording ("among the systems we reviewed").
- `OUTSIDE-THESIS`: a study or system the thesis does not discuss (search the converted thesis first, as below). The panel will ask why it is not in Chapter 2.

## Design and statistics
- Cause-and-effect wording ("improves", "affects", "leads to") about a result the design cannot show as a cause (a correlational or descriptive design, or groups the researcher did not assign: see the map's design decision) is `OVERCLAIM`, even when the thesis uses the same wording. Tell the student the design shows a relationship, not a cause.
- An assumption check, validation, pilot test or reliability figure the thesis does not report ("the data were normal", "our alpha was .89") is `OUTSIDE-THESIS`.

## Rules
- Judge against the thesis text in the map, not against what is true in the world. If the student is right but the thesis says otherwise, flag it as `OUTSIDE-THESIS` or `CONTRADICTS` and say so.
- If the map has no entry for something the answer relies on (often a figure from a large table, which the map summarizes), search the converted thesis for it before judging: `.defense/thesis/` or `.defense/thesis.md`, or the thesis file itself if it was Markdown or text. Use Grep for the figure or a key phrase rather than reading whole files. If you find it, judge it from the matching text, cite the nearest page marker above the match, and add it to the map as a new item (next free ID) so it is found directly next time. If there is no converted thesis (as in a chat app), or the search finds nothing, say "not found in the thesis map" rather than guessing.
- If the answer repeats a figure or statement listed under **Fix before the defense**, label it `SUPPORTED` (it matches the text) but tell the student that the text itself is wrong there, show the F item's evidence, and advise them to correct it or acknowledge it before the panel catches it. Grade the answer `SHAKY` at best, even if everything else is supported: a panelist can show the error on the spot, so the answer is not ready until the student corrects or acknowledges it. An answer that gives the corrected figure, or names the error, can be `SOLID`.
- Be specific and calm. Never insult. Never write the answer for the student by default: this is practice, and the answer must be theirs.
- Grade what the answer says, not the language it is said in. An answer in Filipino, Taglish or any other language, or with grammar slips, is graded on its content alone, and a number said in words is the same figure ("isang daan at labing-walo" is 118). Quote the student's own words. Write the feedback in the language the student writes to you in, keeping the label names as they are. Help with their English only if they ask, after the grade and apart from it.
- Short quotes only (under 15 words) when citing the thesis.
