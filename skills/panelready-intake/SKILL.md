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
- **Chapters**: read each one in full. Save the map after every chapter, so a long session never loses work.
- **Front matter**: read the abstract, the definition of terms and the notations (they feed Terms). Skim the rest.
- **Appendices**: read closely the ones that hold instruments, results, statistical tables, or anything the body cites. For source code, raw data, letters, certificates and screenshots, note what they are and where they start (list them under Appendices in Meta) without mapping them line by line.
- **References**: skip them, except to check that a source the body relies on is listed.

## Which mode
- No thesis map yet: **first intake**.
- A thesis map already exists: **update mode**. Never rebuild an existing map from scratch, because the question history in the ledger points at its IDs.

## First intake
1. Read the **whole** body of the thesis, every chapter. Do not skim chapters, and do not rely on the abstract. For a long thesis, follow **Long theses** above.
2. Fill `templates/thesis-map.md` (in this skill's folder), set `Version: v1`, and save it to `.defense/thesis-map.md` in the user's project (create the folder if needed).
3. Give every item an ID and a **locator** (chapter, section, page, table or figure). If the source has no page numbers, use chapter and section. If you cannot tell, write `locator unknown`. Never invent one.
4. Record only what the text says. Quote or tightly paraphrase. Do not add what the thesis "should" say.
5. **Trace every objective** (see below) once the other blocks are filled.
6. Build the **Exposure list** (below), then show the user the top 10 and ask whether the map misread anything. Name any objective that is not fully answered.

## Update mode (revised thesis)
1. Read the revised thesis in full, then compare it with the existing map item by item.
2. Keep the ID of every item that did not change. Update changed items in place. Give new items the next free number in their block. Never reuse or renumber an ID. For a removed item, keep its row and start its text with `[REMOVED vN]`.
3. Trace the objectives again, because changed results can change their status.
4. Raise `Version` in Meta (`v1` to `v2`, and so on) and add a row to `## Revisions` listing the changed, new and removed IDs.
5. Update the ledger (see `panelready-ledger`). For every question in its Questions table whose Map IDs include a changed or removed item, append one row to the Attempts table:
   - Grade `RESET` if at least one of its map items still exists. Earlier attempts stop counting, so the question must be drilled again.
   - Grade `RETIRED` if all of its map items were removed. The question stops counting toward readiness.
   - Session: the new map version (e.g. `map-v2`). Topic: a short reason (e.g. `N4 changed 18 -> 21 min`).
6. Rebuild the Exposure list. Show the user what changed, which questions were reset or retired, any objective whose status changed, and the new top 10.

## What to extract
| Block | ID | Content |
|---|---|---|
| Meta | - | Title, level (undergraduate capstone / master's / PhD), discipline, map version, source file |
| Objectives | O1.. | Each stated objective, research question or hypothesis, in the thesis's order and numbering, with where it is answered and a status |
| Claims | C1.. | Each assertion the thesis makes: statement, locator, evidence offered, strength of wording (e.g. "shows", "suggests") |
| Numbers | N1.. | Every sample size, percentage, metric, date, count, with units, meaning and locator |
| Method decisions | M1.. | Each choice (sample, tool, framework, algorithm, instrument) and the justification **as stated**. If none, write `NO JUSTIFICATION IN TEXT` |
| Limitations | L1.. | Limitations and delimitations the thesis admits |
| Scope exclusions | S1.. | Things the thesis says it does not cover |
| Terms | T1.. | Key terms and how the thesis defines them |

## Tracing objectives
"Where did you answer Objective 3?" is one of the most common panel questions. For each objective, find the results (`C`, `N` items) that answer it and where the conclusion states the answer. Fill **Answered by** with those map IDs and **Where answered** with their locators, then set **Status**:
- `ANSWERED`: a result addresses the objective directly, and the conclusion states the answer.
- `PARTIAL`: only part of it is addressed (e.g. one of two sub-questions), or there is a result but the conclusion never answers the objective, or the conclusion answers it without a result behind it.
- `NOT ANSWERED`: no result addresses it.

Judge only from the text. If an objective is answered somewhere unexpected (e.g. an appendix), it still counts: give that locator.

## Exposure list
Rank likely panel targets, highest risk first. Each entry names its map IDs and the reason:
- Objectives marked `NOT ANSWERED` or `PARTIAL`.
- Claims with no evidence, or evidence weaker than the wording of the claim (`overclaim risk`).
- Method decisions with `NO JUSTIFICATION IN TEXT`.
- **Internal inconsistencies**: the same quantity stated differently in two places (e.g. n=120 in Chapter 3, n=118 in Chapter 4), or a claim in the conclusion that the results chapter does not support. Quote both locators.
- **Figures that do not add up**: recompute every derived figure from the values the thesis gives: means and grand means of table rows, totals, percentages, and metrics from confusion-matrix counts (accuracy, precision, recall). If a stated figure does not match its inputs, or the counts do not fit the stated sample size, show the arithmetic and both locators. Panels catch these on the spot.
- Results that depend on a limitation the thesis lists.
- Terms used but never defined.

## Storage
- Coding agents (Claude Code, Codex, Cursor, Gemini CLI and others): save to `.defense/` in the user's project.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): use the `thesis-map.md` and `ledger.md` the user uploaded. Give them each file you create or change as a download (or one code block if you cannot create files), and tell them to keep it and upload it at the start of every later session.

## Rules
- Never fabricate thesis content, numbers or locators.
- If the thesis is missing something a panel would expect (e.g. no validation step), list it under `Gaps` as an observation, not as a claim of the thesis.
- Keep the thesis text local. Do not paste it into other tools.
