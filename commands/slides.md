---
description: Check your defense slides, and your talk, against your own thesis
argument-hint: <path to .pptx or .pdf> [script or transcript of the talk] [time limit in minutes]
disable-model-invocation: true
---

First load the `panelready-slides` skill with the Skill tool, then follow it on this input: $ARGUMENTS

If no deck or talk is given, ask for the .pptx or PDF file, or the script or transcript of the talk. Requires `.defense/thesis-map.md`; if it is missing, run `panelready-intake` first. Save the report to `.defense/slides-check.md`, and the talk's to `.defense/talk-check.md`.
