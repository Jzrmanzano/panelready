# PanelReady: revisions for chat apps

<!-- Generated from skills/panelready-revisions/ by `npx panelready chat`. Do not edit by hand. -->

This file holds the panelready-revisions skill. For the user: attach it only in the chats where you record the panel's comments after a defense or check a revised thesis against them, with `render.py` (and `extract.py` if the comments are in a Word or PDF file). Follow it together with
`panelready.md`, whose rules for chat apps apply here too. `templates/...` means the appendix at the end of this
file, or of `panelready.md` for a template that is not here.
`scripts/render.py` means the attached `render.py`: if you have a Python tool, run it on the revision matrix and
give the user the `revisions.docx` it writes; otherwise skip it. Never write that document yourself.
`scripts/extract.py` means the attached `extract.py`.
`scripts/readiness.py` means the `readiness.py` in the Project or attached: run it if you have a Python tool;
otherwise skip the comparison with the practice and say so.

---

<!-- skill: panelready-revisions -->
> **When to use:** PanelReady thesis defense prep, after the defense. Use this whenever the user has the panel's comments or suggestions from a thesis, capstone or proposal defense, wants a revision matrix (each comment, the action taken and the page), wants to know which comments their revised thesis addresses, or runs /revisions. Maps each comment to the thesis map, checks the revised thesis against it once intake has updated the map, and makes a Word copy of the matrix. Not for writing the revisions themselves.

## PanelReady: Revision Matrix

Most schools ask for a revision matrix after a defense: each panel comment, the action taken, and the page where the change is. This skill keeps it in `.defense/revisions.md`, ties each comment to the thesis map, checks the revised thesis against it, and makes the Word copy.

### Inputs
- The panel's comments: typed or pasted notes, the school's comment sheet, the minutes, a photo of handwritten notes, or a transcript of the defense. Convert a `.docx` or `.pdf` with the script bundled in this skill's folder, then read the result:
  ```
  python3 <this skill's folder>/scripts/extract.py comments.docx -o .defense/comments.md
  ```
  On Windows, use `py -3` if `python3` is not found.
- `.defense/thesis-map.md` and `.defense/ledger.md` (in a chat app: the copies the user uploaded). If there is no map, run `panelready-intake` first.
- Which defense the comments come from (proposal, pre-defense or final), its date, and the panel members' names and roles. Take the members from the ledger's `Panel:` line if it names them, and ask once for whatever the notes and the ledger do not say.

### Which step
- No `.defense/revisions.md`, or the user brings comments from another defense: **Record the comments**. If `.defense/revisions.md` holds an earlier defense's matrix, rename it first (e.g. to `.defense/revisions-proposal.md`).
- `.defense/revisions.md` exists and the user has revised the thesis: **Check the revisions**.

