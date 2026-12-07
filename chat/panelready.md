# PanelReady: full instructions for chat apps

<!-- Generated from skills/*/SKILL.md by `npx panelready chat`. Do not edit by hand. -->

This file holds every PanelReady skill. Use it in ChatGPT, Gemini, Claude.ai or any chat app that
cannot load SKILL.md folders: add it to a Project together with `readiness.py`. Attach `extract.py`,
`render.py`, `stats.py` and `refs.py` only in the chat where you run intake or slides, so later chats do not
carry them. In Gemini,
add it to a skill on its own: Gemini will not use a skill that contains `.py` files.

## How the skills map to chat

| The user types | Follow skill |
|---|---|
| `intake` (and attaches the thesis) | panelready-intake |
| `intake` with a revised thesis, plus the current map and ledger | panelready-intake, update mode |
| `spar [live\|coach] [chapter or N]` | panelready-spar |
| `check <question> \| <answer>` | panelready-check |
| `slides` (and attaches the deck) | panelready-slides |
| `ledger` | panelready-ledger |
| `team <names>` | panelready-team |

A leading slash is optional. Plain requests like "practice my defense" map to the same skills.

## Files in a chat app

There is no `.defense/` folder in a chat app. Wherever a skill says `.defense/<file>`, use the copy the
user uploaded, and whenever you change one, give the user the full updated file to download and keep
(or one code block if you cannot create files). `templates/...` means the appendix at the end of this file.
`scripts/readiness.py` means the uploaded `readiness.py`: run it if you have a Python tool, otherwise apply
the readiness rules by hand and say so. `scripts/extract.py` means the uploaded `extract.py`: run it on
`.docx`, `.pptx` and `.pdf` files if you have a Python tool, otherwise read the file directly.
`scripts/render.py` means the attached `render.py`: if you have a Python tool, run it on the thesis map and
give the user the `thesis-map.docx` it writes; otherwise skip it. Never write that document yourself.
`scripts/stats.py` and `scripts/refs.py` mean the attached `stats.py` and `refs.py`: run them during
intake if you have a Python tool; otherwise skip them and say so.

---

<!-- skill: panelready-intake -->
> **When to use:** PanelReady thesis defense prep. Use this whenever the user wants to prepare for a thesis, capstone or dissertation defense, says "intake" or "map my thesis", shares a thesis or a revised version of it for PanelReady, or runs /intake. Reads the whole thesis and builds the thesis map (objectives and where each is answered, claims, numbers, method decisions, limitations, related studies, the research gap and contribution, each with a locator) and a ranked list of likely panel targets. On a revised thesis it updates the map without losing practice history. Not for summarizing, proofreading or grading papers.

## PanelReady: Thesis Intake

Builds `.defense/thesis-map.md`, the single source of truth that every other PanelReady skill checks answers against.

### Inputs
- The thesis: `.docx`, `.pdf`, `.md`, `.txt`, or pasted text.
- Optional: slides, abstract, the panel's names or fields.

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
- A thesis map exists and its `Read:` line in Meta starts with `in progress`: an earlier intake stopped part way (for example, at a usage limit). **Resume** it: keep everything already mapped and continue from the first part not yet read. Do not re-read the parts listed as read, or the whole converted thesis: the map already holds what they contain, and reading them again spends the limit that stopped the intake. To check one figure or statement in an earlier part (for **Fix before the defense**), search for it with Grep instead. Do not use update mode.
- A finished thesis map exists: **update mode**. Never rebuild an existing map from scratch, because the question history in the ledger points at its IDs.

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

### Update mode (revised thesis)
1. Read the revised thesis in full, then compare it with the existing map item by item.
2. Keep the ID of every item that did not change. Update changed items in place. Give new items the next free number in their block. Never reuse or renumber an ID. For a removed item, keep its row and start its text with `[REMOVED vN]`.
3. Trace the objectives again, because changed results can change their status.
4. Raise `Version` in Meta (`v1` to `v2`, and so on) and add a row to `## Revisions` listing the changed, new and removed IDs.
5. Update the ledger (see `panelready-ledger`). For every question in its Questions table whose Map IDs include a changed or removed item, append one row to the Attempts table:
   - Grade `RESET` if at least one of its map items still exists. Earlier attempts stop counting, so the question must be drilled again.
   - Grade `RETIRED` if all of its map items were removed. The question stops counting toward readiness.
   - Session: the new map version (e.g. `map-v2`). Topic: a short reason (e.g. `N4 changed 18 -> 21 min`).
6. Redo **Fix before the defense** and the **Exposure list**, and update **At a glance**.
7. **Register the weak spots** that are new (see below), and update the `Chapters:` line if the chapters changed. For a registered question that was never asked and whose weak spot is gone from both lists (the revision fixed it), append a `RETIRED` row with the new map version as Session (e.g. `map-v2`) and Topic `no longer a weak spot`.
8. Render the view, and reply as set out in **Presenting the map** (update mode).

### What to extract
| Block | ID | Content |
|---|---|---|
| Meta | - | Title, level (undergraduate capstone / master's / PhD), discipline, approach (see **Qualitative studies**), map version, source file |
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

### Qualitative studies
Set **Approach** in Meta from the methodology chapter: `quantitative`, `qualitative`, `mixed methods`, or `developmental` (the study builds and evaluates a system). The panel and the answer check read it. A map made before this line existed has none: add it in update or resume mode.

In a qualitative study, or the qualitative strand of a mixed-methods one, the evidence is what participants said. Map it this way:
- **Claims**: each theme and subtheme is a claim (`Theme 2: <name>`). Evidence offered: the participants it draws on, as the thesis reports them (e.g. "8 of 12; quotes P3, P7, P9"). If the thesis gives no count, list the participant codes it quotes.
- **Numbers**: participants, interviews or focus groups and their length, the number of themes, and any count the thesis gives per theme.
- **Method decisions**: how participants were chosen and the criteria, the data collection, the analysis approach (e.g. thematic analysis, IPA, Colaizzi), how codes became themes, when data collection stopped (saturation), each trustworthiness strategy (member checking, triangulation, audit trail, peer debriefing), and the researcher's position or reflexivity.
- **Appendices**: the interview guide is an instrument, so read it closely. Transcripts and coding sheets are raw data: list them, do not map them.
- **Gaps**: if the thesis does not say how saturation was judged, how trustworthiness was established, or the researcher's relationship to the participants, list it. Qualitative panels ask about all three.

### Developmental studies
In a developmental study, the panel asks how the system was built and shown to work as much as what the survey found. Map each of these as a method decision with its justification as stated, and their counts and scores as numbers:
- **Development model**: the SDLC model (e.g. Agile Scrum, Waterfall, RAD, prototyping, V-model) and why it was chosen.
- **Requirements**: where they came from (interviews, observation, documents, a survey, a study of the existing system) and from whom.
- **Testing**: each level the thesis reports (unit, integration, system, user acceptance), who tested, how many test cases, and how many passed.
- **Evaluation**: the instrument (e.g. an ISO 25010-based questionnaire, SUS, TAM), the characteristics or constructs rated, who rated them and how many of each (IT experts, end users, the client), the rating scale with its verbal interpretation, and each mean the thesis reports. A questionnaire built from ISO 25010 is researcher-made: see **Does each test fit the study** for its validation and reliability.
- **Security and data privacy**: how the system protects what it stores (log-in, user roles, password hashing, encryption, backups), and any data privacy law it cites. This is the system's data; the research participants' privacy is under **Studies with human participants**.
- **Deployment and upkeep**: where the system runs or will run, the hardware, software and cost it needs, who maintains it after the study, and any training or turnover to the client.

An objective to build the system or a feature is answered where the thesis presents it working (its description, screens, modules or test results), not by the development method: trace it there.

List what the thesis leaves out under `Gaps`, and add it to the Exposure list, tied to the map ID of the closest item (the development model, the evaluation, or the objective to build):
- `[high]`: no testing reported beyond the user evaluation; a system that stores personal, academic, health or financial records with no word on security or data privacy.
- `[med]`: no reason for the development model or no source for the requirements; a characteristic only developers can judge (maintainability, portability, compatibility) rated by end users alone; evaluators whose role or number is not stated; no deployment or upkeep plan.
- `[low]`: test cases with no counts; no hardware, software or cost requirements.

### Related work, gap and contribution
The Domain expert's "What is new compared with X?" is judged against two blocks, filled from Chapter 2 (the review of related literature, its synthesis or comparison table) and from wherever the thesis states its gap and contribution:
- **Related studies** (`R`): the studies and existing systems the thesis compares itself with, in the synthesis, a comparison table or the statement of the gap. One row each: what it did or found, and how the thesis says its own study differs (`not stated` if it does not say). Do not map every source the review cites; the locator leads to the rest.
- **Research gap and contribution** (`G`): each gap the thesis states (kind `gap`), and each sentence on what the study adds or what is new (kind `contribution`), often in the synthesis, the significance of the study or the conclusion. A claim to be "the first" or "the only" is a contribution item. This block is not the `Gaps` list at the end of the map, which records what the thesis lacks.
- A theoretical or conceptual framework (e.g. TAM, the IPO model) is a method decision.

Add to the Exposure list:
- No stated gap or contribution: `[high]`. Likely question: "What does your study add that the studies in your Chapter 2 do not?"
- A gap the mapped related studies do not show (none of them is said to lack it), or related studies with no stated difference: `[med]`.
- A claim to be the first or the only one that rests only on the studies the thesis reviewed (`overclaim risk`): `[med]`.

A related study that already does what a gap or contribution says nobody does is a contradiction inside the thesis: list it under **Fix before the defense**. A map made before these blocks existed has none: add them in update mode.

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
"Where did you answer Objective 3?" is one of the most common panel questions. For each objective, find the results (`C`, `N` items) that answer it and where the conclusion states the answer. Fill **Answered by** with those map IDs and **Where answered** with their locators, then set **Status**:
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
- **Qualitative counts**: a different number of participants in the methodology and in the participant profile, a quote from a participant code beyond the sample (P14 when there were 12), a theme said to be shared by "most participants" when the thesis's own count is 3 of 12, or a different number of themes in the abstract and in the results.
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
- In a qualitative study: themes resting on one or two participants or on no quote, and findings worded as true of a whole population rather than of the participants (`overclaim risk`).
- A study with human participants that does not describe its ethics review, consent or data privacy (see **Studies with human participants**).
- Tests that do not fit the study (see **Does each test fit the study**).
- In a developmental study: what **Developmental studies** says to list.
- No stated gap or contribution, a gap the related studies do not show, and claims to be the first (see **Related work, gap and contribution**).
- Old references, from the recency Numbers item: `[med]` if fewer than half are from the last 10 years, `[low]` if fewer than half are from the last 5. If the thesis states its school's rule, use that rule instead.

Do not repeat Fix items here.

### Registering the weak spots
Readiness counts only the questions in the ledger's question bank. Put the weak spots there now, or a chapter could show READY while the questions a panel is most likely to ask about it were never practiced. If there is no ledger yet, copy `templates/ledger.md` (in this skill's folder) to `.defense/ledger.md`. Then:
1. Fill its `Chapters:` line with the thesis's body chapters, in order, labelled the way questions label them: `Chapters: Ch1, Ch2, Ch3, Ch4, Ch5`. Readiness lists a chapter with no questions as NOT STARTED.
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
- <Anything you were unsure of: a locator you could not find, a number that reads two ways, a part you could not read, references never cited (up to five, then a count).>

Your question bank now holds <count> questions from these weak spots. A chapter counts as READY once each of its high-severity questions is answered SOLID in two sessions.

Open `.defense/thesis-map.docx` to see the whole map. Next: start a new chat (`/clear` in Claude Code) and run `/spar` for a mock defense, or `/check` to test one answer. A new chat leaves the thesis you just read behind, so practice uses far less of your limit.
````
- Keep the reply under about 40 lines; the detail lives in the map. Do not paste the map's tables.
- Status marks: ✅ `ANSWERED`, ⚠️ `PARTIAL`, ❌ `NOT ANSWERED`.
- Order the Fix list by how easily a panelist would catch it. Quote at most 15 words from the thesis.
- In a chat app, write the commands without the slash (`spar`, `check`), and replace the last line with two:
  - Keeping the files: "Download `thesis-map.md`, `ledger.md` and `thesis-map.docx`." Name only the files you gave. If you gave them as code blocks, say instead: "Copy the map and the ledger above into text files named `thesis-map.md` and `ledger.md`, and keep them."
  - Next step, in a Project (ChatGPT, Claude.ai): "Add `thesis-map.md` and `ledger.md` to this Project's files, replacing any older copies, then start a new chat in the Project and type `spar`." If the thesis is in the Project's files, add: "You can now remove your thesis from the Project files: the map replaces it, and files there can be read in every chat, which uses up your limit." In Gemini, where PanelReady is a skill and there is no Project: "Start a new chat, type `@` and pick the PanelReady skill, attach `thesis-map.md` and `ledger.md`, and type `spar`."
- **Update mode**: open with "**Your map is updated to v2.**", then three short lists: what changed in the thesis (with pages), which practice questions were reset, retired or added, and any objective or Fix item whose status changed. End with the new top 5 weak spots.

### Storage
- Coding agents (Claude Code, Codex, Cursor, Gemini CLI and others): save to `.defense/` in the user's project, with the Word copy at `.defense/thesis-map.docx`. Put any scratch files you make along the way (helper scripts, images pulled from the PDF) in `.defense/tmp/`, and never write outside the project folder.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): use the `thesis-map.md` and `ledger.md` the user uploaded. You cannot edit a file in place, so build the map and the ledger in full and give each once, at the end, as a download (or one code block each if you cannot create files). Tell the user to keep them and add them to the Project's files (in Gemini, to attach them in each new chat). If you can run Python, also give them `thesis-map.docx` made with `render.py`.

### Rules
- Never fabricate thesis content, numbers or locators.
- If the thesis is missing something a panel would expect (e.g. no validation step), list it under `Gaps` as an observation, not as a claim of the thesis.
- Keep the thesis text local. Do not paste it into other tools.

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

### The panel
Rotate four personas. Tag every question with its persona.
- **Methodologist**: sampling, instruments, validity, why this method, threats to validity, whether each test fits the design and the data (why Slovin's formula, reliability and pilot testing, normality, Likert ratings treated as interval, cause-and-effect wording on a correlational design), and, when people took part, ethics review and consent. In a qualitative study (the map's `Approach`; in an older map with none, judge from the method decisions), ask instead how participants were chosen, when data collection stopped, how codes became themes, how trustworthiness was established, and where the researcher stands. In mixed methods, cover both.
- **Domain expert**: related work, theory, what the literature says, and what is new: the map's Related studies (`R`) and Research gap and contribution (`G`), e.g. "What does your system do that the one in R2 does not?"
- **Practitioner**: real-world use, who benefits, cost, deployment, "so what?".
- **Chair**: objectives and where each one is answered, scope, clarity, the contribution in one sentence (`G`), limitations, what you would do differently.

### Developmental studies
When the map's `Approach` is `developmental` (in an older map with none, when the thesis builds a system), the panel presses on how the system was built and shown to work, not only on the survey:
- **Methodologist**: why this development model and not another, where the requirements came from, which tests were run (unit, integration, user acceptance) and how many test cases passed, and the evaluation: why this instrument (ISO 25010, SUS, TAM), who rated the system, and whether end users can judge characteristics such as maintainability.
- **Practitioner**: how the system protects the records it keeps (security and data privacy), where it will be deployed, what it costs to run, and who maintains it after the team leaves.
- **Domain expert**: what the system does that the related systems in the map do not.

If the thesis is silent on one of these, the map lists it under `Gaps` and in the Exposure list: ground the question in the map ID that the Exposure item names.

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
2. **Follow-ups**: if the answer is vague, evasive or contradicts the map, ask up to two follow-ups that probe the exact gap (e.g. "You said 120 participants. Your Table 4.1 says otherwise. Which is it?"). Then move on.
3. In `coach` mode, run `panelready-check` after each answer and show the feedback before the next question.
4. In `live` mode, silently run `panelready-check` on each answer and keep the results for the debrief.
5. Log every graded answer to the ledger under the question's QID and this session's label, with its labels (and, in team mode, the member who answered).

### Debrief (end of session)
1. Overall result: count of SOLID / SHAKY / FAILED.
2. The three weakest answers, each with the flagged assertions and locators.
3. Patterns (e.g. "numbers drift under pressure", "you skip limitations"): within this session, and any the readiness script lists across sessions (run it again after logging).
4. Next steps: which questions to re-drill, and the command to run (`/ledger`).

### Rules
- Stay in character as a panel during the session. Step out only for setup, stopping, or the debrief.
- Stop immediately if the user says stop.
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
   - `SHAKY`: any `UNSUPPORTED`, `OVERCLAIM`, or `OUTSIDE-THESIS` central to the question, or heavy hedging.
   - `SOLID`: everything central is `SUPPORTED`, and the question is answered or correctly deferred to a listed limitation or scope exclusion.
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

### Limitations and scope
"We did not study that, and Section 1.5 says so" is a good defense answer, not a dodge. When the student defers to a limitation or scope exclusion:
- Listed in the map and covering the question: `SUPPORTED`. The answer can be `SOLID`, especially if the student says what the limit means for the results.
- Not listed in the map: `UNSUPPORTED`. The panel will ask where the thesis says so.
- Listed, but the question is about something the thesis does claim: the deferral does not answer it. Label the dodge `EVASION`.

When the answer reaches past a limitation instead of deferring to it (the trial used one college, the answer says "every student"), label it `OVERCLAIM`, not `CONTRADICTS`: a limitation says the evidence stops short, not that the opposite is true. Use `CONTRADICTS` only when the thesis states the opposite, such as a scope exclusion (`S`) the answer claims to cover.

### Qualitative studies
In a qualitative study, the evidence is the participants' accounts the thesis reports. Describing a theme as true of a whole group ("teachers feel...") when the thesis draws it from its participants is `OVERCLAIM`. Giving a count that differs from the thesis ("all twelve" when it reports 8 of 12) is `NUMBER-MISMATCH`. A quote or participant story the thesis does not report, appendices included, is `OUTSIDE-THESIS`, even if the student remembers it from the interviews.

### Related work and what is new
"What is new compared with X?" is judged against the map's Related studies (`R`) and Research gap and contribution (`G`) blocks:
- `SUPPORTED`: the difference the student names is the one the thesis states (the R item's stated difference, or a G item).
- `CONTRADICTS`: the student says a related study lacks something the thesis says it has, or calls new something a related study in the thesis already does.
- `UNSUPPORTED`: a gap or contribution the thesis never states.
- `OVERCLAIM`: "the first", "the only" or "nobody has done this" when the thesis states a narrower gap, or when the claim rests only on the studies the thesis reviewed, even if the thesis itself says "the first". Suggest the narrower wording ("among the systems we reviewed").
- `OUTSIDE-THESIS`: a study or system the thesis does not discuss (search the converted thesis first, as below). The panel will ask why it is not in Chapter 2.

### Developmental studies
When the map's `Approach` is `developmental` (in an older map with none, when the thesis builds a system), the thesis is the evidence for the system, not the system itself:
- A feature, test or safeguard the student describes that the thesis does not report, appendices included ("we hashed the passwords", "we ran integration tests"), is `OUTSIDE-THESIS`, even if the system really has it. Tell the student to point to where the thesis says it, or to say plainly that it is not documented.
- Calling the system "secure", "bug-free", "fully tested" or "ready to deploy" when the thesis reports less (for example, only a user survey) is `OVERCLAIM`. So is treating a user rating as proof of what users cannot observe, such as security, maintainability or performance under load.
- Naming the wrong evaluators ("IT experts rated it" when the thesis's evaluators were students) is `CONTRADICTS`; the wrong number of evaluators, or one characteristic's mean given as the overall mean, is `NUMBER-MISMATCH`.

### Design and statistics
- Cause-and-effect wording ("improves", "affects", "leads to") about a result the design cannot show as a cause (a correlational or descriptive design, or groups the researcher did not assign: see the map's design decision) is `OVERCLAIM`, even when the thesis uses the same wording. Tell the student the design shows a relationship, not a cause.
- An assumption check, validation, pilot test or reliability figure the thesis does not report ("the data were normal", "our alpha was .89") is `OUTSIDE-THESIS`.

### Rules
- Judge against the thesis text in the map, not against what is true in the world. If the student is right but the thesis says otherwise, flag it as `OUTSIDE-THESIS` or `CONTRADICTS` and say so.
- If the map has no entry for something the answer relies on (often a figure from a large table, which the map summarizes), search the converted thesis for it before judging: `.defense/thesis/` or `.defense/thesis.md`, or the thesis file itself if it was Markdown or text. Use Grep for the figure or a key phrase rather than reading whole files. If you find it, judge it from the matching text, cite the nearest page marker above the match, and add it to the map as a new item (next free ID) so it is found directly next time. If there is no converted thesis (as in a chat app), or the search finds nothing, say "not found in the thesis map" rather than guessing.
- If the answer repeats a figure or statement listed under **Fix before the defense**, label it `SUPPORTED` (it matches the text) but tell the student that the text itself is wrong there, show the F item's evidence, and advise them to correct it or acknowledge it before the panel catches it. Grade the answer `SHAKY` at best, even if everything else is supported: a panelist can show the error on the spot, so the answer is not ready until the student corrects or acknowledges it. An answer that gives the corrected figure, or names the error, can be `SOLID`.
- Be specific and calm. Never insult. Never write the answer for the student by default: this is practice, and the answer must be theirs.
- Short quotes only (under 15 words) when citing the thesis.

---

<!-- skill: panelready-slides -->
> **When to use:** PanelReady thesis defense prep. Use this whenever the user asks to check, review or proofread their thesis or capstone defense slides, deck or presentation (.pptx, PDF or exported text), especially when a .defense/ folder exists, or runs /slides. Checks every slide against the student's own thesis map (numbers, claims, chart values, speaker notes), lists the objectives and limitations the deck leaves out, and adds the questions the slides invite to the question bank. Not for designing or writing slides.

## PanelReady: Slide Check

A defense starts with the presentation, and panels question what is on the screen. A slide number that differs from Chapter 4 is the easiest catch a panel will ever get. This skill finds those before the panel does.

### Inputs
- The deck: `.pptx`, `.pdf`, or pasted slide text. Google Slides: File > Download as `.pptx` or PDF.
- `.defense/thesis-map.md` (in a chat app: the `thesis-map.md` the user uploaded). If it does not exist, run `panelready-intake` first.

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
   - **Objectives** (`O`): each should be presented with its answer. Flag every objective the deck never mentions, and every one the deck presents as answered while the map marks it `PARTIAL` or `NOT ANSWERED`.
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
1. The readiness table.
2. The "Drill next" list (failed first, then stale, then unasked, then shaky; higher severity first).
3. **Patterns**: labels flagged in two or more answers, across sessions. Put each into words (e.g. "NUMBER-MISMATCH in 5 answers, 4 of them in Ch4: your Chapter 4 figures drift. Memorize Table 4.2.").
4. **By member** (team mode): each member's own results and what they should drill.
5. **Map coverage**: the map items no question has touched yet. Mention the objectives and method decisions not yet asked about; the panel can ask about any of them.

If the script prints **Warnings**, act on them, then run it again:
- A graded QID that is not registered: add its row to the Questions table.
- Possible duplicate questions (same chapter and Map IDs): tell the user, and use the older QID from now on.
- No chapter list: the ledger was started before intake registered the thesis map's weak spots. Register them now, as `panelready-intake` describes under **Registering the weak spots**, reading only the thesis map (its Fix and Exposure lists hold everything needed; do not read the thesis again). If the Exposure list gives no severities (an older map), use `high` for objectives that are `NOT ANSWERED` or `PARTIAL` and for the top five items, and `med` for the rest. Tell the user that readiness now counts these weak spots, so chapters that looked READY may not be any more.
- Rows with more cells than the header: add the missing columns to the header row (see **Attempts table**).
- An unknown label: use the label names from `panelready-check` from now on. Do not edit the old row.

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

## Questions

One row per distinct question. Reuse the QID whenever the same question comes up again. Never rename or delete a QID.

| QID | Chapter | Severity | Map IDs | Question |
|-----|---------|----------|---------|----------|

## Attempts

Append-only. One row per graded attempt. Do not edit old rows. Labels: the answer check's labels, or `-` for none. Member: only in team mode.

| QID | Chapter | Severity | Topic | Session | Grade | Labels | Member |
|-----|---------|----------|-------|---------|-------|--------|--------|
````

### templates/thesis-map.md

````markdown
# Thesis Map

## Meta
- Title:
- Level: undergraduate capstone | master's | PhD
- Discipline:
- Approach: quantitative | qualitative | mixed methods | developmental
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
