---
name: thesis-intake
description: Read a thesis, capstone or dissertation in full and build a structured thesis map (claims, numbers, method decisions, limitations, each with a locator) plus a ranked exposure list. Use before any mock defense or answer check, or when the user says "intake", "map my thesis" or "prepare my defense".
---

# Thesis Intake

Builds `.defense/thesis-map.md`, the single source of truth that every other PanelReady skill checks answers against.

## Inputs
- The thesis file(s): `.md`, `.txt`, `.docx`, `.pdf`, or pasted text. Convert to text first if needed.
- Optional: slides, abstract, the panel's names or fields.

## Procedure
1. Read the **whole** document. Do not skim, and do not rely on the abstract. If a file is too long to read in one pass, read it chapter by chapter and extend the map as you go.
2. Fill `templates/thesis-map.md` (in this skill's folder) and save it to `.defense/thesis-map.md` in the user's project (create the folder if needed).
3. Give every item an ID and a **locator** (chapter, section, page, table or figure). If the source has no page numbers, use chapter and section. If you cannot tell, write `locator unknown`. Never invent one.
4. Record only what the text says. Quote or tightly paraphrase. Do not add what the thesis "should" say.
5. Build the **Exposure list** (below), then show the user the top 10 and ask whether the map misread anything.

## What to extract
| Block | ID | Content |
|---|---|---|
| Meta | - | Title, level (undergraduate capstone / master's / PhD), discipline, stated research questions or objectives |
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
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): give the user the finished map as a downloadable `thesis-map.md` (or one code block if you cannot create files) and tell them to keep it and upload it at the start of every later session.

## Rules
- Never fabricate thesis content, numbers or locators.
- If the thesis is missing something a panel would expect (e.g. no validation step), list it under `Gaps` as an observation, not as a claim of the thesis.
- Keep the thesis text local. Do not paste it into other tools.