### Record the comments
1. Copy `templates/revisions.md` (in this skill's folder) to `.defense/revisions.md`. Fill in Meta, with the date of defense as `YYYY-MM-DD`, and set `Recorded against map:` to the map's `Version`.
2. Split the notes into one row per requested change, in the panel's order: a comment that asks for two changes is two rows. Keep each close to the panel's own words, at most about 25 words, and never add a request the panel did not make. A remark that asks for nothing ("the interface is well designed") is not a row.
3. Fill each row:
   - **ID**: `PC1`, `PC2`, and so on, never renumbered.
   - **Panelist**: the name or role the notes give, or `panel` if they do not say.
   - **Map IDs**: the map items the comment is about: the objective, method decision, number, claim, limitation or related study it names or questions. `-` for a comment on something the map does not hold (formatting, grammar, a diagram or section to add).
   - **Chapter**: where the change belongs (`Ch3`), or `all` for the whole manuscript.
   - **Status**: `OPEN`, with Action taken and Page empty.
4. If another defense follows (the comments are from a proposal defense or a pre-defense, or the school holds a final check), the panel will ask how each comment was addressed. Register a question for each comment that has Map IDs in the ledger's Questions table (see `panelready-ledger`), e.g. `| Q-C3-pc2-slovin | Ch3 | high | M2, N1 | The panel asked you to justify Slovin's formula. What did you change, and where? |`. Severity `high` if it concerns an objective, a method decision, a number, a claim or the contribution, otherwise `med`. Put the comment's ID in the QID, as in the example (`pc2`): the comparison with the practice leaves these questions out. Reuse a question with the same chapter and Map IDs instead of adding one.
5. If the ledger has graded answers, compare the comments with the practice, using the script bundled in this skill's folder:
   ```
   python3 <this skill's folder>/scripts/readiness.py .defense/ledger.md --map .defense/thesis-map.md --revisions .defense/revisions.md
   ```
   It sorts the comments on thesis map items into those practiced before the defense, those in the question bank or the map's weak spots but never practiced, and those nobody anticipated.
6. Make the Word copy (see **The Word copy**) and reply: the number of comments per panelist, the map items they touch, anything you could not read or place, and the next steps: revise the thesis, run intake on the revised version, then come back to check it. If you ran the comparison, add one line with its first figure ("Your practice covered 6 of the 9 comments on your thesis map") and name the comments nobody anticipated.

### Check the revisions
1. The revised thesis must go through intake first, because intake's update mode is what records what changed. If the map's `Version` is still the one in `Checked against map:` (or, before any check, `Recorded against map:`), run `panelready-intake` on the revised thesis, then come back.
2. For each comment that is not `ADDRESSED` or `EXPLAINED`, find what the revised thesis says now:
   - Its map items, and the map's `## Revisions` rows since the version in Meta: which of its IDs changed, which are new, which were removed.
   - For a request the map items do not show (a section, a diagram, a justification), or a comment with no Map IDs, search the converted revised thesis (`.defense/thesis/` or `.defense/thesis.md`) with Grep. In a chat app, read the revised thesis in this chat.
3. Set **Status**:
   - `ADDRESSED`: the revised thesis makes the change the comment asks for.
   - `PARTLY ADDRESSED`: it makes part of it, such as one of two requests, or the change in one chapter but not in another that repeats the same point.
   - `NOT ADDRESSED`: no change found. A change made only in the system (a feature added to the software) that the revised thesis does not describe is not addressed in the thesis.
   - `EXPLAINED`: the student kept something on purpose and tells you why. Write their reason, as theirs, in Action taken: "Retained convenience sampling: <their reason>." Never supply a reason yourself.
4. Fill **Action taken** with what the revised thesis now says or does, in the matrix's usual style: past tense, short, e.g. "Added the justification for Slovin's formula and the 95% confidence level." For `NOT ADDRESSED`, say what you looked for and where. Fill **Page** with the page or section of the change, from the map's locators or the page markers in the converted thesis.
5. Set `Checked against map:` to the map's `Version`, make the Word copy, and reply: the counts (addressed, partly, not addressed, explained), then each comment that is not done, with what is missing and the chapter it belongs in.

### The Word copy
Make it with the script bundled in this skill's folder:
```
python3 <this skill's folder>/scripts/render.py .defense/revisions.md
```
It writes `.defense/revisions.docx`: the comments grouped by panelist, each with the action taken and the page, and a signature line for each panel member. A comment that is not done shows a colored label instead of a finished action, so the copy is ready to submit once none is left. The script writes the file, so it costs no tokens: never write the document yourself. If Python is not available, skip it and say so.

### Storage
- Coding agents: `.defense/revisions.md` and `.defense/revisions.docx`.
- Chat apps with no project folder (ChatGPT, Gemini, Claude.ai): start from the `revisions.md` the user uploaded, if any. Give the full updated `revisions.md`, and `ledger.md` if you registered questions, as downloads (or one code block each if you cannot create files), with the Word copy if you could run `render.py`. Tell the user to keep them.

### Rules
- Record what the panel said, not what it should have said. Never drop a comment because it seems minor or unfair: the panel checks every one.
- Judge "addressed" from the revised thesis text only, not from what the student says they changed. If they changed something you cannot find, mark it `NOT ADDRESSED` and say where you looked.
- Do not write the revisions. Say what is missing and where it belongs: the thesis is the student's.

---

## Appendix: templates

### templates/revisions.md

````markdown
# Revision Matrix

## Meta
- Thesis:
- Defense: proposal | pre-defense | final
- Date of defense:
- Panel: (each member's name and role, separated by semicolons, e.g. "Dr. Ana Santos, Chair; Prof. Ben Cruz, Member")
- Recorded against map: v1
- Checked against map: (the map version of the last check)

## Comments
One row per requested change, in the panel's order. Status: OPEN, ADDRESSED, PARTLY ADDRESSED, NOT ADDRESSED or EXPLAINED.

| ID | Panelist | Comment | Map IDs | Chapter | Action taken | Page | Status |
|----|----------|---------|---------|---------|--------------|------|--------|
| PC1 | | | | | | | OPEN |
````
