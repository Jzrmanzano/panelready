---
name: panelready-team
description: PanelReady thesis defense prep for group capstones. Use this whenever a team or group is preparing a capstone or thesis defense together, or the user runs /team. Maps who built and can explain each part of the thesis, finds topics that only one member can defend, and points panel questions at the right member.
---

# PanelReady: Team Defense

Group defenses often fail on one question: the panel asks a member about a part they did not build. This skill finds those gaps before the panel does.

## Inputs
- `.defense/thesis-map.md`
- Team member names and which parts each one built or wrote.

## Procedure
1. Ask for the members and their parts. Map each chapter, claim (`C`), method decision (`M`) and number (`N`) to an **owner**.
2. For each member and each section, ask for a self-rating of how well they can explain it:
   `2` = could defend it alone, `1` = partly, `0` = could not.
3. Write `.defense/team.md` (in a chat app with no project folder, give it to the user as a downloadable `team.md` to keep):
   - **Ownership matrix**: section x member, with owner and ratings.
   - **Single points of failure**: sections where only one member rates `2`. If that member is absent or blanks, nobody can cover.
   - **Blind spots**: sections where nobody rates `2`.
4. Propose a **study plan**: for each single point of failure and blind spot, name **one** member who should learn it (not "Ana or Ben": pick the one with the higher rating, and on a tie the one with fewer other sections to learn), who teaches them (the member who rates `2`; a blind spot has none, so they learn it from the thesis text and check it with the adviser), and which questions (by map ID) they should drill.

## In a mock panel
In team mode, `panelready-spar` should:
- Ask "who built this part?" style questions, then redirect the follow-up to a **different** member than the owner.
- Ask each member the questions from sections they rated `0` or `1`.
- Log each answer with the member's name in the ledger's `Member` column, so the readiness script shows each member's own results (**By member**) next to the team's readiness per chapter.

## Rules
- Ratings are self-reported. Say so when presenting the matrix.
- Do not rank or judge members. The goal is coverage.
