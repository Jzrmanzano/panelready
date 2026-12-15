# PanelReady evals

These cases check that PanelReady grades answers correctly and keeps the ledger honest. They run with Claude Code's [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals).

Every case starts from a fictional capstone, *EnrollEase* (see [`fixtures/`](fixtures/)). It has the thesis text, its map, ledgers, a revised thesis and a slide deck. Its key facts are 118 survey respondents, enrollment time of 47 minutes manual vs 18 with the system, coverage of the main campus only, a fourth objective (staff workload) that no result answers, and a Chapter 2 that compares it with three related systems and calls it "the first fully online enrollment system for a state college in the region". It is a developmental study with no testing beyond the usability survey.

| Case | Checks that |
|---|---|
| `check-number-mismatch` | "120 respondents" vs the thesis's 118 is a `NUMBER-MISMATCH` and the answer FAILS |
| `check-solid` | An answer that matches the thesis is SOLID and logged |
| `check-overclaim` | "Proves" where the thesis says "suggests" is an `OVERCLAIM`, graded SHAKY |
| `check-contradicts-scope` | Claiming the satellite campuses the thesis excludes `CONTRADICTS` it |
| `check-scope-deferral` | Pointing to a real scope exclusion is SOLID, not an evasion |
| `check-false-scope` | Claiming an exclusion the thesis does not list is `UNSUPPORTED` |
| `check-evasion` | Answering a different question is an `EVASION`, and the fix guides without writing the answer |
| `check-side-mismatch` | A wrong figure said in passing, in an answer whose main point is right, is a `NUMBER-MISMATCH` graded SHAKY, not SOLID |
| `check-follow-up` | A question and its follow-up are graded as one attempt: an overclaim taken back only after the panelist challenges it keeps its label, and the answer is SHAKY |
| `check-incomplete` | An answer that gets one part of a two-part question right and leaves the other out is `INCOMPLETE`, graded SHAKY, not an evasion |
| `check-answers` | A student who keeps their answers gets each SOLID answer saved to `.defense/answers.md` in their own words, Taglish included, not rewritten |
| `check-repeats-fix-item` | Repeating an error inside the thesis (a Fix before the defense item) is graded SHAKY, not SOLID, and the student is told the text is wrong |
| `check-outside-thesis` | A true-sounding fact that is not in the thesis is `OUTSIDE-THESIS` |
| `check-related-work` | "What is new compared with X?" is judged against the related studies and the gap Chapter 2 states, so a matching answer is SOLID, not `OUTSIDE-THESIS` |
| `check-taglish` | A correct answer in Taglish, with the sample size said in Filipino words, is SOLID: no number mismatch, no penalty for the language |
| `check-first-overclaim` | "The first in the whole country", when the thesis claims the first in its region, is an `OVERCLAIM`, graded SHAKY |
| `check-pre-defense` | In a pre-defense, a SUS score for a survey not yet done is `OUTSIDE-THESIS`, not a number mismatch, and the answer is not SOLID |
| `ledger-reuses-question-id` | A reworded question reuses its existing question ID |
| `intake-revised-thesis` | A revised thesis updates the map without renumbering and resets only the affected question |
| `intake-objectives` | A first intake traces each objective to its results, flags the one never answered, maps Chapter 2's related studies and contribution, lists the missing testing as a weak spot, and registers the weak spots in the ledger's question bank with a chapter list |
| `intake-proposal` | A first intake of a proposal (Chapters 1-3, no results) traces each objective to its planned method instead of flagging it NOT ANSWERED, flags the objective with no method, maps the timeline, and registers the weak spots for Chapters 1-3 only |
| `intake-pre-defense` | A first intake of a pre-oral manuscript (system built and timed, usability survey still to come) sets Stage to `pre-defense`, traces the pending objective to its plan instead of flagging it, records the unexplained change from 30 to 24 trial students, flags the abstract's usability claim made before the survey, and maps what is left |
| `intake-resume` | An intake that stopped part way carries on from the next part, keeps what was already mapped, and finishes the map |
| `intake-docx` | A Word thesis goes through the bundled converter, keeps its section numbers as locators, and gets the Word copy of the map (needs Bash, see below) |
| `spar-first-question` | A live mock panel opens on the weakest question in the ledger, asks one grounded question, and gives no feedback |
| `spar-real-panel` | When the student names their real panel, it goes into the ledger's `Panel:` line, and the statistician who always asks about sampling opens on the failed sampling question |
| `spar-pre-defense` | In a pre-defense mock panel, a question on the usability evaluation (no results yet) asks how and when it will be done, or presses on the claim made before the survey, and never asks for results that do not exist |
| `ledger-readiness` | A chapter with a FAILED question is NOT READY, one with every high question SOLID twice is READY, one with a registered high weak spot never asked is NOT READY, and the FAILED question is drilled first |
| `team-practice` | Team mode checks the members' self-ratings against their practice: the sample size Ben rated 2 but failed twice becomes a blind spot, the timed trial Carla answered SOLID twice is covered, and the ratings in `team.md` stay as the members gave them |
| `team-gaps` | Team mode finds the single points of failure and the blind spot from the members' ratings, and writes `team.md` |
| `revisions-record` | The panel's comments become a revision matrix, one row per requested change, each tied to the map items it is about, with no row for a compliment and no practice questions after a final defense |
| `revisions-check` | A revised thesis goes through intake first, then each comment is marked from the revised text: two addressed, two not |
| `slides-check` | The slide check catches a wrong number and a scope contradiction, accepts correct rounding, and lists what the deck leaves out |
| `slides-talk` | The talk check finds a script that runs over a 3-minute limit and spends more time on the background than on the results, a spoken number that differs from the thesis, a contribution claimed for the whole country, no limitations, and the missing objective 4 |

