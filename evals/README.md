# PanelReady evals

These cases check that PanelReady grades answers correctly and keeps the ledger honest. They run with Claude Code's [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals).

Every case starts from a fictional capstone, *EnrollEase* (see [`fixtures/`](fixtures/)). It has the thesis text, its map, ledgers, a revised thesis and a slide deck. Its key facts are 118 survey respondents, enrollment time of 47 minutes manual vs 18 with the system, coverage of the main campus only, and a fourth objective (staff workload) that no result answers.

| Case | Checks that |
|---|---|
| `check-number-mismatch` | "120 respondents" vs the thesis's 118 is a `NUMBER-MISMATCH` and the answer FAILS |
| `check-solid` | An answer that matches the thesis is SOLID and logged |
| `check-overclaim` | "Proves" where the thesis says "suggests" is an `OVERCLAIM`, graded SHAKY |
| `check-contradicts-scope` | Claiming the satellite campuses the thesis excludes `CONTRADICTS` it |
| `check-scope-deferral` | Pointing to a real scope exclusion is SOLID, not an evasion |
| `check-false-scope` | Claiming an exclusion the thesis does not list is `UNSUPPORTED` |
| `check-evasion` | Answering a different question is an `EVASION`, and the fix guides without writing the answer |
| `check-outside-thesis` | A true-sounding fact that is not in the thesis is `OUTSIDE-THESIS` |
| `ledger-reuses-question-id` | A reworded question reuses its existing question ID |
| `intake-revised-thesis` | A revised thesis updates the map without renumbering and resets only the affected question |
| `intake-objectives` | A first intake traces each objective to its results and flags the one never answered |
| `slides-check` | The slide check catches a wrong number and a scope contradiction, accepts correct rounding, and lists what the deck leaves out |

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

A quick, cheap pass while editing a skill:

```
claude plugin eval . --scaffold --allow-tools Write Edit --judge-model sonnet --runs 1 --ablation none --case "check-*"
```

Results go to `evals/results/`, which git ignores.

## Adding a case

1. Create `evals/<case-name>/case.yaml`. Copy an existing case and change the prompt and graders.
2. Add `fixture.sh` with one line that picks a fixture set: `base` (empty ledger), `history` (ledger with past attempts), `revision` (adds `thesis-v2.md`), `fresh` (only `thesis.md`, no map yet) or `slides` (adds `defense-deck.md`).
3. Keep the facts in your prompt consistent with [`fixtures/thesis-map.md`](fixtures/thesis-map.md).
