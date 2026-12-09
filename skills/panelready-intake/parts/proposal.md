# Intake: a research proposal

Read this when the map's Stage is `proposal`: a thesis with no results yet, usually Chapters 1-3. Follow it along with SKILL.md.

A proposal panel asks whether the plan can answer the objectives, whether it can be done in time, and why the study matters. There are no results to trace, so marking every objective `NOT ANSWERED` would be a false alarm.

## Objectives
Trace each objective to its plan. Rename the Objectives table's `Answered by` and `Where answered` columns to `Planned in` and `Where planned`, fill them with the method decisions (`M`) that will answer it and their locators, and set **Status**:
- `PLANNED`: the methodology says what data will answer it (the instrument or source), from whom (the sample or participants), and how the data will be analyzed (the statistical treatment or analysis). For an objective to build a system: the development model and how the system will be tested and evaluated.
- `PARTLY PLANNED`: one of these is missing (for example, an instrument but no analysis), or the plan covers only part of the objective.
- `NOT PLANNED`: nothing in the methodology addresses it.

In **At a glance**, count them the same way: `Objectives: 3 planned, 0 partly planned, 1 not planned`. In your reply, head the objectives table's last column "How it will be answered", and mark ✅ `PLANNED`, ⚠️ `PARTLY PLANNED` and ❌ `NOT PLANNED`.

## The plan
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

## Fix before the defense
Apply SKILL.md's checks that fit a proposal: the Slovin sample size, figures in the background or the budget that do not add up, a sample size or date stated differently in two places, a timeline that runs past the stated due date, and the citation check. Skip the test-result check: there are no results yet.

## Exposure list
Add, each tied to its map IDs:
- An objective `NOT PLANNED` (`[high]`), or `PARTLY PLANNED` (`[high]` if the analysis is what is missing, otherwise `[med]`). Likely question: "Which instrument and which analysis will answer Objective 4?"
- **Feasibility**: participants, records or a site the study depends on with no permission yet, or a group that is hard to reach (minors, patients): `[high]`. A resource the researchers do not have yet (hardware, paid software, a data set), or a sample size with no word on how it will be reached: `[med]`.
- **Timeline**: no timeline: `[med]`. No time for validating and pilot-testing the instrument, or for the ethics review, before data gathering; or data gathering and analysis squeezed into the last weeks: `[med]`. Likely question: "Your Gantt chart gives data gathering two weeks. Is that enough for 118 respondents?"
- **Significance**: none stated, or benefits that no objective will show: `[med]`. Likely question: "Who exactly benefits, and how will you know?"
- **An expected result stated as a finding** ("the system will cut enrollment time in half") with nothing behind it: `overclaim risk`, `[med]`.

When you register the weak spots, the `Chapters:` line lists the proposal's own chapters (`Chapters: Ch1, Ch2, Ch3`). Intake adds the rest when the final thesis comes.
