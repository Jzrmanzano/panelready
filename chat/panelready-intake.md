# PanelReady: intake for chat apps

<!-- Generated from skills/panelready-intake/ by `npx panelready chat`. Do not edit by hand. -->

This file holds the panelready-intake skill. For the user: attach it only in the chat where you run intake (a first intake, a resumed one or a revised thesis), with the thesis, `extract.py`, `render.py`, `stats.py` and `refs.py`. Follow it together with
`panelready.md`, whose rules for chat apps apply here too. `templates/...` means the appendix at the end of this
file, or of `panelready.md` for a template that is not here.
`scripts/render.py` means the attached `render.py`: if you have a Python tool, run it on the thesis map and
give the user the `thesis-map.docx` and `defense-card.docx` it writes; otherwise skip it. Never write those
documents yourself.
`scripts/stats.py` and `scripts/refs.py` mean the attached `stats.py` and `refs.py`: run them if you have a
Python tool; otherwise skip them and say so.

---

<!-- skill: panelready-intake -->
> **When to use:** PanelReady thesis defense prep. Use this whenever the user wants to prepare for a thesis, capstone or dissertation defense (a proposal defense, a pre-defense or the final one), says "intake" or "map my thesis", shares a thesis, a research proposal or a revised version of either for PanelReady, or runs /intake. Reads the whole thesis and builds the thesis map (objectives and where each is answered or planned, claims, numbers, method decisions, limitations, related studies, the research gap and contribution, each with a locator) and a ranked list of likely panel targets. On a revised thesis it updates the map without losing practice history. Not for summarizing, proofreading or grading papers.

## PanelReady: Thesis Intake

Builds `.defense/thesis-map.md`, the single source of truth that every other PanelReady skill checks answers against.

### Inputs
- The thesis: `.docx`, `.pdf`, `.md`, `.txt`, or pasted text.
- Optional: slides, abstract, the panel's names or fields, the defense date.

#### Reading the file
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

#### Long theses
`--split` writes one file per chapter (long sections in parts) to `.defense/thesis/`, and an `index.md` listing each part's pages and size. Read `index.md` first, then work through the parts in order:
- **Chapters**: read each one in full. After each chapter, add its items to the map file (see **Writing the map**), so a long session never loses work. Until the last part is done, keep Meta's `Read:` line as `in progress: <parts read so far>`, so a stopped intake can be resumed; replace it with what was read once the map is finished.
- **Front matter**: read the abstract, the definition of terms and the notations (they feed Terms). Skim the rest.
- **Appendices**: read closely the ones that hold instruments, results, statistical tables, or anything the body cites. For source code, raw data, letters, certificates and screenshots, note what they are and where they start (list them under Appendices in Meta) without mapping them line by line.
- **References**: do not read them. `refs.py` checks them against the body (see **Fix before the defense**). Without Python, check only that the sources the body relies on are listed.

### Which mode
- No thesis map yet: **first intake**.
- A thesis map exists and its `Read:` line in Meta starts with `in progress`: an earlier intake stopped part way (for example, at a usage limit). **Resume** it: keep everything already mapped and continue from the first part not yet read. Do not re-read the parts listed as read, or the whole converted thesis: the map already holds what they contain, and reading them again spends the limit that stopped the intake. For the checks in **Fix before the defense** (the Slovin sample size, test results, sums and percentages), take the figures from the map's Numbers and Method decisions. Search an earlier part with Grep only for a figure or statement the map lacks, and never read the part in full after the search. Do not use update mode.
- A finished thesis map exists: **update mode**. Read `parts/update.md` in this skill's folder and follow it. Never rebuild an existing map from scratch, because the question history in the ledger points at its IDs.

