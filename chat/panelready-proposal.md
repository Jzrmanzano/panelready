# PanelReady part: a proposal defense (a thesis with no results yet)

<!-- Generated from skills/*/parts/proposal.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/proposal.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: add it to the Project files only while you prepare for a proposal defense (in Gemini, attach it in each chat).

---

## panelready-intake

Read this when the map's Stage is `proposal`: a thesis with no results yet, usually Chapters 1-3. Follow it along with SKILL.md.

A proposal panel asks whether the plan can answer the objectives, whether it can be done in time, and why the study matters. There are no results to trace, so marking every objective `NOT ANSWERED` would be a false alarm.

### Objectives
Trace each objective to its plan. Rename the Objectives table's `Answered by` and `Where answered` columns to `Planned in` and `Where planned`, fill them with the method decisions (`M`) that will answer it and their locators, and set **Status**:
- `PLANNED`: the methodology says what data will answer it (the instrument or source), from whom (the sample or participants), and how the data will be analyzed (the statistical treatment or analysis). For an objective to build a system: the development model and how the system will be tested and evaluated.
- `PARTLY PLANNED`: one of these is missing (for example, an instrument but no analysis), or the plan covers only part of the objective.
- `NOT PLANNED`: nothing in the methodology addresses it.

In **At a glance**, count them the same way: `Objectives: 3 planned, 0 partly planned, 1 not planned`. In your reply, head the objectives table's last column "How it will be answered", and mark ✅ `PLANNED`, ⚠️ `PARTLY PLANNED` and ❌ `NOT PLANNED`.

### The plan
Add this block after **Method decisions**, and map what the plan depends on, one row each:
```
## Plan
| ID | What the proposal says | Kind | Locator |
|----|------------------------|------|---------|
| P1 | Data gathering, January to February 2027 | timeline | Gantt chart, p. 31 |
```
- `timeline`: each phase of the schedule (Gantt chart or timetable) with its dates, and the date the study is due, if stated.
- `budget`: each cost, the total, and who pays.
- `resource`: equipment, software, hosting, data sets and skills the plan needs, and whether the researchers already have them.
- `access`: the participants, records or site the data will come from, and each permission it needs (requested, granted, or not yet asked).
- `approval`: the ethics review the study still needs, and when.

Map the significance of the study (each group it says will benefit, and how) in **Research gap and contribution**, one row per group, with kind `significance`.

### Fix before the defense
Apply SKILL.md's checks that fit a proposal: the Slovin sample size, figures in the background or the budget that do not add up, a sample size or date stated differently in two places, a timeline that runs past the stated due date, and the citation check. Skip the test-result check: there are no results yet.

### Exposure list
Add, each tied to its map IDs:
- An objective `NOT PLANNED` (`[high]`), or `PARTLY PLANNED` (`[high]` if the analysis is what is missing, otherwise `[med]`). Likely question: "Which instrument and which analysis will answer Objective 4?"
- **Feasibility**: participants, records or a site the study depends on with no permission yet, or a group that is hard to reach (minors, patients): `[high]`. A resource the researchers do not have yet (hardware, paid software, a data set), or a sample size with no word on how it will be reached: `[med]`.
- **Timeline**: no timeline: `[med]`. No time for validating and pilot-testing the instrument, or for the ethics review, before data gathering; or data gathering and analysis squeezed into the last weeks: `[med]`. Likely question: "Your Gantt chart gives data gathering two weeks. Is that enough for 118 respondents?"
- **Significance**: none stated, or benefits that no objective will show: `[med]`. Likely question: "Who exactly benefits, and how will you know?"
- **An expected result stated as a finding** ("the system will cut enrollment time in half") with nothing behind it: `overclaim risk`, `[med]`.

When you register the weak spots, the `Chapters:` line lists the proposal's own chapters (`Chapters: Ch1, Ch2, Ch3`). Intake adds the rest when the final thesis comes.

---

## panelready-spar

Read this when the map's `Stage` is `proposal`. There are no results yet: the panel asks whether the plan can answer the objectives, whether it can be done in time, and why the study matters.

- **Chair**: how each objective will be answered (the Objectives' `Planned in`), starting with any `NOT PLANNED` or `PARTLY PLANNED` one; the scope; and whether the timeline (`P` items of kind `timeline`) is realistic, e.g. "Your Gantt chart gives data gathering two weeks. What if respondents are slow to answer?"
- **Methodologist**: whether the design, sample, instrument and analysis fit each objective; how the instrument will be validated and pilot-tested before data gathering; how the sample will be reached (`access` items); and the ethics review still to come (`approval`).
- **Domain expert**: the gap and what the study will add (`G`), against the related studies (`R`).
- **Practitioner**: the significance (`G` items of kind `significance`): who benefits and how they will know; what the study needs that the researchers do not have yet (`resource`, `budget`); and what they will do if a permission or resource falls through.

Never ask about findings: there are none. Asking what the student expects to find is fine, and the answer is judged against the plan.

---

## panelready-check

Read this when the map's `Stage` is `proposal`, and apply it with the rules in SKILL.md.

A proposal holds a plan, not results:
- A result stated as found ("the system cut enrollment time in half") is `OUTSIDE-THESIS`: there are no results yet. An expected result stated as certain ("it will prove...", "it will surely reduce...") is `OVERCLAIM`. An expectation tied to an objective ("we expect enrollment time to drop, and Objective 3 will measure it") is fine.
- A step the plan does not include ("we will pilot-test the questionnaire first") is `OUTSIDE-THESIS`. Tell the student it may be a good change, and that the panel will ask for it in Chapter 3.
- A date, sample size or cost that differs from the plan's is `NUMBER-MISMATCH`. A step the plan describes differently ("we will interview them" when the plan is a survey) is `CONTRADICTS`.
