# Answer check: keeping the student's own answers

Read this when the student keeps their answers for the night before: `.defense/answers.md` exists, `panelready-answers.md` is in a chat app's Project, or they ask to keep them.

After you log an attempt graded `SOLID`, append the answer at the end of `.defense/answers.md`. Never edit or remove what is already there, and do not use it for anything else. If the file is missing, start it with the title `# Your Answers` and the line "Your own words from answers graded SOLID, the latest for each question. PanelReady does not write or polish them, and the mock panel never reads this file."

Add one section, headed by the QID, with these lines in this order:
```
## Q-C3-sample-size
- Chapter: Ch3
- Severity: high
- Question: How many respondents did you have, and how did you arrive at that number?
- Session: 2026-12-10-a
- Answer: We used Slovin's formula with a 5% margin of error on our 168 second-year IT students...
```
- **Answer**: the student's own words, as they gave them: their language, their phrasing, and any slip that did not change the grade. Do not correct, shorten or improve it, and never save a model answer you wrote. After a mock panel question with follow-ups, save the answers to the question and its follow-ups, in order. A blank line starts a new paragraph.
- Save nothing for a `SHAKY` or `FAILED` answer. An earlier section for the same question stays in the file: the Word copy shows only the latest one.

The Word copy, `.defense/answers.docx`, is made by `render.py` in `panelready-ledger` (see its progress report part). It sorts the answers by chapter and marks any answer the thesis changed under after it was given.

In a chat app, do not ask for the student's `answers.md`. At the end of a session with SOLID answers, give this session's sections in one code block (or a download named `answers.md` if they have none yet), and tell them to paste the sections at the end of their `answers.md` and keep it with their files, not in the Project: nothing reads it during practice.
