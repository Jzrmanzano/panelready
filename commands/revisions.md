---
description: Turn the panel's comments into a revision matrix and check your revised thesis against it
argument-hint: [panel comments, or a file with them]
disable-model-invocation: true
---

First load the `panelready-revisions` skill with the Skill tool, then follow it. Input from the user: $ARGUMENTS

Requires `.defense/thesis-map.md`; if it is missing, run `panelready-intake` first. With new comments, record them in `.defense/revisions.md`. If the matrix exists and the thesis was revised, check which comments the revised thesis addresses (after intake has updated the map). Make the Word copy, `.defense/revisions.docx`.
