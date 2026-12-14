# PanelReady part: the spoken presentation (a script or rehearsal transcript, and the time limit)

<!-- Generated from skills/*/parts/talk.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/talk.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: attach it, with `talk.py`, only in the chat where you check your talk.

---

## panelready-slides

Read this when the user gives the talk itself (a script, the speaker notes they will read, or a transcript of a rehearsal) or asks whether their talk fits the time. Follow it along with SKILL.md. With a talk and no deck, skip SKILL.md's steps about the slides.

### Pace
1. Get the talk as text. Convert a `.docx` or `.pptx` with `scripts/extract.py`, as SKILL.md does for a deck, to `.defense/talk.md`: from a deck, the speaker notes are the talk. A meeting app's `.vtt` or `.srt` transcript, or a `.txt` or `.md` file, needs no converting.
2. Ask for the time limit if the user has not given it. If they timed a read-through of this script, ask how long it took.
3. Run the script bundled in this skill's folder:
   ```
   python3 <this skill's folder>/scripts/talk.py .defense/talk.md --limit 15
   ```
   Add `--took 17:30` when they timed a read-through. The script counts the words on each slide and gives each slide's time: from the timestamps in a transcript, otherwise from the words, at 130 words a minute or at the read-through's pace. It flags `OVER LIMIT`, `NEAR LIMIT`, `SHORT`, `LONG SLIDE`, `NO WORDS` and, in a transcript, `FAST`. It finds slides by markers such as `Slide 3`, `[Slide 3]` or a "next slide" cue. If it finds none, ask the student to put `[Slide N]` where each slide starts, or go on with the total only. Without Python, count the words by hand, estimate at 130 a minute, and say so.
4. Add up the time by part of the talk, using the deck's slide titles or what each part covers: introduction and objectives, related studies, method, results, conclusion. Flag a final-defense or pre-defense talk that spends more time on the background and related studies than on the results, or a proposal talk that gives the method less time than the background.

### What the talk says
Split the talk into assertions and label each one against the map, as SKILL.md does for a slide. Spoken figures count: "about 120 respondents" against the thesis's 118 is `NUMBER-MISMATCH`; rounding as in SKILL.md is fine. Then check that the talk:
- **States each objective with its answer** (for one with no results yet, with how it will be answered). Flag each objective it never mentions, and each it presents as answered while the map marks it `PARTIAL` or `NOT ANSWERED`.
- **Names the limitations**, at least the ones a result depends on (`L`). Flag a talk that names none: panels trust students who say them first.
- **Gives the contribution in one sentence**: what the study adds, matching a `G` item of kind `contribution`. Flag a talk that never says it in one sentence, or says more than the map's G item does (`OVERCLAIM`, e.g. "the first in the country" for "the first in the region").

### Report
Write `.defense/talk-check.md`, then show it:
- **Timing**: the total against the limit, the script's flags, the longest slides, the time by part of the talk, and what to cut or move first (name the slide).
- **What the talk leaves out**: the objectives, limitations and one-sentence contribution from the checks above.
- **Flagged assertions**: Talk says | Label | Thesis says, with the slide where it is said.

Register the questions the talk invites in the ledger, as SKILL.md's step 4 does for slides (up to five for slides and talk together). Do not rewrite the talk: say what to cut, where the time should go, and what is missing.
