# PanelReady

Practice your thesis or capstone defense against a panel that **checks your answers against your own thesis**, and track whether you are actually getting ready.

Most defense-prep tools generate likely questions. PanelReady does that too, but it adds two things:

1. **Answer checking.** Panels often catch a student contradicting their own thesis, quoting a number that differs from Chapter 4, or claiming more than the evidence shows. PanelReady builds a map of your thesis (claims, numbers, method decisions, limitations, each with a locator) and checks every answer against it.
2. **Readiness tracking.** Every graded answer goes into an append-only ledger. A script, not an opinion, tells you which chapters are ready and what to drill next.

It also has a **team mode** for group capstones: it finds the parts only one member can explain.

Works with **Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Windsurf, Kiro** and any other agent that reads `SKILL.md` skills, and with **ChatGPT, Gemini and Claude.ai** through a chat bundle.

## Install

### Claude Code (plugin)

```
/plugin install panelready --marketplace Jzrmanzano/panelready
```

On Claude Code older than 2.1.275, use two steps:

```
/plugin marketplace add Jzrmanzano/panelready
/plugin install panelready@panelready
```

### Any coding agent (npx)

Run this inside your thesis project:

```
npx panelready install
```

It finds the agents on your computer and copies the skills to the folder each one reads. Useful options:

| Command | What it does |
|---|---|
| `npx panelready install -a codex,cursor` | Pick agents (`npx panelready agents` lists them and their folders) |
| `npx panelready install --global` | Install for all your projects instead of this one |
| `npx panelready doctor` | Check Python and where PanelReady is installed |

You can also use the open skills installer, which knows 40+ agents:

```
npx skills add Jzrmanzano/panelready
```

### ChatGPT, Gemini, Claude.ai (chat apps)

Chat apps cannot read a skills folder on your computer, so PanelReady ships a chat bundle in [`chat/`](chat/) (or run `npx panelready chat` to get a copy).

1. Create a **Project** in ChatGPT or Claude.ai, or a **Gem** in Gemini.
2. Paste the contents of [`chat/INSTRUCTIONS.md`](chat/INSTRUCTIONS.md) into its instructions.
3. Upload [`chat/panelready.md`](chat/panelready.md) and [`chat/readiness.py`](chat/readiness.py) as project files.
4. Upload your thesis and type `intake`.

If your plan lets you upload skills directly (ChatGPT and Claude.ai both support `SKILL.md` skills on some plans), zip each folder in [`skills/`](skills/) and upload the zips instead.

**Your files in a chat app:** there is no `.defense/` folder, so PanelReady gives you `thesis-map.md` and `ledger.md` as downloads. Keep them, and upload the latest copies at the start of each session (or replace the old ones in the project files).

### Manual

Copy the folders in `skills/` into your agent's skills folder (`npx panelready agents` shows where each agent looks). For Claude Code, also copy `commands/` into `.claude/commands/`. Each skill folder is self-contained, so copy whole folders.

Python 3 is needed only for exact `/ledger` readiness. Without it, the AI applies the same rules by hand and tells you so.

## Commands

| Claude Code | Chat apps | Other agents | What it does |
|---|---|---|---|
| `/intake <thesis file>` | `intake` + attach thesis | "PanelReady intake thesis.docx" | Reads the whole thesis, builds the thesis map and a ranked list of likely weak spots, including contradictions inside the thesis itself |
| `/spar [live\|coach]` | `spar` | "PanelReady mock panel" | Mock panel (Methodologist, Domain expert, Practitioner, Chair). One grounded question at a time, adaptive follow-ups |
| `/check <question> \| <answer>` | `check ... \| ...` | "PanelReady check my answer" | Checks one answer against the thesis map and grades it SOLID / SHAKY / FAILED |
| `/ledger` | `ledger` | "PanelReady ledger" | Shows readiness per chapter and the next three questions to drill |
| `/team <names>` | `team <names>` | "PanelReady team mode" | Ownership matrix and single points of failure for group defenses |

With the Claude Code plugin, commands may also appear as `/panelready:intake` and so on if another plugin uses the same name. In other agents, the skills load on their own when your request matches. You can also call them by name (`thesis-intake`, `mock-panel`, `answer-check`, `defense-ledger`, `team-defense`).

## Typical flow

1. `/intake thesis.docx` and confirm the map is right.
2. `/spar` for a full session in `live` mode (no feedback until the end, like the real thing).
3. Read the debrief. Re-drill weak answers with `/spar coach` or `/check`.
4. `/ledger` after each session. A chapter is `READY` only when every high-severity question is graded SOLID in two different sessions and nothing is FAILED.

## Verdicts

`SUPPORTED`, `CONTRADICTS`, `NUMBER-MISMATCH`, `UNSUPPORTED`, `OVERCLAIM`, `OUTSIDE-THESIS`, `EVASION`. See `skills/answer-check/SKILL.md`.

## Privacy

In coding agents, your thesis and answers stay in the `.defense/` folder in your project. Add `.defense/` to `.gitignore` if the repo is public. In chat apps, your thesis goes to that app's provider under your account's settings.

## Limits

- It is practice, not a prediction. Your advisor's guidance comes first.
- Checks are only as good as the thesis map. Review the map after `/intake`.
- It judges against your thesis text, not against the world.
- The AI can misjudge an answer. Dispute a grade by re-running the check, and the ledger keeps both rows.

## Development

```
npm test         # skill structure, manifests, installer, readiness script
npm run build    # regenerate chat/ after editing any SKILL.md or template
```

`skills/` is the single source. `chat/panelready.md` and `chat/readiness.py` are generated from it, and `npm test` fails if they are stale. Keep the version in `package.json` and `.claude-plugin/*.json` the same.

## License

MIT. See `LICENSE`.
