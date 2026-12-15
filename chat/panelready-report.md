# PanelReady part: the progress report for your adviser and the defense card (Word files)

<!-- Generated from skills/*/parts/report.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/report.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: attach it, with `render.py`, only in the chat where you make the report or the card.

---

## panelready-ledger

Read this when the user wants a progress report or an update for their adviser (or coach, instructor or groupmates), a Word copy of their readiness, their defense card, or their saved answers in Word.

### Progress report
1. Run readiness first, as SKILL.md says under **Running**, and act on its warnings, so the report counts every weak spot.
2. Make the report with the script bundled in this skill's folder:
   ```
   python3 <this skill's folder>/scripts/render.py .defense/ledger.md
   ```
   It writes `.defense/progress-report.docx`, one or two pages for the adviser: the practice so far, the days left and the pace (if the ledger has a defense date), readiness per chapter, the Fix items still open in the thesis map (with how each was practiced) and the questions to drill next, most urgent first. It takes the Fix items from `thesis-map.md` next to the ledger; name another map with `--map`. The script counts readiness with `readiness.py`, which must be in the same folder (it is in this skill's). The script writes the file, so it costs no tokens: never write the report yourself.
3. Reply in two or three lines: where the file is, how many chapters are ready, and how many Fix items are still open. Do not repeat the report's tables.

If Python is not available, say so, and give the readiness results in the chat instead.

### Defense card
Every Word copy of the thesis map comes with `.defense/defense-card.docx`: one page for the night before, with the defense date at the top (from the ledger next to the map), the contribution, each objective with its answer and page, the numbers to know by heart (a number a Fix item touches is marked) and the limitations to name first. If the user asks for it and it is missing, or the map changed since it was made, run the same script on the map, which writes both files:
```
python3 <this skill's folder>/scripts/render.py .defense/thesis-map.md
```

### Their own answers
If the student keeps their answers (`.defense/answers.md`, see `panelready-check`), the same script turns them into `.defense/answers.docx`, the latest SOLID answer to each question in their own words, by chapter, to read the night before:
```
python3 <this skill's folder>/scripts/render.py .defense/answers.md
```
It reads the ledger next to the file and marks any answer the thesis changed under after it was given. Do not read `answers.md` yourself or retell the answers: the Word copy is for the student.

### In a chat app
Run the attached `render.py` on the uploaded `ledger.md` (with `--map thesis-map.md`), on `thesis-map.md` for the card, or on `answers.md` (with `ledger.md` beside it), and give the user the file it writes to download. If it says `readiness.py` is missing, ask the user to attach `readiness.py` in this chat as well. Without a Python tool, say that the Word files need one.
