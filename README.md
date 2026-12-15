<div align="center">

<img src="assets/panelready-banner.png" alt="PanelReady: Practice your defense. Check every answer." width="720">

### Rehearse your thesis defense against a panel that has actually read your thesis.

PanelReady questions you like a real defense panel, then checks every answer against **your own thesis**:<br/>
the numbers in your results, the claims in your conclusion, the limitations you admitted.<br/>
It tells you which chapters are ready and what to drill next.

[![CI](https://github.com/Jzrmanzano/panelready/actions/workflows/ci.yml/badge.svg)](https://github.com/Jzrmanzano/panelready/actions/workflows/ci.yml)
[![npm](https://img.shields.io/npm/v/panelready)](https://www.npmjs.com/package/panelready)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757)](#claude-code)
[![Agent skills](https://img.shields.io/badge/Codex_%C2%B7_Cursor_%C2%B7_Gemini_CLI_%C2%B7_Copilot-skills-4B5563)](#codex-cursor-gemini-cli-copilot-and-more)
[![Chat apps](https://img.shields.io/badge/ChatGPT_%C2%B7_Gemini_%C2%B7_Claude.ai-projects-10A37F)](#chatgpt-gemini-or-claudeai)

**[Quick start](#quick-start)** · **[See it in action](#see-it-in-action)** · **[How it works](#how-it-works)** · **[Commands](#commands)** · **[FAQ](#faq)** · **[Help test it](#help-test-panelready)**

</div>

---

## Why PanelReady

Most defense-prep tools hand you a list of likely questions. Real panels do something harder: they **catch you contradicting yourself**.

> *"You just said 120 respondents. Your Table 4.1 says 118. Which is it?"*

PanelReady is built for that moment.

| | |
|---|---|
| 🔍 **Checks you against your thesis** | Every answer is compared with a map of your thesis (claims, numbers, method choices, limitations), each with a chapter, page or table locator. |
| 🎯 **Finds weak spots first** | Before you practice, it lists the errors a panel can catch on the spot (figures that don't add up, p-values that don't fit their test statistic, a Slovin sample size your own formula doesn't give, an NPV or payback period your own cash flows don't give, sources missing from your references, chapters that contradict each other) and ranks what the panel is likely to ask, such as objectives your results never answer, tests that don't fit your design, and a contribution claim your Chapter 2 doesn't back. |
| 🖥️ **Checks your slides and your talk** | Every number, chart and speaker note in your deck is checked against the thesis, so the panel never sees a figure that differs from Chapter 4. Your script or rehearsal transcript is timed slide by slide against your time limit. |
| 📒 **Tracks readiness with data** | Every graded answer is logged. A script, not a feeling, decides when a chapter is ready. |
| 👥 **Covers group capstones** | Team mode finds the parts that only one member can explain. |
| 📝 **Keeps the revision matrix** | After the defense, it ties each panel comment to your thesis, checks your revised thesis against it, and makes the Word table your school asks for. |

## See it in action

*An example from a sample capstone.*

> **Methodologist** · `M2` `N4` · high severity
>
> How many respondents did you have, and how did you arrive at that number?

**Student:** "We had 120 respondents based on Slovin's formula, and our results prove the system speeds up enrollment for all state universities."

**PanelReady:** 🔴 **FAILED**. The sample size you quoted is not the one in your results chapter.

| What you said | Verdict | What your thesis says |
|---|---|---|
| "120 respondents" | `NUMBER-MISMATCH` | 120 in §3.3, but n = 118 in Table 4.1 |
| "based on Slovin's formula" | `SUPPORTED` | §3.3 |
| "prove the system speeds up enrollment" | `OVERCLAIM` | Chapter 5 says the results *suggest* |
| "for all state universities" | `CONTRADICTS` | `S1`: one campus only (§1.5) |

**Fix:** Use the Table 4.1 figure and explain the gap with §3.3 before the panel asks. Say "suggests", and state your one-campus scope yourself. Naming a limitation first is a strong move.

After each session, `/ledger` shows where you stand. This is real output for [`examples/ledger.sample.md`](examples/ledger.sample.md):

```
Chapter    Questions  Solid  Shaky Failed  Stale  Unasked  Readiness
Ch1                1      0      0      0      0        1  NOT READY
Ch2                0      0      0      0      0        0  NOT STARTED
Ch3                2      1      1      0      0        0  READY
Ch4                2      0      0      1      1        0  NOT READY
Ch5                1      0      1      0      0        0  NO HIGH-SEVERITY QUESTIONS YET

Drill next:
  Q-C4-baseline [failed, high] choice of baseline
  Q-C4-accuracy [stale, high] accuracy figure 92%
  Q-C1-objective-3 [unasked, high] Where in your results do you answer Objective 3?

Patterns (labels flagged in two or more answers):
  OVERCLAIM  2 answers in 2 sessions, last 2026-12-02-a (Ch3 1, Ch4 1)
```

Chapter 3 is READY because the sample-size question, FAILED at first, was then answered SOLID in two later sessions. Chapter 4 is not: one high-severity question still fails, and the accuracy question went **stale** when a revised thesis changed that figure, so it has to be answered again. Chapter 1 is not ready either: intake found that Objective 3 is only partly answered, and nobody has asked about it yet. Nobody has asked about Chapter 2 at all. Across sessions, the student keeps claiming more than the evidence shows.

## How it works

```mermaid
flowchart LR
    A["📄 Your thesis"] -->|intake| B["🗺️ Thesis map"]
    B --> C["🎤 Mock panel"]
    C --> D["🔍 Answer check"]
    D --> E["📒 Ledger"]
    E --> F{"Chapters ready?"}
    F -->|"not yet: drill weak spots"| C
    F -->|yes| G["🎓 Defense day"]
    G -->|panel comments| H["📝 Revision matrix"]
```

1. **Intake.** PanelReady reads the *whole* thesis and builds a thesis map: every claim, number, method decision, limitation and defined term, and the related studies, research gap and contribution from Chapter 2, each with a locator. It traces each objective to the results that answer it (in a proposal, to the method that will answer it), redoes the thesis's arithmetic, and ranks the likely panel targets. You get a short summary in the chat, a Word copy of the whole map (`.defense/thesis-map.docx`) to open in Word, Google Docs or WPS, print, or share with your adviser, and a one-page defense card for the night before (`.defense/defense-card.docx`). Word and PDF files keep their heading and page numbers, so locators read like "§1.5", "Table 4.1" or "p. 34".
2. **Spar.** A four-person panel questions you one question at a time, with follow-ups when an answer is vague or contradicts your thesis.
3. **Check.** Each answer is split into separate claims, and each claim gets a verdict with a locator. The whole answer is graded SOLID, SHAKY or FAILED.
4. **Ledger.** Every grade is appended to your ledger, with the verdicts that sank it. A question bank keeps the same ID for the same question, however it is worded, so your attempts add up. Intake puts every weak spot it found into the bank before you practice. A chapter is **READY** only when every high-severity question was SOLID on **two different days** and nothing is FAILED, so a weak spot you have not been asked about yet keeps its chapter NOT READY, and a chapter nobody has asked about shows as NOT STARTED. The ledger also points out mistakes you keep repeating (say, wrong numbers in three sessions), and which parts of your thesis the panel has not touched yet. Give it your defense date and it counts the days left and the solid answers a day you need. `/ledger report` turns it into a Word progress report for your adviser.

<p align="center"><img src="assets/map-preview.png" alt="The first page of the Word copy of the thesis map for the sample capstone: a summary, the objectives with their status and page, a red 'Fix before the defense' list, and the first weak spot with its likely question" width="720"></p>
<p align="center"><sub>The Word copy of the map for a sample capstone: objectives, fixes and weak spots first, each with its page.</sub></p>

### Meet the panel

| Panelist | Presses you on |
|---|---|
| 🧪 **Methodologist** | Sampling, instruments, validity, why this method and not another, whether each test fits your data |
| 📚 **Domain expert** | Related work, theory, what is actually new compared with the studies in your Chapter 2 |
| 🏭 **Practitioner** | Real-world use, cost, who benefits, deployment and upkeep, "so what?" |
| 🪑 **Chair** | Where each objective is answered, scope, your contribution in one sentence, limitations |

Know who is on your panel? Tell PanelReady each member's field, and anything they always ask about. It casts them as the panelists above and leans its questions toward their fields (in a chat app, add `panelready-real-panel.md`).

Choose **live** mode for a realistic run (no feedback until the debrief) or **coach** mode to get feedback after every answer.

## Quick start

Pick the tool you already use:

| You use | Install | |
|---|---|---|
| **Claude Code** | `/plugin install panelready --marketplace Jzrmanzano/panelready` | [Details](#claude-code) |
| **Codex, Cursor, Gemini CLI, Copilot, OpenCode, Windsurf, Kiro** | `npx panelready install` | [Details](#codex-cursor-gemini-cli-copilot-and-more) |
| **ChatGPT, Gemini, Claude.ai** | Add files from `chat/` to a Project (a skill in Gemini) | [Details](#chatgpt-gemini-or-claudeai) |

Then run your first session:

1. `/intake thesis.docx` and check that the map read your thesis correctly.
2. `/spar` for a full mock defense (live mode, 12 questions).
3. Read the debrief, then re-drill weak answers with `/spar coach` or `/check`.
4. `/ledger` after every session, and `/ledger report` when your adviser asks how you are doing.
5. `/slides deck.pptx` once your presentation is ready, and `/slides script.docx 15` to time your talk against a 15-minute limit.
6. After the defense, `/revisions` with the panel's comments.

### Claude Code

```
/plugin install panelready --marketplace Jzrmanzano/panelready
```

<details>
<summary>Using Claude Code older than 2.1.275?</summary>

```
/plugin marketplace add Jzrmanzano/panelready
/plugin install panelready@panelready
```

</details>

### Codex, Cursor, Gemini CLI, Copilot and more

Run this in your thesis folder:

```
npx panelready install
```

It finds the AI agents on your computer and puts the skills where each one looks (and the slash commands, for Claude Code). You can also use the open skills installer, which supports 40+ agents:

```
npx skills add Jzrmanzano/panelready
```

<details>
<summary>Installer options</summary>

| Command | What it does |
|---|---|
| `npx panelready install -a codex,cursor` | Install for specific agents only |
| `npx panelready install --global` | Install for all your projects, not just this one |
| `npx panelready agents` | List supported agents and the folders they read |
| `npx panelready doctor` | Check Python and where PanelReady is installed |

</details>

### ChatGPT, Gemini or Claude.ai

No install needed. Everything is in the [`chat/`](chat/) folder. To download a file, open it and click the download button (the arrow pointing down) at the top right.

**Claude.ai**

1. Create a **Project**.
2. Paste [`chat/INSTRUCTIONS.md`](chat/INSTRUCTIONS.md) into its instructions.
3. Add [`chat/panelready.md`](chat/panelready.md) and [`chat/readiness.py`](chat/readiness.py) to the project files. If your study is qualitative or mixed methods, also add [`chat/panelready-qualitative.md`](chat/panelready-qualitative.md). If you built a system, add [`chat/panelready-developmental.md`](chat/panelready-developmental.md). For a feasibility study, add [`chat/panelready-feasibility.md`](chat/panelready-feasibility.md). For a proposal defense, add [`chat/panelready-proposal.md`](chat/panelready-proposal.md). For a pre-defense (pre-oral or pre-final), add [`chat/panelready-pre-defense.md`](chat/panelready-pre-defense.md). Once you know who is on your panel, add [`chat/panelready-real-panel.md`](chat/panelready-real-panel.md). For a group capstone, add [`chat/panelready-team.md`](chat/panelready-team.md). To keep your own SOLID answers for the night before, add [`chat/panelready-answers.md`](chat/panelready-answers.md).
4. Start a chat in the project, attach your thesis with [`chat/panelready-intake.md`](chat/panelready-intake.md), [`chat/extract.py`](chat/extract.py), [`chat/render.py`](chat/render.py), [`chat/stats.py`](chat/stats.py) and [`chat/refs.py`](chat/refs.py), and type `intake`. These stay out of the project files: only the intake chat needs them.
5. Download `thesis-map.md` (and the Word files, `thesis-map.docx` and `defense-card.docx`), add `thesis-map.md` to the project files, then start a new chat and type `spar`.

**ChatGPT**

ChatGPT's project box cannot hold the full instructions, and some free accounts cannot add files to a Project. So this setup uses a short instruction block and attaches the files in each chat. Nothing is saved between chats except what you attach, so keep your downloads together.

1. Create a **Project**. Open **Project settings** and paste this into **Project Instructions**:

   ```
   You are PanelReady: a mock thesis or capstone defense panel. You check the student's answers against their own thesis and track whether they are getting ready.

   Before acting, read the file panelready.md and follow it exactly. If it is not attached, ask the student to attach it. Read the other parts (panelready-intake.md, panelready-revisions.md, panelready-slides.md, panelready-talk.md, etc.) only when panelready.md or the student's message says to, and ask for them if they are missing.

   Commands (a leading slash is optional):
   - intake: build the thesis map from the attached thesis.
   - spar [live|coach] [chapter or number]: mock panel, one question at a time.
   - check <question> | <answer>: grade one answer.
   - slides, ledger, team <names>, revisions.

   Never invent thesis content, numbers or locators. Do not write the student's answers unless they ask.
   ```

2. Start a new chat in the project. Attach [`chat/panelready.md`](chat/panelready.md) and [`chat/readiness.py`](chat/readiness.py) with the paperclip, then type your command, such as `spar 6`, `ledger` or `check <question> | <answer>`.
3. For intake, start a chat and attach your thesis with [`chat/panelready-intake.md`](chat/panelready-intake.md), [`chat/extract.py`](chat/extract.py), [`chat/render.py`](chat/render.py), [`chat/stats.py`](chat/stats.py) and [`chat/refs.py`](chat/refs.py), then type `intake`. Attach the thesis only in this chat.
4. Download `thesis-map.md` (and `thesis-map.docx` and `defense-card.docx`). For practice, start a new chat and attach `panelready.md`, `readiness.py` and `thesis-map.md`, then type `spar`.
5. After each session, download `ledger.md`. In the next chat, attach it with the other files, and replace any older copy you have.
6. If you need a part (qualitative, developmental, feasibility, proposal, pre-defense, real panel) or team mode (`panelready-team.md`), attach it in each chat where you need it, as in the Claude.ai steps.

**Gemini**

Gemini replaced Gems with skills in November 2026. It will not use a skill that contains `.py` files, so leave the scripts out. Set it up on the web or the Mac app.

1. Create a **skill** and paste [`chat/INSTRUCTIONS.md`](chat/INSTRUCTIONS.md) into its instructions.
2. Add [`chat/panelready.md`](chat/panelready.md) to the skill, and no other file.
3. Start a chat, type `@` and pick the skill, attach your thesis and [`chat/panelready-intake.md`](chat/panelready-intake.md), and type `intake`. If your study is qualitative, you built a system, your thesis is a feasibility study, or your next defense is the proposal defense or a pre-defense, also attach [`chat/panelready-qualitative.md`](chat/panelready-qualitative.md), [`chat/panelready-developmental.md`](chat/panelready-developmental.md), [`chat/panelready-feasibility.md`](chat/panelready-feasibility.md), [`chat/panelready-proposal.md`](chat/panelready-proposal.md) or [`chat/panelready-pre-defense.md`](chat/panelready-pre-defense.md), here and in every later chat. Once you know who is on your panel, also attach [`chat/panelready-real-panel.md`](chat/panelready-real-panel.md) in each practice chat, for a group capstone, [`chat/panelready-team.md`](chat/panelready-team.md), and to keep your own answers, [`chat/panelready-answers.md`](chat/panelready-answers.md).
4. Copy the map Gemini gives you into a text file and save it as `thesis-map.md`.
5. To practice, start a new chat, type `@` and pick the skill, attach `thesis-map.md`, and type `spar`.

Without the scripts, Gemini reads your thesis directly, works out readiness by hand, skips the p-value, Slovin, financial and citation checks, and makes no Word copy of the map.

> [!TIP]
> Chat apps cannot save files between chats. PanelReady gives you `thesis-map.md` and `ledger.md` to keep: put the latest copies in the project files, or in ChatGPT and Gemini, attach them in each new chat. Keep your thesis **out** of the project files and the skill. Files there can be read in every chat, and a whole thesis would use up your limit on every message. It only needs to be in the intake chat.

<details>
<summary>Your plan supports uploading skills directly?</summary>

Some ChatGPT and Claude.ai plans accept `SKILL.md` skills. Zip each folder in [`skills/`](skills/) and upload the zips instead of using a Project. Not in Gemini: those folders contain scripts, so Gemini will not use them. Use the Gemini steps above.

</details>

<details>
<summary>Manual install for any agent</summary>

Copy each folder in [`skills/`](skills/) into your agent's skills folder: `.claude/skills/` for Claude Code, `.agents/skills/` for Codex, Cursor, Gemini CLI, Copilot and OpenCode, `.windsurf/skills/` for Windsurf, or `.kiro/skills/` for Kiro. For Claude Code, also copy [`commands/`](commands/) into `.claude/commands/`. Copy whole folders, because each skill carries its own templates and scripts.

</details>

## Commands

| Claude Code | Chat apps | Other agents (ask in plain words) | What it does |
|---|---|---|---|
| `/intake <file>` | `intake` + attach thesis | "PanelReady intake thesis.docx" | Builds the thesis map and ranks likely weak spots |
| `/spar [live\|coach]` | `spar` | "PanelReady mock panel" | Runs a mock defense, one question at a time |
| `/check <q> \| <answer>` | `check <q> \| <answer>` | "PanelReady check my answer" | Grades one answer against your thesis |
| `/slides <deck> [script] [minutes]` | `slides` + attach deck or script and `panelready-slides.md` | "PanelReady check my slides" | Checks every slide against your thesis and lists what the deck leaves out; times your talk slide by slide |
| `/ledger [report]` | `ledger` (`ledger report` + attach `panelready-report.md`, `render.py`) | "PanelReady ledger" | Shows readiness per chapter and what to drill next; `report` makes a Word progress report for your adviser |
| `/team <names>` | `team <names>` + attach `panelready-team.md` | "PanelReady team mode" | Shows who can defend which part of a group capstone |
| `/revisions [comments]` | `revisions` + attach `panelready-revisions.md` | "PanelReady revision matrix" | Turns the panel's comments into a revision matrix and checks your revised thesis against it |

With the Claude Code plugin, commands may show as `/panelready:intake` if another plugin uses the same name. In other agents, you can also call a skill by name: `panelready-intake`, `panelready-spar`, `panelready-check`, `panelready-slides`, `panelready-ledger`, `panelready-team` or `panelready-revisions`.

## How answers are graded

Each claim in your answer gets one verdict:

| Verdict | Meaning |
|---|---|
| ✅ `SUPPORTED` | Matches your thesis, with the locator |
| ⚔️ `CONTRADICTS` | Conflicts with something your thesis says |
| 🔢 `NUMBER-MISMATCH` | A figure differs from the one in your thesis |
| ❓ `UNSUPPORTED` | Your thesis offers no evidence for it |
| 📈 `OVERCLAIM` | Stronger than your evidence or wording allows |
| 🧭 `OUTSIDE-THESIS` | Not in your thesis. Not wrong, but expect "where is that from?" |
| 🙈 `EVASION` | Does not answer what was asked |
| 🧩 `INCOMPLETE` | Answers only some parts of a question with several parts |

Then the whole answer gets a grade:

- 🟢 **SOLID**: everything central is supported, nothing contradicts your thesis or misstates its figures, and every part of the question is actually answered.
- 🟡 **SHAKY**: something central is unsupported, overclaimed or outside the thesis, a part of the question is left out, a wrong number or contradiction slipped in on a side point, or the answer hedges heavily.
- 🔴 **FAILED**: a contradiction, a wrong number, or an evasion on a central point.

In a mock panel, a question and its follow-ups are graded together, as one answer. If you fix a mistake only after a panelist challenges it, the answer is SHAKY at best: the panel still heard it.

## Team mode

Group defenses often fail on one question: the panel asks a member about a part they did not build. `/team` groups your thesis into a handful of topic areas and asks each member to rate how well they can defend each one (2 = alone, 1 = partly, 0 = could not), then flags the gaps:

| Topic area | Ana | Ben | Carla | |
|---|:-:|:-:|:-:|---|
| Ch3 sampling (`M1`) | **2** | 0 | 1 | ⚠️ Single point of failure |
| Ch4 accuracy (`N3`) | **2** | **2** | 1 | ✅ Covered |
| Ch4 baseline (`M4`) | 1 | 1 | 0 | 🚨 Blind spot |

You get a study plan that pairs each gap with a second member and the exact questions to drill. In the mock panel, follow-ups go to someone *other* than the person who built that part, and `/ledger` shows each member's own results next to the team's readiness. Ratings are only estimates, so `/ledger` also checks them against practice: if Ben rated the sampling 2 but failed it, it no longer counts as covered by Ben. In a chat app, add [`chat/panelready-team.md`](chat/panelready-team.md) to your Project (in Gemini, attach it in each chat).

## Slide check

Your presentation is the first thing the panel questions. `/slides deck.pptx` reads every slide, including tables, chart values and speaker notes, and checks each figure and claim against your thesis. *An example from the sample capstone:*

| Slide | Slide says | Verdict | Your thesis says |
|---|---|---|---|
| 3 | "Survey of 120 respondents" | `NUMBER-MISMATCH` | 118 respondents (§3.3, Table 4.1) |
| 4 | "62% faster" | `SUPPORTED` | 47 to 18 minutes is 61.7% faster (Table 4.2) |
| 5 | "proven ... on all campuses" | `CONTRADICTS` | Main campus only (§1.5) |

It also lists what the deck leaves out: objectives you never present, limitations you never mention, and the weak spots a panel will raise anyway. The questions your slides invite are added to your question bank, so `/spar` can ask them, and a chapter is not READY until you have answered its high-severity ones. In a chat app, attach [`chat/panelready-slides.md`](chat/panelready-slides.md) and [`chat/extract.py`](chat/extract.py) with your deck.

### Your talk

The panel hears your talk, not just your slides. Give `/slides` your script (or the speaker notes you will read, or the transcript of a recorded rehearsal, such as a meeting app's `.vtt` file) and your time limit. A bundled script times it slide by slide: from the timestamps in a transcript, or from the word count at 130 words a minute. It also checks what you say against your thesis:

```
Talk: 2,240 words, 17:14. Time estimated from the words at 130 words a minute.
Limit: 15:00, so 2:14 over (15%).

Slide    Words    Time  Share
...
3          610    4:42    27%

Flags:
  OVER LIMIT  2:14 over the 15:00 limit: cut about 290 words, or move them to the Q&A
  LONG SLIDE  slide 3 takes 4:42, 27% of the talk (more than twice the average slide)
```

Then it checks that the talk states each objective with its answer, names your limitations, and gives your contribution in one sentence, and it flags spoken figures that differ from your thesis ("about 120 respondents" when Table 4.1 says 118). Mark where each slide starts with a line such as `[Slide 3]`; a transcript's "next slide, please" works too. In a chat app, attach [`chat/panelready-slides.md`](chat/panelready-slides.md), [`chat/panelready-talk.md`](chat/panelready-talk.md) and [`chat/talk.py`](chat/talk.py) with your script.

## The night before, and your adviser

Every Word copy of the map comes with a **defense card**, `.defense/defense-card.docx`: one page to read the night before. It has your contribution in your thesis's own words, each objective with its answer and page, the numbers to know by heart, and the limitations to name before a panelist raises them. A number that a "Fix before the defense" item touches is marked, so you do not memorize a figure your thesis gets wrong.

Tell PanelReady your defense date, at intake or any time after, and `/ledger` starts with a countdown:

```
Defense: 2026-12-18, in 9 days.
Pace: 3 questions keep a chapter from READY (high severity and not yet solid, or failed). They need at least 6 more solid answers: 1 a day.
```

It also brings back answers you got right more than two weeks ago, marked `review`, so they are fresh on the day. The date goes on the defense card and the progress report too.

Want your own best answers for that night too? Ask PanelReady to keep your answers. Each answer graded SOLID is saved in your own words to `.defense/answers.md`, one per question (the latest wins), and the mock panel never reads it, so practice stays from memory. Nothing in it is written or polished for you. Ask for a Word copy and `.defense/answers.docx` lists them by chapter, marking any answer your thesis changed under since you gave it. In a chat app, add [`chat/panelready-answers.md`](chat/panelready-answers.md) to your Project: PanelReady then gives you each session's answers to paste into your own `answers.md`, which stays out of the Project.

`/ledger report` makes a **progress report** for your adviser, `.defense/progress-report.docx`: how much you have practiced, the days left, readiness per chapter, the errors in the thesis still to fix, and the questions to drill next. In a chat app, attach [`chat/panelready-report.md`](chat/panelready-report.md) and [`chat/render.py`](chat/render.py) and type `ledger report`. A script writes both files, so they use almost none of your usage limit.

## After the defense: the revision matrix

Most schools ask for a revision matrix after a defense: each panel comment, what you changed, and the page. Give `/revisions` the panel's comments (typed, pasted, or a Word or PDF file). It splits them into one row per requested change, ties each to the part of your thesis map it is about (an objective, a method decision, a number), and makes a Word copy, `.defense/revisions.docx`, grouped by panelist, with a signature line for each panel member. After a proposal defense, each comment also becomes a practice question, because the panel will ask how you addressed it.

Revise your thesis, run `/intake` on the new version (it records what changed), then run `/revisions` again. Each comment is marked from your revised text, not from what you say you changed:

| No. | Comment | Action taken | Page |
|---|---|---|---|
| 1 | Justify Slovin's formula and state the confidence level | Added the justification and the 95% confidence level. | §3.3, p. 23 |
| 2 | Answer Objective 4 or drop it | 🔴 **Not yet addressed.** No result on staff workload in Chapters 4 or 5. | |
| 3 | Add unit and integration testing | 🟡 **Partly addressed.** Added unit testing (Table 3.4); integration testing is still missing. | p. 26 |

A comment you kept on purpose can be marked as explained, with your reason. Once nothing is left open, the Word copy is ready to submit. In a chat app, attach [`chat/panelready-revisions.md`](chat/panelready-revisions.md) and [`chat/render.py`](chat/render.py) in that chat.

If you practiced with PanelReady, `/revisions` also compares the panel's comments with your practice, so you can see whether it prepared you for the panel you got:

```
Panel comments and your practice (defense 2026-12-18):
  6 of 9 comments on thesis map items were practiced before the defense; 8 of 9 were in the question bank or the map's weak spots.
  Practiced:              PC1, PC2, PC4, PC5, PC7, PC9
  Flagged, not practiced: PC3 (M4), PC8 (L2)
  Not anticipated:        PC6 (M3)
  Not on the thesis map:  PC10, PC11
```

## Help test PanelReady

We are looking for students preparing a thesis or capstone defense to try PanelReady on their own thesis and tell us how it went. It takes 1 to 2 hours over a few days, plus a 10-minute feedback form.

**You need** your thesis as a Word file or PDF (a draft is fine), a Claude.ai, ChatGPT or Gemini account (free plans work), and a computer for setup. Set it up as in [ChatGPT, Gemini or Claude.ai](#chatgpt-gemini-or-claudeai). Before you upload your thesis, take out your respondents' names and raw data (see "Is my school OK with this, and what about my respondents' data?" in the [FAQ](#faq)).

Then try these steps over a few days. Start a new chat in the project for every step after the first: smaller chats make your limit last longer.

1. **Read your thesis:** `intake`, with your thesis and `panelready-intake.md` attached (plus the scripts, as in the setup).
   - Do the objectives in the summary match your thesis?
   - Check 3 items in the map against your thesis. Are their page numbers right?
   - Does the map say anything that is **not** in your thesis? This matters most.
   - Are the "Fix before the defense" items real errors?
2. **Open the Word copy**, `thesis-map.docx`, on your computer and on your phone. Does it open, and is it easy to read?
3. **Mock defense:** `spar 6` for a 6-question session (plain `spar` asks 12). Answer as you would in the real defense.
   - Do the questions sound like your panel? Is the feedback at the end fair?
   - Afterwards, download `ledger.md` and put it in the project files, replacing any older copy.
4. **Check one answer:** `check <question> | <your answer>`, with a question you are worried about. Is the grade fair, and does it point to the right place in your thesis?
5. **See your progress:** `ledger`. Does the readiness for each chapter make sense to you?
6. Optional, **slides:** `slides`, with your deck, `panelready-slides.md` and `extract.py` attached. Did it catch real mistakes? To time your talk, attach your script with `panelready-talk.md` and `talk.py`, and give your time limit.
7. Optional, **group capstones:** `team` with your members' names. Did it find the topics only one member can defend?
8. Optional, **after a defense:** `revisions` with the panel's comments and `panelready-revisions.md` attached. Is each comment tied to the right part of your thesis? Put its line "N of M comments on thesis map items were practiced" in the feedback form: it tells us whether PanelReady prepares students for what real panels ask.

In Gemini, start every chat by typing `@` and picking the skill, attach `thesis-map.md` and `ledger.md` instead of keeping them in project files, and skip step 2 (Gemini makes no Word copy).

In Claude Code, type the commands with a slash (`/intake thesis.docx`, `/spar 6`) and run `/clear` instead of starting a new chat.

If something goes wrong, note the step: that is useful feedback too.

| What happens | What to do |
|---|---|
| You hit your usage limit | Continue in the same chat once the limit resets. The app says when. |
| The intake chat grows too long to go on | For a long thesis, intake gives you an unfinished `thesis-map.md` halfway. Start a new chat, attach it with your thesis and the intake files, and type `intake`: it carries on from where it stopped. |
| It cannot read your thesis | Try the other format: Word instead of PDF, or PDF instead of Word. A scanned PDF reads poorly. |
| You get no Word copy of the map | Some apps cannot run the script that makes it, and Gemini never can. The map is still in `thesis-map.md`. |
| Gemini says skills with scripts cannot run | Remove the `.py` files from the skill. It only needs `panelready.md`. |
| ChatGPT has no file upload in the project | Attach `panelready.md` and `readiness.py` in each new chat, as in the ChatGPT steps. The project box holds only the short instructions. |
| ChatGPT Free says the project is full | Free projects hold 5 files. If you can add files to a project, keep only what it needs, and remove your thesis. |
| It answers like a normal chatbot, not a panel | Check that you are chatting inside the project, and that `panelready.md` is attached to the chat (or in the project files, in Claude.ai). In Gemini, type `@` and pick the skill before your message. |

Your thesis goes only to the AI app you use, never to us (see "Where is my thesis stored?" in the [FAQ](#faq)). When you are done, fill in the **[feedback form](https://forms.gle/FG4Lu8vwBmKmRojj7)**. Describe problems in your own words rather than pasting text from your thesis.

## FAQ

<details>
<summary><b>Will it write my answers for me?</b></summary>

No. It tells you what to fix, not what to say, because the answer has to be yours on defense day. If you ask for a model answer, it builds one only from your thesis and cites where each part comes from.

</details>

<details>
<summary><b>What file types can I use?</b></summary>

For the thesis: `.docx`, `.pdf`, `.md`, `.txt`, or pasted text. Word and PDF files are converted with a bundled script that keeps heading numbers, captions, tables, footnotes and the printed page numbers (so locators read "p. 34", the number the panel sees). Long theses are split by chapter and read one chapter at a time; a 180-page thesis with a code appendix works. PDFs need the free `pypdf` package (`pip install pypdf`), and PanelReady asks before installing it. Scanned PDFs without a text layer cannot be converted. For slides: `.pptx` or `.pdf` (export Google Slides to either). Old `.doc` and `.ppt` files need to be saved in the newer format first.

</details>

<details>
<summary><b>Can I answer in Filipino or Taglish?</b></summary>

Yes. Answers are graded on what they say, not the language they are said in, so a correct answer in Taglish is as solid as one in English, and "isang daan at labing-walo" counts as 118. The panel asks in your thesis's language; ask it to switch to Filipino if you like. If your defense must be in English and you want help with yours, ask for it: you get it in the debrief, apart from the grades.

</details>

<details>
<summary><b>Undergraduate, master's or PhD?</b></summary>

All three. The panel adjusts its level, which it reads from your thesis or you set when you start.

</details>

<details>
<summary><b>Does it work for a proposal defense?</b></summary>

Yes. If your thesis has no results yet (usually Chapters 1 to 3), intake maps it as a proposal. Instead of marking every objective unanswered, it traces each one to the method, instrument and analysis that will answer it, and flags the ones your methodology has no plan for. It also maps your timeline, budget and resources, and the permissions you still need. The panel then asks whether your plan can answer your objectives, whether you can finish on time, and why the study matters. In a chat app, add [`chat/panelready-proposal.md`](chat/panelready-proposal.md) to the project files while you prepare.

When the study is done, run intake again with the final thesis. The map switches to the final defense: each objective is traced to your results, and the questions about the plan alone are retired.

</details>

<details>
<summary><b>Does it work for a pre-defense (pre-oral or pre-final)?</b></summary>

Yes. If some of your results are in and others are still to come (say, the system is built but users have not evaluated it yet), tell intake your next defense is the pre-defense. Each objective is traced to its results where they are in, and to the plan where they are not. Intake also maps what changed since your approved proposal (a smaller sample, another instrument) and whether the thesis says why, the work still to do before the final defense, and any conclusion your thesis draws before its results are in. The panel then asks what your results so far show, why the plan changed, and whether the rest fits before the final defense. In a chat app, add [`chat/panelready-pre-defense.md`](chat/panelready-pre-defense.md) to the project files while you prepare.

If you mapped your proposal with PanelReady, run intake on the pre-defense manuscript: the map is updated, not rebuilt, so your practice history carries over, and every method decision done differently from the plan is flagged. Record the proposal panel's comments with `/revisions` too, because the pre-defense panel will ask how you addressed each one.

</details>

<details>
<summary><b>Does it work for qualitative studies, system development projects, feasibility studies, or outside IT?</b></summary>

Yes. The map's objectives, claims, numbers, method decisions and limitations fit any discipline, and intake notes whether your study is quantitative, qualitative, mixed methods, developmental or a feasibility study. In a qualitative study, each theme is mapped with the participants it draws on, and the Methodologist asks how you chose participants, when you stopped collecting data, how codes became themes, how you established trustworthiness, and where you stand as researcher. If people took part in your study, intake also checks that your thesis says how you handled ethics review, consent and data privacy, and ranks any gap by risk: high for patients, minors or sensitive topics, low for an anonymous survey rating a system.

If you built a system, intake maps your development model and why you chose it, where your requirements came from, your unit, integration and acceptance testing, your evaluation instrument (ISO 25010, SUS or TAM) and who rated the system, how it protects the data it keeps, and how it will be deployed and maintained. What your thesis leaves out becomes a weak spot, and the panel asks about all of it.

In a feasibility study, intake maps your market, technical, management, financial and socio-economic studies: how you measured and projected demand, the market share you assume, your price, location and permits, your capital and its sources, every assumption behind your projections, and your discount rate. A script recomputes your NPV, IRR, payback period, ROI and break-even point from your own cash flows and costs, and names common slips, such as an NPV whose first year was discounted too, which is what Excel's NPV function does when the investment is in its range. The panel then asks why that discount rate, where your market share comes from, and what happens if sales fall 20%. In a chat app, add [`chat/panelready-feasibility.md`](chat/panelready-feasibility.md) to the project files.

</details>

<details>
<summary><b>Can I use it on a free plan?</b></summary>

PanelReady itself is free, and so are npm and Python. What you need is an AI tool, and free plans differ. As of December 2026 (plans change, so check the provider's pricing page):

| Where | On a free plan |
|---|---|
| **Claude.ai** | Works. Free includes Projects, Skills and in-chat code execution, so the scripts run too. Your best free option. |
| **Gemini** (a skill) | Works, without the scripts: no Word copy of the map, and readiness is worked out by hand. Gems were replaced by skills in November 2026. |
| **ChatGPT** (a Project) | Works. Some free accounts cannot add files to a Project, so attach the files in each chat instead (see the ChatGPT steps). |
| **Antigravity** (Google's free coding agent) | Works: `npx skills add Jzrmanzano/panelready -a antigravity`. |
| **Claude Code** | Needs a paid Claude plan or an API key. |
| **Cursor, Copilot, Codex** | Some offer small free tiers; check each plan. |

**Usage limits:** free plans cap how much you can do in a few hours. Reading a long thesis takes a good share of that, so intake may need two sittings. In a chat app, continue in the same chat once the limit resets. For a long thesis, intake also gives you an unfinished `thesis-map.md` halfway through: if the chat grows too long to go on, attach it in a new chat with your thesis and the intake files, and type `intake` to carry on. In a coding agent, intake saves the map after every chapter and marks it as in progress, so run `/intake` again later and it carries on from the next chapter.

To make your limit last:
- **Practice in a new chat** after intake (`/clear` in Claude Code), so the thesis you just read is not carried along with every question.
- **Keep your thesis out of a chat app's project files.** Attach it only in the intake chat. The map replaces it for practice.
- The Word copy of the map is made by a script, so it costs nothing extra.

</details>

<details>
<summary><b>Do I need Python?</b></summary>

It helps, but PanelReady works without it. Python 3 runs six small bundled scripts: one converts Word and PDF files so locators keep their heading and page numbers, one computes exact `/ledger` readiness, one makes the Word copies of the map and the revision matrix, one recomputes the p-value of every t, F, r, chi-square and z result your thesis reports, your Slovin sample size, and a feasibility study's NPV, IRR, payback period, ROI and break-even point, one checks your citations against your reference list and how recent your sources are, and one times your talk slide by slide. Without Python, the AI reads your files directly, applies the readiness rules by hand, skips the Word copy and those checks, and tells you it did. PDFs also need the free `pypdf` package. Run `npx panelready doctor` to see what you have. ChatGPT and Claude.ai can run the scripts with their built-in Python tools. Gemini cannot, and it will not use a skill that contains them, so leave them out there.

</details>

<details>
<summary><b>Where is my thesis stored?</b></summary>

In coding agents, your thesis map and ledger are saved in a `.defense/` folder in your project. Add `.defense/` to `.gitignore` if the repo is public. In chat apps, you keep the files yourself. Either way, your AI tool's provider processes the text as in any chat, so check its data settings.

</details>

<details>
<summary><b>Is my school OK with this, and what about my respondents' data?</b></summary>

**Your school's rules.** Some schools and advisers limit how students may use AI in thesis work. PanelReady does not write your thesis or your answers: it asks you questions about what you already wrote and checks your answers against it. Still, read your school's AI policy, or ask your adviser, before you start. The progress report (`/ledger report`) is an easy way to show your adviser how you practice.

**Your respondents' data.** Your thesis may hold personal data about the people in your study: names in interview transcripts, signed consent forms, raw survey responses, student or patient records, photos. In the Philippines, the Data Privacy Act of 2012 (RA 10173) protects that data, and other countries have similar laws. Your ethics clearance or consent form may also limit who can see it. PanelReady does not need any of it: it maps your chapters, your instrument and your summary tables. Upload a copy of your thesis file instead, and in that copy:
- Remove the appendices that hold raw data, transcripts, consent forms, signed letters or screenshots of real records. Keep the questionnaire or interview guide: the panel asks about your instrument.
- Replace any participant's name left in the chapters with a code, such as the one your thesis already uses (P1, Respondent 3).

Leave personal data out of the feedback form too.

Your AI provider still processes what you upload, as in any chat. Most apps let you stop your chats from being used to train their models: look in the app's privacy or data settings.

</details>

<details>
<summary><b>I revised my thesis. Do I start over?</b></summary>

No. Run `/intake` again with the new file (in a chat app, attach it with [`chat/panelready-intake.md`](chat/panelready-intake.md) and [`chat/panelready-update.md`](chat/panelready-update.md)). PanelReady updates the map without renumbering anything, keeps your history, and marks every practiced question whose facts changed as **stale**. A stale question has to be answered SOLID twice again before its chapter counts as ready. If you revised it to answer a defense panel's comments, run `/revisions` next: it checks which of those comments the new version addresses.

</details>

<details>
<summary><b>The AI graded me wrong. What now?</b></summary>

Run `/check` again. The ledger is append-only and keeps both attempts. Graders can misjudge, and a check is only as good as the thesis map, so review the map after `/intake`.

</details>

<details>
<summary><b>Can it predict my real defense questions?</b></summary>

No. It is practice, not a prediction. It judges against your thesis text, not against the world, and your adviser's guidance always comes first.

</details>

## Contributing

`skills/` is the single source for every platform. After editing a `SKILL.md` or template:

```
npm run build    # regenerate chat/ and copy shared scripts into each skill
npm test         # skills, manifests, installer, readiness and extract scripts
```

Keep the shared core small. In a chat app, `panelready.md` is read with every message, so each line in it costs every student on every message. Instructions only some students need, such as a study approach (qualitative, developmental, feasibility), a proposal defense or pre-defense, a known panel, the talk check, a revised thesis or the progress report, go in a part: `skills/<skill>/parts/<name>.md`. The skill's `SKILL.md` says when to read it, and the chat bundle ships it as its own file, `chat/panelready-<name>.md`, which students add only when they need it. A new part also needs an entry in `PARTS` in [`cli/panelready.js`](cli/panelready.js). For the same reason, a skill a student needs in one chat only (intake, revisions, slides), or only some students need (team mode), ships as its own file, such as `chat/panelready-intake.md`, attached only in that chat: see `SEPARATE_SKILLS` in the same file.

`npm test` fails if `chat/` or a shared script copy is out of date. Every push and pull request runs the tests on Linux and Windows (Node 18 and 24) and validates the Claude Code plugin ([`ci.yml`](.github/workflows/ci.yml)).

To check that grading is still right after you change a skill, run the [evals](evals/README.md). They grade sample answers about a fictional capstone and check the verdicts, the ledger and revision handling.

### Branches

| Branch | What goes there |
|---|---|
| `main` | Released code only. Changes arrive through a pull request from `dev`. Release tags are made here. |
| `dev` | Everything else: skill changes, fixes, docs, CI and version bumps. Commit and push here. |

Keep one pull request open from `dev` to `main` and merge it with **Create a merge commit** (not squash) whenever a batch is ready; `dev` carries on afterwards, so there is no new branch per change. Start each commit message with its kind: `skills:`, `fix:`, `docs:`, `ci:`, `test:` or `release:`.

### Releasing

```
# on dev
npm version minor --no-git-tag-version     # or patch / major: also updates the plugin manifests
git commit -am "release: 0.5.0"
git push
# merge the dev -> main pull request, then on main
git pull
git tag v0.5.0
git push origin v0.5.0
```

The tag starts [`release.yml`](.github/workflows/release.yml). It refuses tags that are not on `main`, checks that the tag matches the version, runs the tests, publishes to npm with trusted publishing (no npm token is stored in GitHub), and creates a GitHub release.

<details>
<summary>One-time npm setup</summary>

1. Publish the first version by hand: `npm login`, then `npm publish --access public`.
2. On npmjs.com, open the package's **Settings → Trusted publishing**, choose **GitHub Actions**, and enter owner `Jzrmanzano`, repository `panelready` and workflow `release.yml`.
3. Cut the next release soon after: npm confirms a new trusted publisher with its first publish (its docs mention a 2-day window).

</details>

## License

MIT. See [`LICENSE`](LICENSE).

<div align="center">
<br/>
<b>Good luck on your defense. 🎓</b>
</div>
