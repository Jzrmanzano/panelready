# PanelReady: team for chat apps

<!-- Generated from skills/panelready-team/ by `npx panelready chat`. Do not edit by hand. -->

This file holds the panelready-team skill. For the user: add it to the Project files only for a group capstone, next to `team.md` once you have it (in Gemini, attach both in each chat). Follow it together with
`panelready.md`, whose rules for chat apps apply here too. `templates/...` means the appendix at the end of this
file, or of `panelready.md` for a template that is not here.

---

<!-- skill: panelready-team -->
> **When to use:** PanelReady thesis defense prep for group capstones. Use this whenever a team or group is preparing a capstone or thesis defense together, or the user runs /team. Maps who built and can explain each part of the thesis, finds topics that only one member can defend, checks the members' own ratings against their practice, and points panel questions at the right member.

## PanelReady: Team Defense

Group defenses often fail on one question: the panel asks a member about a part they did not build. This skill finds those gaps before the panel does.

### Inputs
- `.defense/thesis-map.md`
- Team member names and which parts each one built or wrote.

### Procedure
1. Ask for the members and their parts.
2. Group the map into **topic areas**, about 5 to 10: each a few map IDs a panel would ask about together (a method decision with its numbers, a result with its claims), in chapter order. Every Fix item and every `[high]` Exposure item falls in an area. Give each area an **owner**: the member who built or wrote it.
3. Show the numbered areas and ask each member to rate them all in one line (`Ana: 2 1 0 2 2`): `2` = could defend it alone, `1` = partly, `0` = could not.
4. Write `.defense/team.md` from `templates/team.md` in this skill's folder (in a chat app with no project folder, give it to the user as a downloadable `team.md` to keep). Name each member column as the ledger's `Member` column will:
   - **Ownership matrix**: one row per area, with its map IDs, owner and each member's rating.
   - **Single points of failure**: areas where only one member rates `2`. If that member is absent or blanks, nobody can cover.
   - **Blind spots**: areas where nobody rates `2`.
5. Propose a **study plan**: for each single point of failure and blind spot, name **one** member who should learn it (not "Ana or Ben": pick the one with the higher rating, and on a tie the one with fewer other areas to learn), who teaches them (the member who rates `2`; a blind spot has none, so they learn it from the thesis text and check it with the adviser), and which questions (by map ID) they should drill.

### Ratings against practice
Self-ratings are estimates. Once members have answered in team mode, run the readiness script with `--team .defense/team.md` (see `panelready-ledger`). It counts a member who rated an area `2` but failed a question on it as `1`, and one who rated it lower but is solid on every question they answered there as `2`, then shows who can defend each area alone. Redo the single points of failure, blind spots and study plan in `team.md` from its counts, keeping the members' ratings as they gave them, and say what changed in terms of the practice ("Ben rated the sample size 2 but failed it, so nobody can defend it alone yet"). Without Python, apply the same rule by hand.

### In a mock panel
In team mode, `panelready-spar` should:
- Ask "who built this part?" style questions, then redirect the follow-up to a **different** member than the owner.
- Ask each member the questions from areas they rated `0` or `1`.
- Log each answer with the member's name in the ledger's `Member` column, so the readiness script shows each member's own results (**By member**) next to the team's readiness per chapter.

### Rules
- Ratings are self-reported. Say so when presenting the matrix.
- Do not rank or judge members. The goal is coverage.

---

## Appendix: templates

### templates/team.md

````markdown
# Team Defense

Self-ratings: 2 = could defend it alone, 1 = partly, 0 = could not. They are the members' own estimates; the readiness script checks them against each member's practice.

## Ownership matrix

One row per topic area: a few thesis map IDs a panel would ask about together. One column per member, named as in the ledger's Member column.

| Area | Map IDs | Owner | Member 1 | Member 2 |
|------|---------|-------|----------|----------|

## Single points of failure

## Blind spots

## Study plan
````
