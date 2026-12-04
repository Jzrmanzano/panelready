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
- **References**: do not read them. `refs.py` checks them against the body (see **Fix before the defense**). Without Python, check only that the sources the body relies on are listed.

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
8. **Register the weak spots** in the ledger (see below).
9. Make the Word copy and reply to the student as set out in **Presenting the map**.

## Update mode (revised thesis)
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

## What to extract
| Block | ID | Content |
|---|---|---|
| Meta | - | Title, level (undergraduate capstone / master's / PhD), discipline, approach (see **Qualitative studies**), map version, source file |
| Objectives | O1.. | Each stated objective, research question or hypothesis, in the thesis's order and numbering, with where it is answered and a status |
| Fix before the defense | F1.. | Errors inside the thesis: figures that do not add up, and statements that contradict each other, with the evidence and every locator |
| Claims | C1.. | Each assertion the thesis makes: statement, locator, evidence offered, strength of wording (e.g. "shows", "suggests") |
| Numbers | N1.. | Sample sizes and counts, headline results and metrics, dates, and every figure an objective, claim, conclusion or the abstract uses, with units, meaning and locator. For a large data table (item-by-item survey results, raw scores), record its key figures (totals, means, the highest and lowest rows, any the text discusses) and the table's locator, not every cell |
| Method decisions | M1.. | Each choice (sample, tool, framework, algorithm, instrument) and the justification **as stated**. If none, write `NO JUSTIFICATION IN TEXT` |
| Limitations | L1.. | Limitations and delimitations the thesis admits |
| Scope exclusions | S1.. | Things the thesis says it does not cover |
| Terms | T1.. | Key terms and how the thesis defines them |

Keep every cell short: a tight paraphrase or a quote of at most about 15 words. The locator points to the full text, and every later session reads the whole map, so a lean map saves the student's usage limit each time.

## Qualitative studies
Set **Approach** in Meta from the methodology chapter: `quantitative`, `qualitative`, `mixed methods`, or `developmental` (the study builds and evaluates a system). The panel and the answer check read it. A map made before this line existed has none: add it in update or resume mode.

In a qualitative study, or the qualitative strand of a mixed-methods one, the evidence is what participants said. Map it this way:
- **Claims**: each theme and subtheme is a claim (`Theme 2: <name>`). Evidence offered: the participants it draws on, as the thesis reports them (e.g. "8 of 12; quotes P3, P7, P9"). If the thesis gives no count, list the participant codes it quotes.
- **Numbers**: participants, interviews or focus groups and their length, the number of themes, and any count the thesis gives per theme.
- **Method decisions**: how participants were chosen and the criteria, the data collection, the analysis approach (e.g. thematic analysis, IPA, Colaizzi), how codes became themes, when data collection stopped (saturation), each trustworthiness strategy (member checking, triangulation, audit trail, peer debriefing), and the researcher's position or reflexivity.
- **Appendices**: the interview guide is an instrument, so read it closely. Transcripts and coding sheets are raw data: list them, do not map them.
- **Gaps**: if the thesis does not say how saturation was judged, how trustworthiness was established, or the researcher's relationship to the participants, list it. Qualitative panels ask about all three.

## Studies with human participants
If people took part (respondents, interviewees, patients, students, test users or evaluators), or the study used records about people (patient or student records), the panel will expect the thesis to say how they were protected. Look in the methodology and in the appendix list for:
- **Ethics review**: the committee, and any approval or protocol number.
- **Consent**: informed consent; for minors, parental consent and the child's assent; for records, permission to use them.
- **Data privacy**: how identities and data were kept confidential, or records de-identified.

Map what the thesis says as method decisions, with locators. A consent form or clearance certificate in the appendices counts. Judge only whether the thesis describes these, not whether they were adequate. List what it leaves out under `Gaps`, and add it to the Exposure list, tied to the map ID of the decision on who took part:
- `[high]`: patients, minors or other vulnerable groups; sensitive topics such as health, mental health or abuse; or an intervention given to people.
- `[med]`: other interviews and experiments, and any data that identifies people.
- `[low]`: an anonymous survey of adults on a topic that is not sensitive, such as rating a system.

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
- **Test results that do not fit**: find every reported test result (t, F, r, chi-square or z, with its p) by searching the converted thesis for `p =`, `p <`, `p-value` and `Sig`, so a long thesis need not be read again. Run them all through the script bundled in this skill's folder, each as one argument that starts with its locator:
  ```
  python3 <this skill's folder>/scripts/stats.py "Table 4.3: t(58) = 2.10, p = .04" "p. 41: F(2, 57) = 3.40, p < .05"
  ```
  It recomputes each p from the statistic and its degrees of freedom. Flag `DECISION FLIPS`, `INCONSISTENT` and `IMPOSSIBLE` results, with the recomputed p in **Evidence**. If the thesis gives no degrees of freedom, work them out from its sample sizes (independent t: n1 + n2 - 2; paired t: n - 1; one-way ANOVA: k - 1 and N - k; r: n - 2; chi-square: (rows - 1)(columns - 1)), flag only `DECISION FLIPS` and `IMPOSSIBLE`, and say in Evidence that you worked them out. Without Python, skip the script, flag only impossible values (r beyond ±1, a negative F or chi-square, p above 1), and say so.
- **Statistics against their own rules**: stated degrees of freedom that do not fit the sample; a p above the stated alpha called significant, or the reverse, or a null hypothesis rejected against its own result; percentages of one group that do not sum to 100 beyond rounding (unless respondents could choose more than one answer); a mean or correlation given a description its own interpretation scale does not allow (3.20 called "Strongly Agree" when the thesis's scale puts 2.51-3.25 at "Agree").
- **Before you flag a figure**, try the usual ways it can still be right: an average over the classes (macro or weighted) rather than one class, part of the sample (a test split, a subgroup, a separate evaluation) rather than all of it, and rounding. For a test result, also a one-tailed test, an adjusted p (Bonferroni, Tukey, Welch's t) or an exact test, if the thesis names one. If one fits, it is not an error. If the thesis does not say which one it used (for example, a `ONE-TAILED?` result where the thesis never says one-tailed), note that under `Gaps` and, if a panel would ask about it, in the Exposure list.
- **Contradictions**: the same quantity stated differently in two places (e.g. n=120 in Chapter 3, n=118 in Chapter 4), or a conclusion the results chapter does not support. Put both statements, briefly, in **Evidence**.
- **Qualitative counts**: a different number of participants in the methodology and in the participant profile, a quote from a participant code beyond the sample (P14 when there were 12), a theme said to be shared by "most participants" when the thesis's own count is 3 of 12, or a different number of themes in the abstract and in the results.
- **Citations against the reference list**: run the script bundled in this skill's folder on the converted thesis (or on the thesis file itself if it was Markdown or text), with the year on its title page:
  ```
  python3 <this skill's folder>/scripts/refs.py .defense/thesis --year 2026
  ```
  It reads author-date (Santos, 2019) and numbered [12] citations, and lists sources cited but not in the references, and citations whose year differs from the list. Read the snippet it gives for each, and drop anything that is not a citation (a place or a law followed by a year). Make one Fix item for all the missing sources and one for all the differing years, each listing the sources and pages in **Evidence**. The references it lists as never cited go under **Please check** in your reply, not here: a citation may be spelled differently. Record its recency line as a Numbers item (e.g. "26 of 52 references from 2016 on", locator: the References pages). If it finds no reference list, or almost no citations (footnote styles), skip the check and say so. Without Python, skip it.

Give each one an `F` ID and every locator. List only errors you can show from the text: a weak argument belongs in the Exposure list. The Evidence must show the mismatch on its own; if it does not, drop the item.

## Exposure list
Rank the other likely panel targets, highest risk first, in the template's format: a severity (`[high]`, `[med]` or `[low]`), the risk in one line with its map IDs and locator, then **Why** and a **Likely question** worded the way a panelist would ask it. Look for:
- Objectives marked `NOT ANSWERED` or `PARTIAL`.
- Claims with no evidence, or evidence weaker than the wording of the claim (`overclaim risk`).
- Method decisions with `NO JUSTIFICATION IN TEXT`.
- Results that depend on a limitation the thesis lists.
- Terms used but never defined.
- In a qualitative study: themes resting on one or two participants or on no quote, and findings worded as true of a whole population rather than of the participants (`overclaim risk`).
- A study with human participants that does not describe its ethics review, consent or data privacy (see **Studies with human participants**).
- Old references, from the recency Numbers item: `[med]` if fewer than half are from the last 10 years, `[low]` if fewer than half are from the last 5. If the thesis states its school's rule, use that rule instead.

Do not repeat Fix items here.

## Registering the weak spots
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

## Storage
- Coding agents (Claude Code, Codex, Cursor, Gemini CLI and others): save to `.defense/` in the user's project, with the Word copy at `.defense/thesis-map.docx`. Put any scratch files you make along the way (helper scripts, images pulled from the PDF) in `.defense/tmp/`, and never write outside the project folder.
- Chat apps with no persistent project folder (ChatGPT, Gemini, Claude.ai): use the `thesis-map.md` and `ledger.md` the user uploaded. You cannot edit a file in place, so build the map and the ledger in full and give each once, at the end, as a download (or one code block each if you cannot create files). Tell the user to keep them and add them to the Project's files (in Gemini, to attach them in each new chat). If you can run Python, also give them `thesis-map.docx` made with `render.py`.

## Rules
- Never fabricate thesis content, numbers or locators.
- If the thesis is missing something a panel would expect (e.g. no validation step), list it under `Gaps` as an observation, not as a claim of the thesis.
- Keep the thesis text local. Do not paste it into other tools.
