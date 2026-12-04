---
name: panelready-intake
description: PanelReady thesis defense prep. Use this whenever the user wants to prepare for a thesis, capstone or dissertation defense, says "intake" or "map my thesis", shares a thesis or a revised version of it for PanelReady, or runs /intake. Reads the whole thesis and builds the thesis map (objectives and where each is answered, claims, numbers, method decisions, limitations, each with a locator) and a ranked list of likely panel targets. On a revised thesis it updates the map without losing practice history. Not for summarizing, proofreading or grading papers.
---

# PanelReady: Thesis Intake

Builds `.defense/thesis-map.md`, the single source of truth that every other PanelReady skill checks answers against.

## Inputs
- The thesis: `.docx`, `.pdf`, `.md`, `.txt`, or pasted text.
- Optional: slides, abstract, the panel's names or fields.

### Reading the file
Convert `.docx` and `.pdf` files with the script bundled in this skill's folder, then read the result:
```
python3 <this skill's folder>/scripts/extract.py thesis.pdf -o .defense/thesis.md --split .defense/thesis
```
On Windows, use `py -3` if `python3` is not found. In a chat app with a Python tool, run the uploaded `extract.py` the same way.
- `.docx`: the output keeps heading numbers (e.g. `1.5 Scope`), table and figure captions, tables and footnotes, which make precise locators.
- `.pdf`: needs the `pypdf` package. If it is missing, ask the user whether to install it (`python3 -m pip install pypdf`); if they decline, read the PDF directly. The output marks every page with its printed page number, e.g. `[p. 34 · PDF page 57]`. Use the printed number in locators (`p. 34`), because that is the number the panel sees.
- A scanned PDF with no text layer: the script says so. Read it directly.
- `.doc`: ask the user to save it as `.docx` or PDF first.
- No Python: read the file however you can, and tell the user that locators may be less precise.

### Long theses
`--split` writes one file per chapter (long sections in parts) to `.defense/thesis/`, and an `index.md` listing each part's pages and size. Read `index.md` first, then work through the parts in order:
- **Chapters**: read each one in full. After each chapter, add its items to the map file (see **Writing the map**), so a long session never loses work. Until the last part is done, keep Meta's `Read:` line as `in progress: <parts read so far>`, so a stopped intake can be resumed; replace it with what was read once the map is finished.
- **Front matter**: read the abstract, the definition of terms and the notations (they feed Terms). Skim the rest.
- **Appendices**: read closely the ones that hold instruments, results, statistical tables, or anything the body cites. For source code, raw data, letters, certificates and screenshots, note what they are and where they start (list them under Appendices in Meta) without mapping them line by line.
- **References**: skip them, except to check that a source the body relies on is listed.

## Which mode
- No thesis map yet: **first intake**.
- A thesis map exists and its `Read:` line in Meta starts with `in progress`: an earlier intake stopped part way (for example, at a usage limit). **Resume** it: keep everything already mapped and continue from the first part not yet read. Do not re-read the parts listed as read, or the whole converted thesis: the map already holds what they contain, and reading them again spends the limit that stopped the intake. To check one figure or statement in an earlier part (for **Fix before the defense**), search for it with Grep instead. Do not use update mode.
- A finished thesis map exists: **update mode**. Never rebuild an existing map from scratch, because the question history in the ledger points at its IDs.