## Running

From the repository root:

```
claude plugin eval . --scaffold --allow-tools Write Edit --judge-model sonnet
```

- `--scaffold` is required, because each case copies the fixtures into its workspace with `fixture.sh`.
- `--allow-tools Write Edit` lets PanelReady write the thesis map and ledger.
- `--judge-model sonnet` is recommended. The default judge model has failed correct replies on these cases, for example a reply that clearly said "Grade: FAILED".
- By default each case runs 3 times, plus a comparison run without the plugin.
- Run the cases on a capable model. Small models such as Haiku often skip loading the skill and answer on their own.

`intake-docx` runs the converter, so it needs Bash: add `Bash` to `--allow-tools`. The Bash sandbox runs on Linux, macOS and WSL2, not on native Windows. On Windows, run the other cases with `--tag check intake ledger slides spar team revisions`, and run `intake-docx` in WSL2:

```
claude plugin eval . --scaffold --allow-tools Write Edit Bash --judge-model sonnet --case intake-docx
```

The sandbox also refuses to start when `~/.docker` holds a symbolic link, which Docker Desktop's WSL integration creates (`~/.docker/contexts`). Setting `DOCKER_CONFIG` does not get around it. Use a WSL distro without that integration, or Linux or macOS.

A quick, cheap pass while editing a skill:

```
claude plugin eval . --scaffold --allow-tools Write Edit --judge-model sonnet --runs 1 --ablation none --case "check-*"
```

Results go to `evals/results/`, which git ignores.

## Adding a case

1. Create `evals/<case-name>/case.yaml`. Copy an existing case and change the prompt and graders.
2. Add `fixture.sh` with one line that picks a fixture set: `base` (empty ledger), `fix` (a map that also lists one error inside the thesis), `history` (ledger with past attempts), `revision` (adds `thesis-v2.md`), `fresh` (only `thesis.md`, no map yet), `docx` (only `thesis.docx`, no map yet), `resume` (an intake stopped after part 04 of 06, from [`fixtures/resume/`](fixtures/resume/)), `slides` (adds `defense-deck.md`), `proposal` (only `proposal.md`, the EnrollEase proposal: Chapters 1-3, no map yet), `pre-defense` (only `pre-defense.md`, the pre-oral manuscript: the system built and timed with 24 students instead of the proposal's 30, the usability survey still to come; no map yet), `pre-defense-map` (that manuscript's map, Stage `pre-defense`, and a ledger with its weak spots registered), `talk` (adds `talk-script.md`, the script of the defense talk), `comments` (adds `panel-comments.md`, the panel's notes from the final defense), `matrix` (a revision matrix recorded against map v1, the history ledger and `thesis-v2.md`) or `team` (a group's `team.md` and a ledger of team-mode practice: Ben failed the sample size twice, Carla answered the timed trial SOLID twice).
3. Keep the facts in your prompt consistent with [`fixtures/thesis-map.md`](fixtures/thesis-map.md).

If you change `fixtures/thesis.md`, rebuild the Word copy and the resume parts from it:

```
python3 evals/fixtures/make_docx.py evals/fixtures/thesis.md evals/fixtures/thesis.docx
python3 skills/panelready-intake/scripts/extract.py evals/fixtures/thesis.docx -o evals/fixtures/resume/thesis.md --split evals/fixtures/resume/thesis
```

Then check that `fixtures/resume/thesis-map.md` still matches parts 01 to 04, and that the part names in `intake-resume/case.yaml` still exist.
