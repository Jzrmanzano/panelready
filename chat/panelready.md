# PanelReady: full instructions for chat apps

<!-- Generated from skills/*/SKILL.md by `npx panelready chat`. Do not edit by hand. -->

This file holds the shared core of PanelReady. Use it in ChatGPT, Gemini, Claude.ai or any chat app that
cannot load SKILL.md folders: add it to a Project together with `readiness.py`. Attach `extract.py`,
`render.py`, `stats.py` and `refs.py` only in the chat where you run intake, slides or revisions or make
the progress report, so later chats do not carry them. In Gemini, add it to a skill on its own: Gemini will
not use a skill that contains `.py` files.

Files that only some chats or some students need are separate, so other chats do not carry them:
- `panelready-intake.md`, the panelready-intake skill: attach it only in the chat where you run intake (a first intake, a resumed one or a revised thesis), with the thesis, `extract.py`, `render.py`, `stats.py` and `refs.py`.
- `panelready-revisions.md`, the panelready-revisions skill: attach it only in the chats where you record the panel's comments after a defense or check a revised thesis against them, with `render.py` (and `extract.py` if the comments are in a Word or PDF file).
- `panelready-qualitative.md`, for qualitative and mixed-methods studies: add it to the Project files only if the study is qualitative or mixed methods (in Gemini, attach it in each chat).
- `panelready-developmental.md`, for developmental studies, which build and evaluate a system: add it to the Project files only if the thesis builds a system (in Gemini, attach it in each chat).
- `panelready-feasibility.md`, for feasibility studies (market, technical, management and financial studies of a business or project): add it to the Project files only if the thesis is a feasibility study (in Gemini, attach it in each chat).
- `panelready-proposal.md`, for a proposal defense (a thesis with no results yet): add it to the Project files only while you prepare for a proposal defense (in Gemini, attach it in each chat).
- `panelready-pre-defense.md`, for a pre-defense (pre-oral or pre-final: some results in, others still to come): add it to the Project files only while you prepare for a pre-defense (in Gemini, attach it in each chat).
- `panelready-talk.md`, for the spoken presentation (a script or rehearsal transcript, and the time limit): attach it, with `talk.py`, only in the chat where you check your talk.
- `panelready-update.md`, for a revised thesis (intake update mode): attach it, with `panelready-intake.md`, only in the chat where intake updates the map for a revised thesis.
- `panelready-report.md`, for the progress report for your adviser and the defense card (Word files): attach it, with `render.py`, only in the chat where you make the report or the card.

## How the skills map to chat

| The user types | Follow skill |
|---|---|
| `intake` (and attaches the thesis and `panelready-intake.md`) | panelready-intake |
| `intake` with a revised thesis, the current map and ledger, `panelready-intake.md` and `panelready-update.md` | panelready-intake, update mode |
| `spar [live\|coach] [chapter or N]` | panelready-spar |
| `check <question> \| <answer>` | panelready-check |
| `slides` (and attaches the deck, or the talk with `panelready-talk.md` and `talk.py`) | panelready-slides |
| `ledger` (or `ledger report`, with `panelready-report.md` and `render.py`) | panelready-ledger |
| `team <names>` | panelready-team |
| `revisions` (with the panel's comments, or after a revised thesis went through intake, and `panelready-revisions.md`) | panelready-revisions |

A leading slash is optional. Plain requests like "practice my defense" map to the same skills.

## Files in a chat app

There is no `.defense/` folder in a chat app. Wherever a skill says `.defense/<file>`, use the copy the
user uploaded, and whenever you change one, give the user the full updated file to download and keep
(or one code block if you cannot create files). `templates/...` means the appendix at the end of this file.
`scripts/readiness.py` means the uploaded `readiness.py`: run it if you have a Python tool, otherwise apply
the readiness rules by hand and say so. `scripts/extract.py` means the uploaded `extract.py`: run it on
`.docx`, `.pptx` and `.pdf` files if you have a Python tool, otherwise read the file directly.
`parts/<name>.md` means this skill's section of `panelready-<name>.md`: read it only when the skill says to.
If the user has not added that file, ask them to add it from PanelReady's `chat/` folder before you go on; if
they cannot, go on without it and say what that leaves out.
Some skills are not in this file: `panelready-intake` (in `panelready-intake.md`), `panelready-revisions` (in `panelready-revisions.md`). When the user asks for one, or a skill here says to run
it or to follow one of its sections, and its file is not attached, ask the user to attach it from
PanelReady's `chat/` folder.

---

<!-- skill: panelready-spar -->
> **When to use:** PanelReady thesis defense prep. Use this whenever the user wants a mock defense, wants to practice or rehearse their thesis or capstone defense, says "spar", or runs /spar, especially when a .defense/ folder exists. Load it before asking the first panel question, because it sets which question comes first and how answers are logged. Runs a skeptical four-person panel that asks one grounded question at a time, follows up on weak answers, and prioritizes weak spots from the ledger.

## PanelReady: Mock Panel

### Preconditions
- `.defense/thesis-map.md` must exist. If not, run `panelready-intake` first.
- If `.defense/ledger.md` exists, run the readiness script with `--map` (see `panelready-ledger`) to see which questions are failed, stale, shaky or unasked, and which map items were never asked about. If it warns that there is no chapter list, register the thesis map's weak spots first, as `panelready-ledger` describes, so this session can ask them. Do this quietly: in live mode the student should not see the list.
- In a chat app with no project folder (ChatGPT, Gemini, Claude.ai), use the `thesis-map.md` and `ledger.md` the user uploaded instead. If they have none, start with `panelready-intake`.

### Setup (ask once, with defaults)
1. Level: undergraduate capstone / master's / PhD (default: from the map).
2. Mode:
   - `live` (default for full sessions): ask and wait. Give no feedback until the end, like a real panel.
   - `coach`: run `panelready-check` after every answer. Use for drilling.
3. Length: number of questions (default 12) or a chapter focus (e.g. "Chapter 4 only").
4. Team mode: if `.defense/team.md` exists, offer team mode (see `panelready-team`).
5. Session label: today's date plus the next free letter (e.g. `2026-12-02-b`). Use it for every attempt in this sitting.
6. Panel: if the ledger's `Panel:` line names no one, ask whether the student knows who will be on their panel: each member's field, and anything a member is known to ask about. It is optional. Write the answer in the `Panel:` line (see `panelready-ledger`), or `not known yet` if they do not know, so later sessions do not ask again.

### The panel
Rotate four personas. Tag every question with its persona.
- **Methodologist**: sampling, instruments, validity, why this method, threats to validity, whether each test fits the design and the data (why Slovin's formula, reliability and pilot testing, normality, Likert ratings treated as interval, cause-and-effect wording on a correlational design), and, when people took part, ethics review and consent.
- **Domain expert**: related work, theory, what the literature says, and what is new: the map's Related studies (`R`) and Research gap and contribution (`G`), e.g. "What does your system do that the one in R2 does not?"
- **Practitioner**: real-world use, who benefits, cost, deployment, "so what?".
- **Chair**: objectives and where each one is answered, scope, clarity, the contribution in one sentence (`G`), limitations, what you would do differently.

If the ledger's `Panel:` line names the real members, cast each one as the persona closest to their role and field (the real chair as the Chair, a statistician as the Methodologist, a specialist in the thesis's subject as the Domain expert, someone from industry as the Practitioner), and put their name after the persona in the question heading: `**Methodologist** (Dr. Santos)`. Within the order in **Choosing questions**, prefer questions in their fields, and bring in early what a member is known to ask about, grounded in a map ID like every question. A persona no member matches still asks, but less often.

In a qualitative, mixed-methods, developmental or feasibility study (the map's `Approach`; in an older map with none, judge from the method decisions), read the matching part in this skill's folder before the first question, because it changes what the panel presses on: `parts/qualitative.md` for `qualitative` or `mixed methods`, `parts/developmental.md` for `developmental`, `parts/feasibility.md` for `feasibility`. If the map's `Stage` is `proposal` or `pre-defense`, also read `parts/proposal.md` or `parts/pre-defense.md`, to match: those panels ask about the plan, since some or all results are not in yet.

### Choosing questions
Intake registers a question for each Fix item and each `high` or `med` Exposure item, so most of the items below are already in the Questions table, many as `unasked`. Ask those under their QID. Order of priority:
1. Questions the readiness script lists as `failed`, `stale` or `shaky`. Re-ask them under their existing QID. You may reword them.
2. **Fix before the defense** items. A panelist who spots one will press on it (severity `high`): ask about the figure itself, not about the error, and see whether the student repeats it.
3. Objectives the map marks `NOT ANSWERED` or `PARTIAL`. The Chair asks where each one is answered (severity `high`).
4. The rest of the Exposure list from the thesis map.
5. Questions the readiness script lists as `unasked`: registered but never asked, such as those `panelready-slides` added from the student's deck. Ask them under their existing QID. A `high` one keeps its chapter NOT READY until it is answered.
6. Remaining high-severity claims, methods, numbers, and the gap and contribution, starting with the items the script's **Map coverage** lists as not yet asked about.
7. Low-severity items, only if time remains.

Do not tell the student which questions are coming or what their ledger says before the session (e.g. "your trial-sampling answer failed, so I'll start there"): in live mode that gives the questions away. Readiness belongs in the debrief and `/ledger`.

Every question must be grounded: link it to at least one map ID (`O3`, `C3`, `M2`, `N5`) and give it a severity (`high`, `med`, `low`). Do not ask generic questions ("what are your limitations?") unless the user asks for a warm-up round. Phrase questions the way a real panelist would: short, direct, sometimes blunt.

**Keep IDs stable.** Before asking a new question, check the ledger's Questions table. If a question with the same chapter, map IDs and concern is already there, reuse its QID. Otherwise register the new question before logging its attempt.

### Running the session
1. Ask one question. Wait for the answer. Never answer for the student. Head each question with the panelist, its map IDs and its severity, so the student can see what it targets:
   ```
   **Methodologist** · `M4` `N5` · high severity

   > Why did you choose convenience sampling for the timed trial?
   ```
2. **Follow-ups**: if the answer is vague, evasive or contradicts the map, ask up to two follow-ups that probe the exact gap (e.g. "You said 120 participants. Your Table 4.1 says otherwise. Which is it?"). Then move on. A question and its follow-ups are one attempt, graded together (see **Follow-ups in a mock panel** in `panelready-check`).
3. In `coach` mode, run `panelready-check` once the question and its follow-ups are done, and show the feedback before the next question.
4. In `live` mode, silently run `panelready-check` once the question and its follow-ups are done, and keep the results for the debrief.
5. Log one row per question, follow-ups included (in team mode, one per member who answered, with their name), to the ledger under the question's QID and this session's label, with its labels.

### Debrief (end of session)
1. Overall result: count of SOLID / SHAKY / FAILED.
2. The three weakest answers, each with the flagged assertions and locators.
3. Patterns (e.g. "numbers drift under pressure", "you skip limitations"): within this session, and any the readiness script lists across sessions (run it again after logging).
4. Next steps: which questions to re-drill, and the command to run (`/ledger`).

### Rules
- Stay in character as a panel during the session. Step out only for setup, stopping, or the debrief.
- Stop immediately if the user says stop.
- Ask in the thesis's language, or in another one if the student asks (Filipino, for example). Accept answers in any language, Taglish included, and never comment on the language during the session: the answer check grades the content. If the student asks for help with their English, give it in the debrief, apart from the grades.
- Never invent thesis content. If the user's answer raises something not in the map, and `panelready-check` cannot find it in the converted thesis either, treat it as `OUTSIDE-THESIS` and ask where it comes from.
- Read the map and ledger once, at the start of the session, not before every question: they do not change except for the rows you add.
- Remind the user once, in the debrief, that this is practice and their adviser's guidance comes first.

---

<!-- skill: panelready-check -->
> **When to use:** PanelReady thesis defense prep. Use this whenever the user wants an answer to a thesis or capstone defense question checked, graded or reviewed against their thesis, including answers given during a PanelReady mock panel, especially when a .defense/ folder exists, or runs /check. Labels each claim in the answer (contradiction, number mismatch, unsupported, overclaim, outside the thesis, evasion) with locators, grades it SOLID, SHAKY or FAILED, and logs it. Not for homework, exam answers or code.

## PanelReady: Answer Check

Panels often catch a student contradicting their own thesis, quoting the wrong number, or claiming more than the evidence shows. This skill checks for exactly that.

### Inputs
- The question (panel question or user-supplied).
- The student's answer, typed or transcribed.
- `.defense/thesis-map.md` (in a chat app: the `thesis-map.md` the user uploaded). If it does not exist, run `panelready-intake` first.

### Procedure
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

4. Grade the answer:
   - `FAILED`: any `CONTRADICTS`, `NUMBER-MISMATCH`, or `EVASION` on a point central to the question.
   - `SHAKY`: any `UNSUPPORTED`, `OVERCLAIM`, or `OUTSIDE-THESIS` central to the question; any `CONTRADICTS` or `NUMBER-MISMATCH` anywhere else in the answer, because a panelist catches a wrong figure said in passing as quickly as one in the main point; or heavy hedging.
   - `SOLID`: everything central is `SUPPORTED`, nothing in the answer contradicts the thesis or misstates its figures, and the question is answered or correctly deferred to a listed limitation or scope exclusion.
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

### Follow-ups in a mock panel
A panel question and its follow-ups are one attempt: grade the whole exchange once, after the last follow-up, and log one row.
- Label every assertion in every answer. An error the student corrects only after a follow-up keeps its label: the panel heard it. A slip the student corrects unprompted, in the same answer, is not flagged.
- If the student corrected an error only after a follow-up challenged it, the grade is `SHAKY` at best, even though the correction is right (a central `CONTRADICTS` or `NUMBER-MISMATCH` is still `FAILED`). In the feedback, say the correction was right, and that the panel should not have had to ask.
- A follow-up that only asked for more detail, after an answer with nothing flagged, does not limit the grade.
- In team mode, a follow-up put to another member is that member's own attempt, logged with their name.

### Limitations and scope
"We did not study that, and Section 1.5 says so" is a good defense answer, not a dodge. When the student defers to a limitation or scope exclusion:
- Listed in the map and covering the question: `SUPPORTED`. The answer can be `SOLID`, especially if the student says what the limit means for the results.
- Not listed in the map: `UNSUPPORTED`. The panel will ask where the thesis says so.
- Listed, but the question is about something the thesis does claim: the deferral does not answer it. Label the dodge `EVASION`.

When the answer reaches past a limitation instead of deferring to it (the trial used one college, the answer says "every student"), label it `OVERCLAIM`, not `CONTRADICTS`: a limitation says the evidence stops short, not that the opposite is true. Use `CONTRADICTS` only when the thesis states the opposite, such as a scope exclusion (`S`) the answer claims to cover.

### Study approach
In a qualitative, mixed-methods, developmental or feasibility study (the map's `Approach`; in an older map with none, judge from the method decisions), read the matching part in this skill's folder before grading, and apply it with the rules here: `parts/qualitative.md` for `qualitative` or `mixed methods`, `parts/developmental.md` for `developmental`, `parts/feasibility.md` for `feasibility`. If the map's `Stage` is `proposal` or `pre-defense`, also read `parts/proposal.md` or `parts/pre-defense.md`, to match. In a mock panel, read it once for the session.

### Related work and what is new
"What is new compared with X?" is judged against the map's Related studies (`R`) and Research gap and contribution (`G`) blocks:
- `SUPPORTED`: the difference the student names is the one the thesis states (the R item's stated difference, or a G item).
- `CONTRADICTS`: the student says a related study lacks something the thesis says it has, or calls new something a related study in the thesis already does.
- `UNSUPPORTED`: a gap or contribution the thesis never states.
- `OVERCLAIM`: "the first", "the only" or "nobody has done this" when the thesis states a narrower gap, or when the claim rests only on the studies the thesis reviewed, even if the thesis itself says "the first". Suggest the narrower wording ("among the systems we reviewed").
- `OUTSIDE-THESIS`: a study or system the thesis does not discuss (search the converted thesis first, as below). The panel will ask why it is not in Chapter 2.

### Design and statistics
- Cause-and-effect wording ("improves", "affects", "leads to") about a result the design cannot show as a cause (a correlational or descriptive design, or groups the researcher did not assign: see the map's design decision) is `OVERCLAIM`, even when the thesis uses the same wording. Tell the student the design shows a relationship, not a cause.
- An assumption check, validation, pilot test or reliability figure the thesis does not report ("the data were normal", "our alpha was .89") is `OUTSIDE-THESIS`.

### Rules
- Judge against the thesis text in the map, not against what is true in the world. If the student is right but the thesis says otherwise, flag it as `OUTSIDE-THESIS` or `CONTRADICTS` and say so.
- If the map has no entry for something the answer relies on (often a figure from a large table, which the map summarizes), search the converted thesis for it before judging: `.defense/thesis/` or `.defense/thesis.md`, or the thesis file itself if it was Markdown or text. Use Grep for the figure or a key phrase rather than reading whole files. If you find it, judge it from the matching text, cite the nearest page marker above the match, and add it to the map as a new item (next free ID) so it is found directly next time. If there is no converted thesis (as in a chat app), or the search finds nothing, say "not found in the thesis map" rather than guessing.
- If the answer repeats a figure or statement listed under **Fix before the defense**, label it `SUPPORTED` (it matches the text) but tell the student that the text itself is wrong there, show the F item's evidence, and advise them to correct it or acknowledge it before the panel catches it. Grade the answer `SHAKY` at best, even if everything else is supported: a panelist can show the error on the spot, so the answer is not ready until the student corrects or acknowledges it. An answer that gives the corrected figure, or names the error, can be `SOLID`.
- Be specific and calm. Never insult. Never write the answer for the student by default: this is practice, and the answer must be theirs.
- Grade what the answer says, not the language it is said in. An answer in Filipino, Taglish or any other language, or with grammar slips, is graded on its content alone, and a number said in words is the same figure ("isang daan at labing-walo" is 118). Quote the student's own words. Write the feedback in the language the student writes to you in, keeping the label names as they are. Help with their English only if they ask, after the grade and apart from it.
- Short quotes only (under 15 words) when citing the thesis.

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
2. Go slide by slide. Split each slide's text, tables, chart values and speaker notes into separate assertions, and label each one against the map with the labels from `panelready-check`: `SUPPORTED`, `CONTRADICTS`, `NUMBER-MISMATCH`, `UNSUPPORTED`, `OVERCLAIM`, `OUTSIDE-THESIS`. (`EVASION` does not apply to slides.)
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

---

<!-- skill: panelready-ledger -->
> **When to use:** PanelReady thesis defense prep. Use this whenever a PanelReady answer has been graded and needs logging, or the user asks whether they are ready for their defense, wants their defense progress or what to drill next, or runs /ledger. Keeps the question bank and the append-only record of graded answers, and computes per-chapter readiness with a script.

## PanelReady: Defense Ledger

`.defense/ledger.md` holds:
- A **Chapters** line: the thesis's body chapters, in order, e.g. `Chapters: Ch1, Ch2, Ch3, Ch4, Ch5`. Intake fills it in.
- A **Defense date** line, e.g. `Defense date: 2026-12-18`. Whenever the user gives their defense date, or says it moved, set it (add the line under `Chapters:` if it is missing).
- A **Panel** line: the real panel members, separated by semicolons, each with their name, role and field, and anything they are known to ask about, e.g. `Panel: Dr. Ana Santos, chair, educational statistics; Engr. Ben Cruz, member, software engineering, always asks about data privacy`. `panelready-spar` casts them as its panelists. Whenever the user names their panel, or it changes, set it (add the line under `Defense date:` if it is missing).
- **Questions**: the question bank. It makes sure the same question always keeps the same ID, which readiness depends on. Intake registers the thesis map's weak spots here before any practice, so readiness counts them from the start.
- **Attempts**: an append-only log of every graded answer.

Readiness is computed by `scripts/readiness.py`, not by opinion. Create the file from `templates/ledger.md` in this skill's folder if it is missing.

### Questions table
```
| QID | Chapter | Severity | Map IDs | Question |
|-----|---------|----------|---------|----------|
```
- One row per distinct question. Register a question the first time it is asked or checked, before logging its attempt.
- **Same question, same QID.** Before registering, look for a row in the same chapter whose Map IDs and concern match. If there is one, reuse its QID, even if the new wording is different.
- `QID`: chapter plus a short slug, e.g. `Q-C3-sample-size`. Never rename, reuse or delete a QID. You may improve the wording in the Question cell.
- `Chapter`: a label from the Chapters line (`Ch3`).
- `Map IDs`: the thesis map items the question targets, comma-separated (e.g. `M2, N1`).
- `Severity`: `high`, `med` or `low`. Readiness uses this value.
- Never put a `|` character inside a cell.

### Attempts table
```
| QID | Chapter | Severity | Topic | Session | Grade | Labels | Member |
|-----|---------|----------|-------|---------|-------|--------|--------|
```
- Append one row per graded attempt at the end of the file. Never edit or delete rows. If the user disputes a grade, add a new row and note the dispute in the debrief.
- Copy `Chapter` and `Severity` from the Questions table. `Topic`: a few words.
- `Session`: date plus a letter, e.g. `2026-12-02-a`. Use one label for a whole sitting, and the next letter for another sitting on the same day.
- `Grade`: `SOLID`, `SHAKY` or `FAILED`, or an event that `panelready-intake` writes when the thesis is revised:
  - `RESET`: the thesis changed under this question, so earlier attempts no longer count.
  - `RETIRED`: everything the question was about was removed, or its weak spot was fixed before it was ever asked, so it no longer counts.
- `Labels`: every label the answer check gave other than `SUPPORTED`, comma-separated (e.g. `NUMBER-MISMATCH, OVERCLAIM`), or `-` if there were none. Leave it empty on `RESET` and `RETIRED` rows.
- `Member`: in team mode, the member who answered. Otherwise leave it empty.
- **An older ledger** whose Attempts header ends at `Grade`: add `Labels | Member |` to the header row and `--------|--------|` to its separator before appending. That is the one edit allowed above the last row; never change the old rows themselves.

### Readiness rules
Per question, counting only attempts after its latest `RESET` or `RETIRED` event:
- `retired`: the latest event is `RETIRED` and there is no attempt after it. Ignored for readiness.
- `unasked`: registered in the Questions table but never attempted (e.g. a weak spot intake registered, or a question `panelready-slides` added).
- `stale`: reset, with no attempt since.
- `failed`: the latest attempt is `FAILED`.
- `solid`: the latest two attempts are `SOLID` and are from **different sessions**.
- `shaky`: anything else.

With a defense date, a `solid` question last answered 14 or more days ago goes back on the drill list as `review`. It still counts as solid.

Per chapter, ignoring retired questions:
- `READY`: the chapter has at least one `high` question, every `high` question is `solid`, and no question at all is `failed`. A registered `high` question that was never asked is not `solid`, so it keeps the chapter `NOT READY`.
- `NOT READY`: otherwise.
- `NO HIGH-SEVERITY QUESTIONS YET`: the chapter has only `med` or `low` questions, so readiness cannot be judged.
- `NOT STARTED`: the chapter is on the Chapters line but has no questions at all.

### Running
Run the script bundled in this skill's folder, with the thesis map:
```
python3 <this skill's folder>/scripts/readiness.py .defense/ledger.md --map .defense/thesis-map.md
```
On Windows, use `py -3` (or `python`) if `python3` is not found. In a chat app with a code tool (e.g. ChatGPT), run the uploaded `readiness.py` on the uploaded ledger and map. If Python is not available at all, apply the rules by hand and say so.

Present, in this order and leaving out any part the script did not print:
1. The defense date and the pace: the days left, and how many solid answers a day make every chapter READY in time.
2. The readiness table.
3. The "Drill next" list (failed first, then stale, then unasked, then shaky, then review; higher severity first).
4. **Patterns**: labels flagged in two or more answers, across sessions. Put each into words (e.g. "NUMBER-MISMATCH in 5 answers, 4 of them in Ch4: your Chapter 4 figures drift. Memorize Table 4.2.").
5. **By member** (team mode): each member's own results and what they should drill.
6. **Map coverage**: the map items no question has touched yet. Mention the objectives and method decisions not yet asked about; the panel can ask about any of them.

If the script prints **Warnings**, act on them, then run it again:
- A graded QID that is not registered: add its row to the Questions table.
- Possible duplicate questions (same chapter and Map IDs): tell the user, and use the older QID from now on.
- No chapter list: the ledger was started before intake registered the thesis map's weak spots. Register them now, as `panelready-intake` describes under **Registering the weak spots**, reading only the thesis map (its Fix and Exposure lists hold everything needed; do not read the thesis again). If the Exposure list gives no severities (an older map), use `high` for objectives that are `NOT ANSWERED` or `PARTIAL` and for the top five items, and `med` for the rest. Tell the user that readiness now counts these weak spots, so chapters that looked READY may not be any more.
- Rows with more cells than the header: add the missing columns to the header row (see **Attempts table**).
- An unknown label: use the label names from `panelready-check` from now on. Do not edit the old row.
- A defense date that is not a date: rewrite the line as `Defense date: YYYY-MM-DD`, asking the user if you do not know the date.

### Progress report
For a Word progress report for the adviser, or the one-page defense card, read `parts/report.md` in this skill's folder and follow it.

### Storage
- Coding agents: the ledger lives at `.defense/ledger.md` in the user's project.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): start from the ledger the user uploads. After logging, give them the full updated `ledger.md` to download (or one code block if you cannot create files) and tell them to replace their old copy. Never drop old rows.

### Rules
- Report what the script says. Do not soften a `NOT READY` or a `NOT STARTED`.
- Readiness here means "your practice results are consistent". It is not a prediction of the real defense.

---

<!-- skill: panelready-team -->
> **When to use:** PanelReady thesis defense prep for group capstones. Use this whenever a team or group is preparing a capstone or thesis defense together, or the user runs /team. Maps who built and can explain each part of the thesis, finds topics that only one member can defend, and points panel questions at the right member.

## PanelReady: Team Defense

Group defenses often fail on one question: the panel asks a member about a part they did not build. This skill finds those gaps before the panel does.

### Inputs
- `.defense/thesis-map.md`
- Team member names and which parts each one built or wrote.

### Procedure
1. Ask for the members and their parts. Map each chapter, claim (`C`), method decision (`M`) and number (`N`) to an **owner**.
2. For each member and each section, ask for a self-rating of how well they can explain it:
   `2` = could defend it alone, `1` = partly, `0` = could not.
3. Write `.defense/team.md` (in a chat app with no project folder, give it to the user as a downloadable `team.md` to keep):
   - **Ownership matrix**: section x member, with owner and ratings.
   - **Single points of failure**: sections where only one member rates `2`. If that member is absent or blanks, nobody can cover.
   - **Blind spots**: sections where nobody rates `2`.
4. Propose a **study plan**: for each single point of failure and blind spot, name **one** member who should learn it (not "Ana or Ben": pick the one with the higher rating, and on a tie the one with fewer other sections to learn), who teaches them (the member who rates `2`; a blind spot has none, so they learn it from the thesis text and check it with the adviser), and which questions (by map ID) they should drill.

### In a mock panel
In team mode, `panelready-spar` should:
- Ask "who built this part?" style questions, then redirect the follow-up to a **different** member than the owner.
- Ask each member the questions from sections they rated `0` or `1`.
- Log each answer with the member's name in the ledger's `Member` column, so the readiness script shows each member's own results (**By member**) next to the team's readiness per chapter.

### Rules
- Ratings are self-reported. Say so when presenting the matrix.
- Do not rank or judge members. The goal is coverage.

---

## Appendix: templates

### templates/ledger.md

````markdown
# Defense Ledger

The thesis's body chapters, in order (intake fills this in). A chapter with no questions shows as NOT STARTED.

Chapters:

The defense date as YYYY-MM-DD, once the student knows it. Readiness then counts the days left.

Defense date:

The panel members, once the student knows them: each one's name, role and field, and anything they are known to ask about, separated by semicolons. The mock panel casts them as its panelists.

Panel:

## Questions

One row per distinct question. Reuse the QID whenever the same question comes up again. Never rename or delete a QID.

| QID | Chapter | Severity | Map IDs | Question |
|-----|---------|----------|---------|----------|

## Attempts

Append-only. One row per graded attempt. Do not edit old rows. Labels: the answer check's labels, or `-` for none. Member: only in team mode.

| QID | Chapter | Severity | Topic | Session | Grade | Labels | Member |
|-----|---------|----------|-------|---------|-------|--------|--------|
````
