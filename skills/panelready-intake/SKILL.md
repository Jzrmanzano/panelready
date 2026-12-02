---
name: panelready-intake
description: PanelReady thesis defense prep. Reads a thesis, capstone or dissertation in full and builds the thesis map (claims, numbers, method decisions, limitations, each with a locator) and a ranked list of likely panel targets. Re-run it on a revised thesis to update the map without losing practice history. Use when the user says "intake", "map my thesis", "prepare my defense", shares a revised thesis for PanelReady, or runs /intake. Not for summarizing, proofreading or grading papers.
---

# PanelReady: Thesis Intake

Builds `.defense/thesis-map.md`, the single source of truth that every other PanelReady skill checks answers against.

## Inputs
- The thesis file(s): `.md`, `.txt`, `.docx`, `.pdf`, or pasted text. Convert to text first if needed.
- Optional: slides, abstract, the panel's names or fields.

## Which mode
- No thesis map yet: **first intake**.
- A thesis map already exists: **update mode**. Never rebuild an existing map from scratch, because the question history in the ledger points at its IDs.

## First intake
1. Read the **whole** document. Do not skim, and do not rely on the abstract. If a file is too long to read in one pass, read it chapter by chapter and extend the map as you go.
2. Fill `templates/thesis-map.md` (in this skill's folder), set `Version: v1`, and save it to `.defense/thesis-map.md` in the user's project (create the folder if needed).
3. Give every item an ID and a **locator** (chapter, section, page, table or figure). If the source has no page numbers, use chapter and section. If you cannot tell, write `locator unknown`. Never invent one.
4. Record only what the text says. Quote or tightly paraphrase. Do not add what the thesis "should" say.
5. Build the **Exposure list** (below), then show the user the top 10 and ask whether the map misread anything.

## Update mode (revised thesis)
1. Read the revised thesis in full, then compare it with the existing map item by item.
2. Keep the ID of every item that did not change. Update changed items in place. Give new items the next free number in their block. Never reuse or renumber an ID. For a removed item, keep its row and start its text with `[REMOVED vN]`.
3. Raise `Version` in Meta (`v1` to `v2`, and so on) and add a row to `## Revisions` listing the changed, new and removed IDs.
4. Update the ledger (see `panelready-ledger`). For every question in its Questions table whose Map IDs include a changed or removed item, append one row to the Attempts table:
   - Grade `RESET` if at least one of its map items still exists. Earlier attempts stop counting, so the question must be drilled again.
   - Grade `RETIRED` if all of its map items were removed. The question stops counting toward readiness.
   - Session: the new map version (e.g. `map-v2`). Topic: a short reason (e.g. `N4 changed 18 -> 21 min`).
5. Rebuild the Exposure list. Show the user what changed, which questions were reset or retired, and the new top 10.

## What to extract
| Block | ID | Content |
|---|---|---|
| Meta | - | Title, level (undergraduate capstone / master's / PhD), discipline, stated research questions or objectives, map version, source file |
| Claims | C1.. | Each assertion the thesis makes: statement, locator, evidence offered, strength of wording (e.g. "shows", "suggests") |
| Numbers | N1.. | Every sample size, percentage, metric, date, count, with units, meaning and locator |
| Method decisions | M1.. | Each choice (sample, tool, framework, algorithm, instrument) and the justification **as stated**. If none, write `NO JUSTIFICATION IN TEXT` |
| Limitations | L1.. | Limitations and delimitations the thesis admits |
| Scope exclusions | S1.. | Things the thesis says it does not cover |
| Terms | T1.. | Key terms and how the thesis defines them |

## Exposure list
Rank likely panel targets, highest risk first. Each entry names its map IDs and the reason:
- Claims with no evidence, or evidence weaker than the wording of the claim (`overclaim risk`).
- Method decisions with `NO JUSTIFICATION IN TEXT`.
- **Internal inconsistencies**: the same quantity stated differently in two places (e.g. n=120 in Chapter 3, n=118 in Chapter 4), or a claim in the conclusion that the results chapter does not support. Quote both locators.
- Results that depend on a limitation the thesis lists.
- Terms used but never defined.

## Storage
- Coding agents (Claude Code, Codex, Cursor, Gemini CLI and others): save to `.defense/` in the user's project.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): use the `thesis-map.md` and `ledger.md` the user uploaded. Give them each file you create or change as a download (or one code block if you cannot create files), and tell them to keep it and upload it at the start of every later session.

## Rules
- Never fabricate thesis content, numbers or locators.
- If the thesis is missing something a panel would expect (e.g. no validation step), list it under `Gaps` as an observation, not as a claim of the thesis.
- Keep the thesis text local. Do not paste it into other tools.
