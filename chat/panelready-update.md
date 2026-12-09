# PanelReady part: a revised thesis (intake update mode)

<!-- Generated from skills/*/parts/update.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/update.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: attach it, with `panelready-intake.md`, only in the chat where intake updates the map for a revised thesis.

---

## panelready-intake

Read this when a finished thesis map exists (its `Read:` line does not start with `in progress`) and the student brings a revised thesis. Never rebuild the map from scratch: the question history in the ledger points at its IDs.

### Steps
1. Read the revised thesis in full, then compare it with the existing map item by item. Add anything the map lacks because an older version of PanelReady made it: the `Approach` and `Stage` lines in Meta, and the Related studies and Research gap and contribution blocks.
2. Keep the ID of every item that did not change. Update changed items in place. Give new items the next free number in their block. Never reuse or renumber an ID. For a removed item, keep its row and start its text with `[REMOVED vN]`.
3. Trace the objectives again, because changed results can change their status.
4. Raise `Version` in Meta (`v1` to `v2`, and so on) and add a row to `## Revisions` listing the changed, new and removed IDs.
5. Update the ledger (see `panelready-ledger`). For every question in its Questions table whose Map IDs include a changed or removed item, append one row to the Attempts table:
   - Grade `RESET` if at least one of its map items still exists. Earlier attempts stop counting, so the question must be drilled again.
   - Grade `RETIRED` if all of its map items were removed. The question stops counting toward readiness.
   - Session: the new map version (e.g. `map-v2`). Topic: a short reason (e.g. `N4 changed 18 -> 21 min`).
6. Redo **Fix before the defense** and the **Exposure list** (see SKILL.md), and update **At a glance**.
7. **Register the weak spots** that are new (see SKILL.md), and update the `Chapters:` line if the chapters changed. For a registered question that was never asked and whose weak spot is gone from both lists (the revision fixed it), append a `RETIRED` row with the new map version as Session (e.g. `map-v2`) and Topic `no longer a weak spot`.
8. Make the Word copy as set out in **Presenting the map** in SKILL.md, and reply as below.

### From proposal to final thesis
If the map's Stage is `proposal` and the revised thesis has results, the study is done:
- Set Stage to `final`. Rename the Objectives columns back to `Answered by` and `Where answered`, and trace every objective to its results as SKILL.md says.
- A method decision carried out as planned is unchanged, even though the tense changed ("will be surveyed" to "were surveyed"). One done differently (another sample size, instrument or test) changed.
- A Plan item (`P`) that the final thesis no longer states is removed, as in step 2, so the questions about it are retired in step 5.
- Add the new chapters to the ledger's `Chapters:` line.

If the revised thesis is still a proposal, read `parts/proposal.md` and trace the objectives to the plan again.

### Reply
Open with "**Your map is updated to v2.**" (and, from a proposal, say that the map is now for the final defense), then three short lists: what changed in the thesis (with pages), which practice questions were reset, retired or added, and any objective or Fix item whose status changed. End with the new top 5 weak spots. If `.defense/revisions.md` holds panel comments (a revision matrix), add one line: the next step is `/revisions` (in a chat app, `revisions` with `panelready-revisions.md` attached, in this chat), which checks which comments this version addresses.
