---
description: Show defense readiness per chapter and what to drill next, or make the progress report for your adviser
argument-hint: [report]
disable-model-invocation: true
---

First load the `panelready-ledger` skill with the Skill tool, then follow it. Run the skill's bundled `scripts/readiness.py` on `.defense/ledger.md` with `--map .defense/thesis-map.md`, and report the table, the next three questions to drill, and any patterns, members and map coverage it prints. If the user asked for a report ($ARGUMENTS), also make the Word progress report for the adviser, as the skill's `parts/report.md` says. If the ledger does not exist, say so and suggest `/intake` (or `/spar` if a thesis map exists).