### First intake
1. Read the **whole** body of the thesis, every chapter. Do not skim chapters, and do not rely on the abstract. For a long thesis, follow **Long theses** above.
2. Copy `templates/thesis-map.md` (in this skill's folder) to `.defense/thesis-map.md` in the user's project (create the folder if needed), set `Version: v1`, and fill it as you read (see **Writing the map**).
3. Give every item an ID and a **locator** (chapter, section, page, table or figure). If the source has no page numbers, use chapter and section. If you cannot tell, write `locator unknown`. Never invent one.
4. Record only what the text says. Quote or tightly paraphrase. Do not add what the thesis "should" say.
5. **Trace every objective** (see below) once the other blocks are filled.
6. **Check the thesis against itself** and fill **Fix before the defense** (see below).
7. Build the **Exposure list** (below), then fill **At a glance** with the real counts.
8. **Register the weak spots** in the ledger (see below).
9. Make the Word copy and reply to the student as set out in **Presenting the map**.

### What to extract
| Block | ID | Content |
|---|---|---|
| Meta | - | Title, level (undergraduate capstone / master's / PhD), discipline, approach (see **Study approach**), stage (see **Which defense**), map version, source file |
| Objectives | O1.. | Each stated objective, research question or hypothesis, in the thesis's order and numbering, with where it is answered and a status |
| Fix before the defense | F1.. | Errors inside the thesis: figures that do not add up, and statements that contradict each other, with the evidence and every locator |
| Related studies | R1.. | The studies and existing systems the thesis compares itself with: what each did or found, and how the thesis says it differs (see **Related work, gap and contribution**) |
| Research gap and contribution | G1.. | Each gap the thesis states and each sentence on what it contributes or what is new, as written, marked `gap` or `contribution` |
| Claims | C1.. | Each assertion the thesis makes: statement, locator, evidence offered, strength of wording (e.g. "shows", "suggests", "improves") |
| Numbers | N1.. | Sample sizes and counts, headline results and metrics, dates, and every figure an objective, claim, conclusion or the abstract uses, with units, meaning and locator. For a large data table (item-by-item survey results, raw scores), record its key figures (totals, means, the highest and lowest rows, any the text discusses) and the table's locator, not every cell |
| Method decisions | M1.. | Each choice (research design, sample, instrument, statistical test, development model, tool, framework, algorithm) and the justification **as stated**. If none, write `NO JUSTIFICATION IN TEXT` |
| Limitations | L1.. | Limitations and delimitations the thesis admits |
| Scope exclusions | S1.. | Things the thesis says it does not cover |
| Terms | T1.. | Key terms and how the thesis defines them |

Keep every cell short: a tight paraphrase or a quote of at most about 15 words. The locator points to the full text, and every later session reads the whole map, so a lean map saves the student's usage limit each time.

### Study approach
Set **Approach** in Meta from the methodology chapter: `quantitative`, `qualitative`, `mixed methods`, `developmental` (the study builds and evaluates a system), or `feasibility` (the study assesses whether a business or project is viable). The panel and the answer check read it. A map made before this line existed has none: add it in update or resume mode.

Some approaches have their own instructions, kept in separate files so that other studies do not load them. As soon as you know the approach (the abstract usually says), read the part in this skill's folder and follow it along with this file:
- `qualitative` or `mixed methods`: `parts/qualitative.md`.
- `developmental`: `parts/developmental.md`.
- `feasibility`: `parts/feasibility.md`.

A study can need both, such as a system evaluated through interviews.

### Which defense
Set **Stage** in Meta:
- `proposal`: the thesis has no results yet (usually Chapters 1-3, with the method in the future tense: "will be surveyed").
- `pre-defense`: the defense before the final one (pre-oral or pre-final), usually on a thesis with results for some objectives but not all (a system built but not yet evaluated, data gathering still going on).
- `final`: otherwise.

If the student says which defense is coming, use that. A map with no Stage line is `final`.

For a proposal or a pre-defense, read `parts/proposal.md` or `parts/pre-defense.md` in this skill's folder and follow it along with this file. A proposal traces each objective to its plan, since it has no results, and maps the timeline and resources the plan depends on. A pre-defense traces each objective to its results where they are in and to the plan where they are not, and maps what changed since the proposal and what is left.

### Related work, gap and contribution
The Domain expert's "What is new compared with X?" is judged against two blocks, filled from Chapter 2 (the review of related literature, its synthesis or comparison table) and from wherever the thesis states its gap and contribution:
- **Related studies** (`R`): the studies and existing systems the thesis compares itself with, in the synthesis, a comparison table or the statement of the gap. One row each: what it did or found, and how the thesis says its own study differs (`not stated` if it does not say). Do not map every source the review cites; the locator leads to the rest.
- **Research gap and contribution** (`G`): each gap the thesis states (kind `gap`), and each sentence on what the study adds or what is new (kind `contribution`), often in the synthesis, the significance of the study or the conclusion. A claim to be "the first" or "the only" is a contribution item. This block is not the `Gaps` list at the end of the map, which records what the thesis lacks.
- A theoretical or conceptual framework (e.g. TAM, the IPO model) is a method decision.

Add to the Exposure list:
- No stated gap or contribution: `[high]`. Likely question: "What does your study add that the studies in your Chapter 2 do not?"
- A gap the mapped related studies do not show (none of them is said to lack it), or related studies with no stated difference: `[med]`.
- A claim to be the first or the only one that rests only on the studies the thesis reviewed (`overclaim risk`): `[med]`.

A related study that already does what a gap or contribution says nobody does is a contradiction inside the thesis: list it under **Fix before the defense**.

### Studies with human participants
If people took part (respondents, interviewees, patients, students, test users or evaluators), or the study used records about people (patient or student records), the panel will expect the thesis to say how they were protected. Look in the methodology and in the appendix list for:
- **Ethics review**: the committee, and any approval or protocol number.
- **Consent**: informed consent; for minors, parental consent and the child's assent; for records, permission to use them.
- **Data privacy**: how identities and data were kept confidential, or records de-identified.

Map what the thesis says as method decisions, with locators. A consent form or clearance certificate in the appendices counts. Judge only whether the thesis describes these, not whether they were adequate. List what it leaves out under `Gaps`, and add it to the Exposure list, tied to the map ID of the decision on who took part:
- `[high]`: patients, minors or other vulnerable groups; sensitive topics such as health, mental health or abuse; or an intervention given to people.
- `[med]`: other interviews and experiments, and any data that identifies people.
- `[low]`: an anonymous survey of adults on a topic that is not sensitive, such as rating a system.

### Writing the map
Writing is the most expensive part of an intake, so write each item once:
- Add rows with small edits: after each chapter, append its new rows to the tables they belong in. Never rewrite the whole file, which costs the full map again every time.
- Do not read the map back to check what you wrote: the edit already confirms it.
- Fill **At a glance**, **Fix before the defense** and the **Exposure list** at the end, when every chapter is in.

### Tracing objectives
"Where did you answer Objective 3?" is one of the most common panel questions. In a proposal or a pre-defense, trace the objectives as its part says. For each objective, find the results (`C`, `N` items) that answer it and where the conclusion states the answer. Fill **Answered by** with those map IDs and **Where answered** with their locators, then set **Status**:
- `ANSWERED`: a result addresses the objective directly, and the conclusion states the answer.
- `PARTIAL`: only part of it is addressed (e.g. one of two sub-questions), or there is a result but the conclusion never answers the objective, or the conclusion answers it without a result behind it.
- `NOT ANSWERED`: no result addresses it.

Judge only from the text. If an objective is answered somewhere unexpected (e.g. an appendix), it still counts: give that locator.

### Fix before the defense
Check the thesis against itself. These are errors a panelist can catch on the spot, so they get their own list, separate from the Exposure list:
- **Figures that do not add up**: recompute every derived figure from the values the thesis gives: means and grand means of table rows, totals, percentages, and metrics from confusion-matrix counts (accuracy, precision, recall, F1). Flag a stated figure that does not match its inputs, or counts that do not fit the stated sample size. Put the arithmetic in **Evidence**.
- **Test results that do not fit**: find every reported test result (t, F, r, chi-square or z, with its p) by searching the converted thesis for `p =`, `p <`, `p-value` and `Sig`, so a long thesis need not be read again. Run them all through the script bundled in this skill's folder, each as one argument that starts with its locator:
  ```
  python3 <this skill's folder>/scripts/stats.py "Table 4.3: t(58) = 2.10, p = .04" "p. 41: F(2, 57) = 3.40, p < .05"
  ```
  It recomputes each p from the statistic and its degrees of freedom. Flag `DECISION FLIPS`, `INCONSISTENT` and `IMPOSSIBLE` results, with the recomputed p in **Evidence**. If the thesis gives no degrees of freedom, work them out from its sample sizes (independent t: n1 + n2 - 2; paired t: n - 1; one-way ANOVA: k - 1 and N - k; r: n - 2; chi-square: (rows - 1)(columns - 1)), flag only `DECISION FLIPS` and `IMPOSSIBLE`, and say in Evidence that you worked them out. Without Python, skip the script, flag only impossible values (r beyond ±1, a negative F or chi-square, p above 1), and say so.
- **Statistics against their own rules**: stated degrees of freedom that do not fit the sample; a p above the stated alpha called significant, or the reverse, or a null hypothesis rejected against its own result; percentages of one group that do not sum to 100 beyond rounding (unless respondents could choose more than one answer); a mean or correlation given a description its own interpretation scale does not allow (3.20 called "Strongly Agree" when the thesis's scale puts 2.51-3.25 at "Agree").
- **Before you flag a figure**, try the usual ways it can still be right: an average over the classes (macro or weighted) rather than one class, part of the sample (a test split, a subgroup, a separate evaluation) rather than all of it, and rounding. For a test result, also a one-tailed test, an adjusted p (Bonferroni, Tukey, Welch's t) or an exact test, if the thesis names one. If one fits, it is not an error. If the thesis does not say which one it used (for example, a `ONE-TAILED?` result where the thesis never says one-tailed), note that under `Gaps` and, if a panel would ask about it, in the Exposure list.
- **Slovin's sample size**: if the thesis computes its sample with Slovin's (or Yamane's) formula, recompute it with the same script, from the population N, the margin of error e, and the sample size the thesis says the formula gives (or, if it gives only the final sample, that one):
  ```
  python3 <this skill's folder>/scripts/stats.py "p. 23: Slovin N = 168, e = 5%, n = 118"
  ```
  Flag `BELOW FORMULA` and `IMPOSSIBLE`, and `ABOVE FORMULA` when the number is the one the thesis says the formula gives, with the arithmetic in **Evidence**. A final sample above the formula's result is right if the thesis calls the result a minimum. Fewer respondents than the formula's result, which the thesis admits, are a limitation for the Exposure list (`[med]`), not an error. Without Python, compute n = N / (1 + N × e²) by hand.
- **Contradictions**: the same quantity stated differently in two places (e.g. n=120 in Chapter 3, n=118 in Chapter 4), a gap or contribution that a related study in the thesis already fills, or a conclusion the results chapter does not support. Put both statements, briefly, in **Evidence**.
- **Citations against the reference list**: run the script bundled in this skill's folder on the converted thesis (or on the thesis file itself if it was Markdown or text), with the year on its title page:
  ```
  python3 <this skill's folder>/scripts/refs.py .defense/thesis --year 2026
  ```
  It reads author-date (Santos, 2019) and numbered [12] citations, and lists sources cited but not in the references, and citations whose year differs from the list. Read the snippet it gives for each, and drop anything that is not a citation (a place or a law followed by a year). Make one Fix item for all the missing sources and one for all the differing years, each listing the sources and pages in **Evidence**. The references it lists as never cited go under **Please check** in your reply, not here: a citation may be spelled differently. Record its recency line as a Numbers item (e.g. "26 of 52 references from 2016 on", locator: the References pages). If it finds no reference list, or almost no citations (footnote styles), skip the check and say so. Without Python, skip it.

Give each one an `F` ID and every locator. List only errors you can show from the text: a weak argument belongs in the Exposure list. The Evidence must show the mismatch on its own; if it does not, drop the item.

### Does each test fit the study
`stats.py` shows whether a reported result is consistent with itself, not whether the test was the right one. Map the research design (descriptive, correlational, comparative, quasi-experimental, experimental) and each statistical treatment as method decisions, with any assumption check the thesis reports, and the instrument's validation, pilot test and reliability (Cronbach's α as a Numbers item). Then add to the Exposure list, tied to the map IDs of the test or the claim:
- **Cause-and-effect wording on a design that cannot show cause** (`overclaim risk`): a claim that something "affects", "improves", "influences" or "leads to" something else, when the design is correlational or descriptive, or compares groups the researcher did not assign. `[high]` if an objective or the conclusion rests on it, otherwise `[med]`. Likely question: "Your design is correlational. How can you say X improves Y?"
- **A test that does not match the design**: the same people measured twice (before and after, or with two systems) but compared with an independent-samples test instead of a paired one (degrees of freedom of n1 + n2 - 2 give it away), or three or more groups compared with several t-tests instead of ANOVA. `[high]`.
- **No assumption check**: a t-test, ANOVA or Pearson r with no normality check (e.g. Shapiro-Wilk) and no stated reason, or an independent t-test or ANOVA with no check of equal variances. `[med]`.
- **Likert ratings treated as interval**: a t-test, ANOVA or Pearson r on single Likert items, with no word on why they are treated as interval data. `[med]`. A summed scale (such as the SUS score) is usually treated as interval, and a weighted mean read against a verbal scale is common practice: do not flag those.
- **No validation, pilot test or reliability**: a questionnaire the researchers wrote or adapted (one built from ISO 25010 counts: ISO 25010 is a quality model, not a questionnaire) with no expert validation, pilot test or reliability coefficient. `[med]`; a published instrument used as published (SUS, TAM's items): `[low]`. A Cronbach's α below .70 that the thesis calls reliable without a source for that cutoff: `[med]`.
- **Slovin's formula**: used with no reason beyond "a representative sample", or with respondents then picked by convenience or purposive sampling, which the formula's margin of error does not cover. `[med]`. Likely question: "Why Slovin? What confidence level and proportion does it assume?"

### Exposure list
Rank the other likely panel targets, highest risk first, in the template's format: a severity (`[high]`, `[med]` or `[low]`), the risk in one line with its map IDs and locator, then **Why** and a **Likely question** worded the way a panelist would ask it. Look for:
- Objectives marked `NOT ANSWERED` or `PARTIAL`.
- Claims with no evidence, or evidence weaker than the wording of the claim (`overclaim risk`).
- Method decisions with `NO JUSTIFICATION IN TEXT`.
- Results that depend on a limitation the thesis lists.
- Terms used but never defined.
- In a proposal or a pre-defense, or a qualitative, developmental or feasibility study: what its part lists.
- A study with human participants that does not describe its ethics review, consent or data privacy (see **Studies with human participants**).
- Tests that do not fit the study (see **Does each test fit the study**).
- No stated gap or contribution, a gap the related studies do not show, and claims to be the first (see **Related work, gap and contribution**).
- Old references, from the recency Numbers item: `[med]` if fewer than half are from the last 10 years, `[low]` if fewer than half are from the last 5. If the thesis states its school's rule, use that rule instead.

Do not repeat Fix items here.

### Registering the weak spots
Readiness counts only the questions in the ledger's question bank. Put the weak spots there now, or a chapter could show READY while the questions a panel is most likely to ask about it were never practiced. If there is no ledger yet, copy `templates/ledger.md` (in this skill's folder) to `.defense/ledger.md`. Then:
1. Fill its `Chapters:` line with the thesis's body chapters, in order, labelled the way questions label them: `Chapters: Ch1, Ch2, Ch3, Ch4, Ch5`. Readiness lists a chapter with no questions as NOT STARTED. If the student gave the defense date, fill the `Defense date:` line too, as `YYYY-MM-DD`. If they named their panel members, fill the `Panel:` line: each member's name, role and field, separated by semicolons.
2. Add one row to the Questions table for each Fix item, and for each `[high]` and `[med]` Exposure item. Leave `[low]` items in the map: the panel asks them only if time allows.
   ```
   | QID | Chapter | Severity | Map IDs | Question |
   | Q-C1-objective-4 | Ch1 | high | O4 | Where in your results do you answer Objective 4? |
   ```
   - QID: `Q-` plus the chapter and a short slug. Chapter: the chapter of the item's first locator.
   - Severity: `high` for a Fix item, otherwise the Exposure item's own.
   - Map IDs: the item's IDs. For a Fix item, its F ID first, then the items it concerns (e.g. `F1, N3, N4`).
   - Question: the Exposure item's likely question. For a Fix item, ask about the figure or statement itself, not about the error ("How much faster is enrollment with your system?"), so practice shows whether the student repeats it.
   - Skip an item that an existing row already covers (same chapter and Map IDs, same concern). Never put a `|` inside a cell.
3. Do not add Attempts rows: nothing has been answered yet.

### Presenting the map
The map file is written for the other PanelReady skills. The student reads your reply and a Word copy of the map. Make the Word copy with the script bundled in this skill's folder:
```
python3 <this skill's folder>/scripts/render.py .defense/thesis-map.md
```
It writes `.defense/thesis-map.docx`, which opens in Word, Google Docs or WPS, on a computer or a phone: objectives, fixes and weak spots first, every item with its page, and the reference tables after them. It also writes `.defense/defense-card.docx`, one page for the night before: the contribution, each objective with its answer and page, the numbers to know by heart and the limitations to name first. The script writes both, so they cost no tokens: never write either document yourself. If Python is not available, skip it and say so.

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
- <Anything you were unsure of: a locator you could not find, a number that reads two ways, a part you could not read, references never cited (up to five, then a count).>

Your question bank now holds <count> questions from these weak spots. A chapter counts as READY once each of its high-severity questions is answered SOLID on two different days.

Open `.defense/thesis-map.docx` to see the whole map. `.defense/defense-card.docx` is one page to read the night before. Next: start a new chat (`/clear` in Claude Code) and run `/spar` for a mock defense, or `/check` to test one answer. A new chat leaves the thesis you just read behind, so practice uses far less of your limit.
````
- Keep the reply under about 40 lines; the detail lives in the map. Do not paste the map's tables.
- Status marks: ✅ `ANSWERED`, ⚠️ `PARTIAL`, ❌ `NOT ANSWERED`.
- Order the Fix list by how easily a panelist would catch it. Quote at most 15 words from the thesis.
- In a chat app, write the commands without the slash (`spar`, `check`), and replace the last line with two:
  - Keeping the files: "Download `thesis-map.md`, `ledger.md`, `thesis-map.docx` and `defense-card.docx`." Name only the files you gave. If you gave them as code blocks, say instead: "Copy the map and the ledger above into text files named `thesis-map.md` and `ledger.md`, and keep them."
  - Next step, in a Project (ChatGPT, Claude.ai): "Add `thesis-map.md` and `ledger.md` to this Project's files, replacing any older copies, then start a new chat in the Project and type `spar`." If the thesis is in the Project's files, add: "You can now remove your thesis from the Project files: the map replaces it, and files there can be read in every chat, which uses up your limit." In Gemini, where PanelReady is a skill and there is no Project: "Start a new chat, type `@` and pick the PanelReady skill, attach `thesis-map.md` and `ledger.md`, and type `spar`."
- **Update mode**: reply as `parts/update.md` says.

### Storage
- Coding agents (Claude Code, Codex, Cursor, Gemini CLI and others): save to `.defense/` in the user's project, with the Word copies at `.defense/thesis-map.docx` and `.defense/defense-card.docx`. Put any scratch files you make along the way (helper scripts, images pulled from the PDF) in `.defense/tmp/`, and never write outside the project folder.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): use the `thesis-map.md` and `ledger.md` the user uploaded. You cannot edit a file in place, so build the map and the ledger in full and give each once, at the end, as a download (or one code block each if you cannot create files). Tell the user to keep them and add them to the Project's files (in Gemini, to attach them in each new chat). If you can run Python, also give them `thesis-map.docx` and `defense-card.docx`, made with `render.py`.
  - **Halfway copy of a long thesis**: if the parts in `index.md` add up to more than about 100,000 characters (without the index, more than about 40 pages), a chat can grow too long to go on before the map is finished, and everything read so far is lost with it. So once the parts you have read hold about half the thesis, give the map so far once, as `thesis-map.md` with `Read: in progress: <parts read so far>`, then read on. Tell the user, in two sentences: keep this file, and if this chat cannot go on (it says the chat is too long, or it errors), start a new chat, attach the thesis, this `thesis-map.md`, `panelready-intake.md` and the scripts, and type `intake`, which carries on from here; do not add it to the Project's files, because practice needs the finished map. The map at the end replaces it.

### Rules
- Never fabricate thesis content, numbers or locators.
- If the thesis is missing something a panel would expect (e.g. no validation step), list it under `Gaps` as an observation, not as a claim of the thesis.
- Keep the thesis text local. Do not paste it into other tools.

---

## Appendix: templates

### templates/thesis-map.md

````markdown
# Thesis Map

## Meta
- Title:
- Level: undergraduate capstone | master's | PhD
- Discipline:
- Approach: quantitative | qualitative | mixed methods | developmental | feasibility
- Stage: proposal | pre-defense | final
- Version: v1
- Source file:
- Read: (what was read in full, e.g. "Chapters 1-5, abstract, definition of terms; appendices listed")
- Appendices: (letter, title, page, e.g. "E. Survey questionnaire, p. 61")

## At a glance
- Objectives: 0 answered, 0 partial, 0 not answered
- Fix before the defense: 0
- Weak spots: 0 (0 high)
- Mapped: 0 related studies, 0 gap and contribution items, 0 claims, 0 numbers, 0 method decisions, 0 limitations, 0 scope exclusions, 0 terms

## Objectives
| ID | Objective or research question | Locator | Answered by | Where answered | Status |
|----|--------------------------------|---------|-------------|----------------|--------|
| O1 | | | | | ANSWERED / PARTIAL / NOT ANSWERED |

## Fix before the defense
Errors inside the thesis that a panel can catch on the spot. Correct them before the defense if you still can, or be ready to acknowledge them.

| ID | Problem | Evidence | Locator | Map IDs |
|----|---------|----------|---------|---------|
| F1 | | (the arithmetic, or both statements) | | |

## Exposure list (ranked, highest risk first)
1. **[high]** One-line risk. (IDs; locator)
   - Why: what in the thesis makes this a target.
   - Likely question: "How a panelist would ask it."

## Related studies
| ID | Study | What it did or found | How this thesis differs, as stated | Locator |
|----|-------|----------------------|------------------------------------|---------|
| R1 | | | | |

## Research gap and contribution
| ID | Statement as written | Kind | Locator |
|----|----------------------|------|---------|
| G1 | | gap / contribution | |

## Claims
| ID | Statement | Locator | Evidence offered | Wording strength |
|----|-----------|---------|------------------|------------------|
| C1 | | | | |

## Numbers
| ID | Value | Unit | Meaning | Locator |
|----|-------|------|---------|---------|
| N1 | | | | |

## Method decisions
| ID | Choice | Justification as stated | Locator |
|----|--------|-------------------------|---------|
| M1 | | NO JUSTIFICATION IN TEXT | |

## Limitations
| ID | Limitation | Locator |
|----|------------|---------|
| L1 | | |

## Scope exclusions
| ID | Excluded | Locator |
|----|----------|---------|
| S1 | | |

## Terms
| ID | Term | Definition as stated | Locator |
|----|------|----------------------|---------|
| T1 | | | |

## Gaps (what a panel may expect but the text lacks)
-

## Revisions
| Version | Date | Source file | Changed | New | Removed |
|---------|------|-------------|---------|-----|---------|
| v1 | | | - | - | - |
````
