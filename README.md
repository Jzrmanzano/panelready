# PanelReady

Practice your thesis or capstone defense against a panel that **checks your answers against your own thesis**, and track whether you are actually getting ready.

Most defense-prep tools generate likely questions. PanelReady does that too, but it adds two things:

1. **Answer checking.** Panels often catch a student contradicting their own thesis, quoting a number that differs from Chapter 4, or claiming more than the evidence shows. PanelReady builds a map of your thesis (claims, numbers, method decisions, limitations, each with a locator) and checks every answer against it.
2. **Readiness tracking.** Every graded answer goes into an append-only ledger. A script, not an opinion, tells you which chapters are ready and what to drill next.

It also has a **team mode** for group capstones: it finds the parts only one member can explain.

Works with Claude Code and other agents that read `SKILL.md` skills.

## Commands

| Command | What it does |
|---|---|
| `/intake <thesis file>` | Reads the whole thesis, builds `.defense/thesis-map.md` and a ranked list of likely weak spots, including contradictions inside the thesis itself |
| `/spar [live\|coach]` | Mock panel (Methodologist, Domain expert, Practitioner, Chair). One grounded question at a time, adaptive follow-ups |
| `/check <question> \| <answer>` | Checks one answer against the thesis map and grades it SOLID / SHAKY / FAILED |
| `/ledger` | Shows readiness per chapter and the next three questions to drill |
| `/team <names>` | Ownership matrix and single points of failure for group defenses |

## Install

Copy the folders into your project (or your user folder for all projects):

```
.claude/skills/   <- contents of skills/
.claude/commands/ <- contents of commands/
scripts/readiness.py and templates/ stay in the project root
```

Python 3 is needed only for `/ledger` readiness. Nothing else to install.

## Typical flow

1. `/intake thesis.docx` and confirm the map is right.
2. `/spar` for a full session in `live` mode (no feedback until the end, like the real thing).
3. Read the debrief. Re-drill weak answers with `/spar coach` or `/check`.
4. `/ledger` after each session. A chapter is `READY` only when every high-severity question is graded SOLID in two different sessions and nothing is FAILED.

## Verdicts

`SUPPORTED`, `CONTRADICTS`, `NUMBER-MISMATCH`, `UNSUPPORTED`, `OVERCLAIM`, `OUTSIDE-THESIS`, `EVASION`. See `skills/answer-check/SKILL.md`.

## Privacy

Your thesis and answers stay in the `.defense/` folder in your project. Add `.defense/` to `.gitignore` if the repo is public.

## Limits

- It is practice, not a prediction. Your advisor's guidance comes first.
- Checks are only as good as the thesis map. Review the map after `/intake`.
- It judges against your thesis text, not against the world.
- The AI can misjudge an answer. Dispute a grade by re-running the check, and the ledger keeps both rows.

## License

MIT. See `LICENSE`.