## First intake
1. Read the **whole** body of the thesis, every chapter. Do not skim chapters, and do not rely on the abstract. For a long thesis, follow **Long theses** above.
2. Copy `templates/thesis-map.md` (in this skill's folder) to `.defense/thesis-map.md` in the user's project (create the folder if needed), set `Version: v1`, and fill it as you read (see **Writing the map**).
3. Give every item an ID and a **locator** (chapter, section, page, table or figure). If the source has no page numbers, use chapter and section. If you cannot tell, write `locator unknown`. Never invent one.
4. Record only what the text says. Quote or tightly paraphrase. Do not add what the thesis "should" say.
5. **Trace every objective** (see below) once the other blocks are filled.
6. **Check the thesis against itself** and fill **Fix before the defense** (see below).
7. Build the **Exposure list** (below), then fill **At a glance** with the real counts.
8. Make the Word copy and reply to the student as set out in **Presenting the map**.

## Update mode (revised thesis)
1. Read the revised thesis in full, then compare it with the existing map item by item.
2. Keep the ID of every item that did not change. Update changed items in place. Give new items the next free number in their block. Never reuse or renumber an ID. For a removed item, keep its row and start its text with `[REMOVED vN]`.
3. Trace the objectives again, because changed results can change their status.
4. Raise `Version` in Meta (`v1` to `v2`, and so on) and add a row to `## Revisions` listing the changed, new and removed IDs.
5. Update the ledger (see `panelready-ledger`). For every question in its Questions table whose Map IDs include a changed or removed item, append one row to the Attempts table:
   - Grade `RESET` if at least one of its map items still exists. Earlier attempts stop counting, so the question must be drilled again.
   - Grade `RETIRED` if all of its map items were removed. The question stops counting toward readiness.
   - Session: the new map version (e.g. `map-v2`). Topic: a short reason (e.g. `N4 changed 18 -> 21 min`).
6. Redo **Fix before the defense** and the **Exposure list**, update **At a glance**, render the view, and reply as set out in **Presenting the map** (update mode).

## What to extract
| Block | ID | Content |
|---|---|---|
| Meta | - | Title, level (undergraduate capstone / master's / PhD), discipline, map version, source file |
| Objectives | O1.. | Each stated objective, research question or hypothesis, in the thesis's order and numbering, with where it is answered and a status |
| Fix before the defense | F1.. | Errors inside the thesis: figures that do not add up, and statements that contradict each other, with the evidence and every locator |
| Claims | C1.. | Each assertion the thesis makes: statement, locator, evidence offered, strength of wording (e.g. "shows", "suggests") |
| Numbers | N1.. | Sample sizes and counts, headline results and metrics, dates, and every figure an objective, claim, conclusion or the abstract uses, with units, meaning and locator. For a large data table (item-by-item survey results, raw scores), record its key figures (totals, means, the highest and lowest rows, any the text discusses) and the table's locator, not every cell |
| Method decisions | M1.. | Each choice (sample, tool, framework, algorithm, instrument) and the justification **as stated**. If none, write `NO JUSTIFICATION IN TEXT` |
| Limitations | L1.. | Limitations and delimitations the thesis admits |
| Scope exclusions | S1.. | Things the thesis says it does not cover |
| Terms | T1.. | Key terms and how the thesis defines them |

Keep every cell short: a tight paraphrase or a quote of at most about 15 words. The locator points to the full text, and every later session reads the whole map, so a lean map saves the student's usage limit each time.

## Writing the map
Writing is the most expensive part of an intake, so write each item once:
- Add rows with small edits: after each chapter, append its new rows to the tables they belong in. Never rewrite the whole file, which costs the full map again every time.
- Do not read the map back to check what you wrote: the edit already confirms it.
- Fill **At a glance**, **Fix before the defense** and the **Exposure list** at the end, when every chapter is in.

## Tracing objectives
"Where did you answer Objective 3?" is one of the most common panel questions. For each objective, find the results (`C`, `N` items) that answer it and where the conclusion states the answer. Fill **Answered by** with those map IDs and **Where answered** with their locators, then set **Status**:
- `ANSWERED`: a result addresses the objective directly, and the conclusion states the answer.
- `PARTIAL`: only part of it is addressed (e.g. one of two sub-questions), or there is a result but the conclusion never answers the objective, or the conclusion answers it without a result behind it.
- `NOT ANSWERED`: no result addresses it.

Judge only from the text. If an objective is answered somewhere unexpected (e.g. an appendix), it still counts: give that locator.

## Fix before the defense
Check the thesis against itself. These are errors a panelist can catch on the spot, so they get their own list, separate from the Exposure list:
- **Figures that do not add up**: recompute every derived figure from the values the thesis gives: means and grand means of table rows, totals, percentages, and metrics from confusion-matrix counts (accuracy, precision, recall, F1). Flag a stated figure that does not match its inputs, or counts that do not fit the stated sample size. Put the arithmetic in **Evidence**.
- **Before you flag a figure**, try the usual ways it can still be right: an average over the classes (macro or weighted) rather than one class, part of the sample (a test split, a subgroup, a separate evaluation) rather than all of it, and rounding. If one fits, it is not an error. If the thesis does not say which one it used, note that under `Gaps` and, if a panel would ask about it, in the Exposure list.
- **Contradictions**: the same quantity stated differently in two places (e.g. n=120 in Chapter 3, n=118 in Chapter 4), or a conclusion the results chapter does not support. Put both statements, briefly, in **Evidence**.

Give each one an `F` ID and every locator. List only errors you can show from the text: a weak argument belongs in the Exposure list. The Evidence must show the mismatch on its own; if it does not, drop the item.

## Exposure list
Rank the other likely panel targets, highest risk first, in the template's format: a severity (`[high]`, `[med]` or `[low]`), the risk in one line with its map IDs and locator, then **Why** and a **Likely question** worded the way a panelist would ask it. Look for:
- Objectives marked `NOT ANSWERED` or `PARTIAL`.
- Claims with no evidence, or evidence weaker than the wording of the claim (`overclaim risk`).
- Method decisions with `NO JUSTIFICATION IN TEXT`.
- Results that depend on a limitation the thesis lists.
- Terms used but never defined.

Do not repeat Fix items here.

## Presenting the map
The map file is written for the other PanelReady skills. The student reads your reply and a Word copy of the map. Make the Word copy with the script bundled in this skill's folder:
```
python3 <this skill's folder>/scripts/render.py .defense/thesis-map.md
```
It writes `.defense/thesis-map.docx`, which opens in Word, Google Docs or WPS, on a computer or a phone: objectives, fixes and weak spots first, every item with its page, and the reference tables after them. The script writes the file, so it costs no tokens: never write the document yourself. If Python is not available, skip it and say so.

Then reply in this shape. Use real counts and page numbers, short sentences, and leave out any part that is empty:

````
**Your thesis map is ready.** I read <what was read>. <One sentence on the overall picture.>

**Objectives**
| | Objective | Where it is answered |
|---|---|---|
| ✅ | O1 <short objective> | pp. 34-35; conclusion p. 46 |
| ⚠️ | O3 <short objective> | Partly, pp. 42-45: <what is missing> |
| ❌ | O4 <short objective> | Not answered by any result |

**Fix before the defense** (<count>)
1. <Problem>: <the arithmetic or both statements, briefly> (p. 43)

**What the panel is most likely to ask** (top 5 of <count>)
1. <The risk in one line> (p. 31). Likely question: "<question>"

**Please check**
- <Anything you were unsure of: a locator you could not find, a number that reads two ways, a part you could not read.>

Open `.defense/thesis-map.docx` to see the whole map. Next: start a new chat (`/clear` in Claude Code) and run `/spar` for a mock defense, or `/check` to test one answer. A new chat leaves the thesis you just read behind, so practice uses far less of your limit.
````
- Keep the reply under about 40 lines; the detail lives in the map. Do not paste the map's tables.
- Status marks: ✅ `ANSWERED`, ⚠️ `PARTIAL`, ❌ `NOT ANSWERED`.
- Order the Fix list by how easily a panelist would catch it. Quote at most 15 words from the thesis.
- In a chat app, write the commands without the slash (`spar`, `check`), and replace the last line with two:
  - Keeping the map: "Download `thesis-map.md` and `thesis-map.docx`." Name only the files you gave. If you gave the map as a code block, say instead: "Copy the map above into a text file named `thesis-map.md` and keep it."
  - Next step, in a Project (ChatGPT, Claude.ai): "Add `thesis-map.md` to this Project's files, then start a new chat in the Project and type `spar`." If the thesis is in the Project's files, add: "You can now remove your thesis from the Project files: the map replaces it, and files there can be read in every chat, which uses up your limit." In Gemini, where PanelReady is a skill and there is no Project: "Start a new chat, type `@` and pick the PanelReady skill, attach `thesis-map.md`, and type `spar`."
- **Update mode**: open with "**Your map is updated to v2.**", then three short lists: what changed in the thesis (with pages), which practice questions were reset or retired, and any objective or Fix item whose status changed. End with the new top 5 weak spots.

## Storage
- Coding agents (Claude Code, Codex, Cursor, Gemini CLI and others): save to `.defense/` in the user's project, with the Word copy at `.defense/thesis-map.docx`. Put any scratch files you make along the way (helper scripts, images pulled from the PDF) in `.defense/tmp/`, and never write outside the project folder.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): use the `thesis-map.md` and `ledger.md` the user uploaded. You cannot edit a file in place, so build the map in full and give it once, at the end, as a download (or one code block if you cannot create files). Tell the user to keep it and add it to the Project's files (in Gemini, to attach it in each new chat). If you can run Python, also give them `thesis-map.docx` made with `render.py`.

## Rules
- Never fabricate thesis content, numbers or locators.
- If the thesis is missing something a panel would expect (e.g. no validation step), list it under `Gaps` as an observation, not as a claim of the thesis.
- Keep the thesis text local. Do not paste it into other tools.
