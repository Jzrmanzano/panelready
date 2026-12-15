# PanelReady part: your real panel, once you know its members

<!-- Generated from skills/*/parts/real-panel.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/real-panel.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: add it to the Project files only once you know your panel (in Gemini, attach it in each chat).

---

## panelready-spar

Read this when the ledger's `Panel:` line names the real panel members.

Cast each member as the persona closest to their role and field: the real chair as the Chair, a statistician or research methods teacher as the Methodologist, a specialist in the thesis's subject as the Domain expert, someone from industry as the Practitioner. Put their name after the persona in the question heading:

```
**Methodologist** (Dr. Santos) · `M4` `N5` · high severity
```

- Keep the order in **Choosing questions**, but within it prefer questions in the members' fields.
- Bring in early what a member is known to ask about, grounded in a map ID like every question.
- A persona no member matches still asks, but less often. Two members in one field share that persona's questions.
- Ask as the persona. Do not invent views or past remarks for a real member beyond what the student told you.
