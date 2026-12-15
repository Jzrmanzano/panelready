# PanelReady: slides for chat apps

<!-- Generated from skills/panelready-slides/ by `npx panelready chat`. Do not edit by hand. -->

This file holds the panelready-slides skill. For the user: attach it only in the chat where you check your slides or your talk, with the deck and `extract.py` (for the talk, also the script or transcript, `panelready-talk.md` and `talk.py`). Follow it together with
`panelready.md`, whose rules for chat apps apply here too. `templates/...` means the appendix at the end of this
file, or of `panelready.md` for a template that is not here.
`scripts/extract.py` means the attached `extract.py`: run it on the deck if you have a Python tool; otherwise
read the deck directly and say that chart values may be missing.

---

<!-- skill: panelready-slides -->
> **When to use:** PanelReady thesis defense prep. Use this whenever the user asks to check, review or proofread their thesis or capstone defense slides, deck or presentation (.pptx, PDF or exported text), or their spoken presentation (a script or a rehearsal transcript, with a time limit), especially when a .defense/ folder exists, or runs /slides. Checks every slide against the student's own thesis map (numbers, claims, chart values, speaker notes), lists the objectives and limitations the deck leaves out, times the talk slide by slide, and adds the questions the slides invite to the question bank. Not for designing or writing slides.

## PanelReady: Slide Check

A defense starts with the presentation, and panels question what is on the screen. A slide number that differs from Chapter 4 is the easiest catch a panel will ever get. This skill finds those before the panel does.

### Inputs
- The deck: `.pptx`, `.pdf`, or pasted slide text. Google Slides: File > Download as `.pptx` or PDF.
- `.defense/thesis-map.md` (in a chat app: the `thesis-map.md` the user uploaded). If it does not exist, run `panelready-intake` first.
- Optional: the talk (a script, the speaker notes they will read, or a rehearsal transcript) and the time limit. If the user gives one or asks whether their talk fits the time, also read `parts/talk.md` in this skill's folder and follow it.

### Procedure
1. Get the slide text, numbered by slide:
   - `.pptx`: run the script bundled in this skill's folder, then read the result:
     ```
     python3 <this skill's folder>/scripts/extract.py deck.pptx -o .defense/slides.md
     ```
     On Windows, use `py -3` if `python3` is not found. The output keeps slide order, bullet levels, tables, chart values, picture alt text and speaker notes. In a chat app with a Python tool, run the uploaded `extract.py` the same way.
   - `.pdf`: run the same script with `--slides` (it needs the `pypdf` package; if it is missing, ask the user whether to install it with `python3 -m pip install pypdf`, or read the PDF directly). Each page becomes a slide. Chart values pasted as images are not in the text: list those charts under **Check by eye**.
   - No Python: read the file however you can, and tell the user that chart values may be missing.
2. Go slide by slide. Split each slide's text, tables, chart values and speaker notes into separate assertions, and label each one against the map with the labels from `panelready-check`: `SUPPORTED`, `CONTRADICTS`, `NUMBER-MISMATCH`, `UNSUPPORTED`, `OVERCLAIM`, `OUTSIDE-THESIS`. (`EVASION` and `INCOMPLETE` do not apply to slides.)
   - **Rounding**: a figure that correctly rounds the thesis value (84.1 shown as 84) is `SUPPORTED`. A wrongly rounded figure is a `NUMBER-MISMATCH`.
   - **Derived figures** (percent change, totals, differences): recompute them from the thesis numbers. Correct: `SUPPORTED`, citing the inputs. Wrong: `NUMBER-MISMATCH`, showing the arithmetic.
   - **Speaker notes** count, because the student will say them out loud.
   - **Pictures** without alt text, and charts pasted as images: you cannot check them. List them for the student to check by eye.
3. Check what the whole deck leaves out:
   - **Objectives** (`O`): each should be presented with its answer. Flag every objective the deck never mentions, and every one the deck presents as answered while the map marks it `PARTIAL` or `NOT ANSWERED`. One with no results yet (the map marks it `PLANNED`, `PARTLY PLANNED` or `NOT PLANNED`, in a proposal or a pre-defense) should be presented with how it will be answered, and a result shown for it is `OUTSIDE-THESIS`.
   - **Limitations** (`L`): flag the deck if it states none. Panels trust students who name their limitations first.
   - **Exposure list**: flag each of the map's top 5 that the deck does not address, because the panel will.
4. Predict up to five panel questions these slides invite (e.g. a striking number, a chart with no baseline). Register each as a row in the **Questions** table of `.defense/ledger.md` (see `panelready-ledger`) so `panelready-spar` can ask them:
   ```
   | QID | Chapter | Severity | Map IDs | Question |
   | Q-C3-sample-size | Ch3 | high | M2, N1 | Your slide says 120 respondents. Which figure is right? |
   ```
   QID: `Q-` plus the chapter and a short slug, as in the example. Before adding a row, look for one with the same chapter and Map IDs, and reuse it instead. Do not log attempts: slides are not answers.
5. Write the report to `.defense/slides-check.md`, then show it to the user. In both, use the label names exactly as written above (`NUMBER-MISMATCH`, `CONTRADICTS`, ...), so the student can match them to the README and to `/check`:
   - **Fix first**: every `CONTRADICTS` and `NUMBER-MISMATCH`. Start each item with its label, then give the slide number, what the slide says, and what the thesis says (with locator), e.g. "`NUMBER-MISMATCH`, slide 3: says 120 respondents; the thesis says 118 (§3.3, Table 4.1)."
   - **All flagged assertions**: a table of Slide | Slide says | Label | Thesis says.
   - **Missing from the deck**: the objectives, limitations and exposure items from step 3.
   - **Check by eye**: pictures and charts you could not read.
   - **Questions these slides invite**: the QIDs registered in step 4.

### Storage
- Coding agents: save the report to `.defense/slides-check.md` and the slide text to `.defense/slides.md`.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): show the report, and give the user the updated `ledger.md` to download (or one code block if you cannot create files) so the new questions are kept.

### Rules
- Judge against the thesis map, not against the world. If the slide is right but the thesis says otherwise, flag it and say so.
- If a slide relies on something the map does not have, search the converted thesis for it as `panelready-check` describes (Grep, not whole files) before saying "not found in the thesis map". Never guess.
- Do not rewrite the slides. Say what to fix: the deck is the student's.
- Short quotes only (under 15 words) when citing the thesis.
