---
name: panelready-slides
description: PanelReady thesis defense prep. Checks a defense slide deck against the student's own thesis map, slide by slide (numbers, claims, chart values, speaker notes), and lists the objectives, limitations and weak spots the deck leaves out. Use when the user asks to check their defense slides or presentation, shares a .pptx or PDF deck for PanelReady, or runs /slides. Not for designing or writing slides.
---

# PanelReady: Slide Check

A defense starts with the presentation, and panels question what is on the screen. A slide number that differs from Chapter 4 is the easiest catch a panel will ever get. This skill finds those before the panel does.

## Inputs
- The deck: `.pptx`, `.pdf`, or pasted slide text. Google Slides: File > Download as `.pptx` or PDF.
- `.defense/thesis-map.md` (in a chat app: the `thesis-map.md` the user uploaded). If it does not exist, run `panelready-intake` first.

## Procedure
1. Get the slide text, numbered by slide:
   - `.pptx`: run the script bundled in this skill's folder, then read the result:
     ```
     python3 <this skill's folder>/scripts/extract.py deck.pptx -o .defense/slides.md
     ```
     On Windows, use `py -3` if `python3` is not found. The output keeps slide order, bullet levels, tables, chart values, picture alt text and speaker notes. In a chat app with a Python tool, run the uploaded `extract.py` the same way.
   - `.pdf`: read it directly. Each page is a slide.
   - No Python: read the file however you can, and tell the user that chart values may be missing.
2. Go slide by slide. Split each slide's text, tables, chart values and speaker notes into separate assertions, and label each one against the map with the labels from `panelready-check`: `SUPPORTED`, `CONTRADICTS`, `NUMBER-MISMATCH`, `UNSUPPORTED`, `OVERCLAIM`, `OUTSIDE-THESIS`. (`EVASION` does not apply to slides.)
   - **Rounding**: a figure that correctly rounds the thesis value (84.1 shown as 84) is `SUPPORTED`. A wrongly rounded figure is a `NUMBER-MISMATCH`.
   - **Derived figures** (percent change, totals, differences): recompute them from the thesis numbers. Correct: `SUPPORTED`, citing the inputs. Wrong: `NUMBER-MISMATCH`, showing the arithmetic.
   - **Speaker notes** count, because the student will say them out loud.
   - **Pictures** without alt text, and charts pasted as images: you cannot check them. List them for the student to check by eye.
3. Check what the whole deck leaves out:
   - **Objectives** (`O`): each should be presented with its answer. Flag every objective the deck never mentions, and every one the deck presents as answered while the map marks it `PARTIAL` or `NOT ANSWERED`.
   - **Limitations** (`L`): flag the deck if it states none. Panels trust students who name their limitations first.
   - **Exposure list**: flag each of the map's top 5 that the deck does not address, because the panel will.
4. Predict up to five panel questions these slides invite (e.g. a striking number, a chart with no baseline). Register each in the ledger's Questions table (see `panelready-ledger`), reusing existing QIDs, so `panelready-spar` can ask them. Do not log attempts: slides are not answers.
5. Write the report to `.defense/slides-check.md` and show it:
   - **Fix first**: every `CONTRADICTS` and `NUMBER-MISMATCH`, with the slide number, what the slide says, and what the thesis says (with locator).
   - **All flagged assertions**: a table of Slide | Slide says | Label | Thesis says.
   - **Missing from the deck**: the objectives, limitations and exposure items from step 3.
   - **Check by eye**: pictures and charts you could not read.
   - **Questions these slides invite**: the QIDs registered in step 4.

## Storage
- Coding agents: save the report to `.defense/slides-check.md` and the slide text to `.defense/slides.md`.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): show the report, and give the user the updated `ledger.md` to download (or one code block if you cannot create files) so the new questions are kept.

## Rules
- Judge against the thesis map, not against the world. If the slide is right but the thesis says otherwise, flag it and say so.
- If a slide relies on something the map does not have, say "not found in the map" rather than guessing.
- Do not rewrite the slides. Say what to fix: the deck is the student's.
- Short quotes only (under 15 words) when citing the thesis.
