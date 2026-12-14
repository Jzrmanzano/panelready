# PanelReady part: a pre-defense (pre-oral or pre-final: some results in, others still to come)

<!-- Generated from skills/*/parts/pre-defense.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/pre-defense.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: add it to the Project files only while you prepare for a pre-defense (in Gemini, attach it in each chat).

---

## panelready-intake

Read this when the map's Stage is `pre-defense`: the defense before the final one, often called the pre-oral or pre-final defense, usually on a thesis with some results in and others still to come (a system built but not yet evaluated by its users, data gathering still going on). Follow it along with SKILL.md.

A pre-defense panel asks what the results so far show, what changed since the approved proposal and why, and whether the rest can be done before the final defense.

### Objectives
Trace each objective to its results as SKILL.md says and, where they are not in yet, to the plan for them, in the same `Answered by` and `Where answered` columns. Set **Status**:
- `ANSWERED`: as in SKILL.md.
- `PARTIAL`: some results address it, and the rest is still to come or missing. Put the results and the plan for the rest (`M`, `P` items) in Answered by, and say what is still to come in Where answered (`§4.2; user evaluation still to come, §3.6`).
- `PLANNED`: no results yet, and the methodology says what data will answer it (the instrument or source), from whom, and how the data will be analyzed. For an objective to build a system: how it will be tested and evaluated.
- `PARTLY PLANNED`: no results yet, and one of these is missing.
- `NOT PLANNED`: no results, and nothing in the methodology addresses it.

In **At a glance**, count all five: `Objectives: 2 answered, 1 partial, 1 planned, 0 partly planned, 0 not planned`. In your reply, head the objectives table's last column "Where it is answered, or how it will be", and mark ✅ `ANSWERED`, ⚠️ `PARTIAL` and `PARTLY PLANNED`, ⏳ `PLANNED` and ❌ `NOT PLANNED`.

### What is left
Add a **Plan** block after **Method decisions** for the work still to come before the final defense, one row each:
```
## Plan
| ID | What the thesis says is still to come | Kind | Locator |
|----|---------------------------------------|------|---------|
| P1 | User acceptance testing with 118 students, March 2027 | timeline | §3.6 |
```
- `timeline`: each step still to do, with its dates, and the date of the final defense or the due date, if stated.
- `access`: participants, records or a site still to be reached, and each permission it needs (requested, granted, or not yet asked).
- `resource`: what the remaining work needs that the researchers do not have yet (hardware, hosting, a data set, expert evaluators).
- `approval`: an ethics review still to come.
- `budget`: a cost still to be paid, if the thesis states one.

Steps already done are method decisions, as in a final thesis.

### Changes from the proposal
The panel holds the thesis to its approved proposal. Find each change the thesis states ("instead of", "was changed to", "originally", "due to"), and, in update mode from a proposal map, each method decision done differently from the plan (see `parts/update.md`). Write the change at the start of that method decision's Justification cell: `changed from <the plan>: <the reason as stated>`, or `changed from <the plan>: NO REASON IN TEXT`. An objective reworded, dropped or added since the proposal is a change too: map it as a method decision of its own (`Objective 4 dropped`), with the reason as stated.

### Fix before the defense
Apply SKILL.md's checks to the results that are in. For the work still to come, flag a timeline that runs past the final defense or the due date, and a sample size or date stated differently in two places.

### Exposure list
Add, each tied to its map IDs:
- An objective `NOT PLANNED` (`[high]`), or `PARTLY PLANNED` (`[high]` if the analysis is what is missing, otherwise `[med]`). Likely question: "Objective 4 has no results yet. How, and by when, will you answer it?"
- **A change from the proposal** with `NO REASON IN TEXT`: `[high]` if it changes the sample, the instrument, the analysis or an objective, otherwise `[med]`. With a stated reason: `[med]` for those, otherwise `[low]`. Likely question: "Your approved proposal said 120 respondents. Why do you have 85?"
- **A conclusion ahead of its results** (`overclaim risk`, `[high]`): the abstract, the conclusion or the recommendations answer an objective whose results are not in yet ("the system is effective" before its evaluation). Likely question: "Your evaluation has not been done. How can you conclude that the system is effective?"
- **The time left**: no timeline for the remaining work: `[med]`. Remaining steps that run past the final defense or the due date (`[high]`), or that leave no time to analyze the last data and write it up (`[med]`). Likely question: "Your evaluation ends March 10 and your final defense is March 20. When will you analyze the results?"
- **What the remaining work still needs**: participants, records or a site with no permission yet, or a group that is hard to reach (minors, patients): `[high]`. A resource the researchers do not have yet: `[med]`.

When you register the weak spots, the `Chapters:` line lists the chapters the manuscript has now. Intake adds the rest when the final thesis comes.

### Your reply
If the student has the panel's comments from the proposal defense and `.defense/revisions.md` does not hold them, add one line before the next step: record them with `/revisions` (in a chat app, `revisions`), because the pre-defense panel will ask how each one was addressed.

---

## panelready-spar

Read this when the map's `Stage` is `pre-defense`. Some results are in and some are not: ask about the results that are in as a final panel would, and about the rest as a proposal panel would, how and when they will come.

- **Chair**: each objective's progress, starting with any `NOT PLANNED`, `PARTLY PLANNED` or `PARTIAL` one: what is done, what is left, and when; and whether the remaining work fits before the final defense (`P` items of kind `timeline`), e.g. "Your user evaluation runs until March. When will Chapter 4 be complete?"
- **Methodologist**: what changed since the approved proposal and why (method decisions whose justification starts `changed from`), and whether the results can still answer the objectives after the change; the analysis of the results so far; and how the remaining data will be gathered (`access`, `approval`).
- **Domain expert**: what the results so far show against the related studies (`R`), and whether they still bear out the gap and contribution (`G`).
- **Practitioner**: for a system, which parts work now and which are not built yet; and what the remaining work needs that the researchers do not have yet (`resource`).

Never ask for the findings of an objective with no results yet, and never treat it as a failure: ask how and when it will be answered. Press on any conclusion the thesis already draws about it.

---

## panelready-check

Read this when the map's `Stage` is `pre-defense`, and apply it with the rules in SKILL.md.

Grade answers about the results that are in as SKILL.md says. An objective the map marks `PLANNED`, `PARTLY PLANNED` or `NOT PLANNED`, and the part of a `PARTIAL` one still to come, has no results yet:
- A result stated as found is `OUTSIDE-THESIS`. If the student has gathered it since this draft, tell them to put it in the manuscript before the defense: the panel checks what it was given.
- A conclusion about it ("the system is effective") is `OVERCLAIM`. An expectation tied to the plan ("we expect enrollment to be faster, and the trial in March will measure it") is fine.
- A date or sample size that differs from the plan is `NUMBER-MISMATCH`. A step the plan describes differently is `CONTRADICTS`.

On a change from the proposal: a reason the map records (the method decision's `changed from` note) is `SUPPORTED`. A reason the thesis does not give is `UNSUPPORTED`: tell the student to state it in Chapter 3. An answer that denies the change is `CONTRADICTS`.
