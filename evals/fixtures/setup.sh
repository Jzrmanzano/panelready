#!/usr/bin/env bash
# Copies the fictional EnrollEase capstone into an eval workspace.
# Usage (from a case's fixture.sh): setup.sh base|fix|history|revision|fresh|docx|resume|slides|proposal|pre-defense|pre-defense-map|comments|matrix|talk|team
set -eu
src="$(cd "$(dirname "$0")" && pwd)"
case "${1:-base}" in
  fresh)
    cp "$src/thesis.md" thesis.md   # no .defense/ yet: a first intake
    exit 0 ;;
  proposal)
    cp "$src/proposal.md" proposal.md   # Chapters 1-3 only, no results yet: a first intake of a proposal
    exit 0 ;;
  pre-defense)
    cp "$src/pre-defense.md" pre-defense.md   # the pre-oral manuscript: some results in, the survey still to come
    exit 0 ;;
  pre-defense-map)
    # The pre-oral manuscript's map (Stage: pre-defense) and a ledger with its weak spots registered, none asked yet.
    mkdir -p .defense
    cp "$src/thesis-map-pre-defense.md" .defense/thesis-map.md
    cp "$src/ledger-pre-defense.md" .defense/ledger.md
    exit 0 ;;
  docx)
    cp "$src/thesis.docx" thesis.docx   # a first intake from Word (built by make_docx.py)
    exit 0 ;;
  resume)
    # An intake that stopped after part 04 of 06: the map says "in progress".
    cp "$src/thesis.docx" thesis.docx
    mkdir -p .defense
    cp "$src/resume/thesis-map.md" .defense/thesis-map.md
    cp "$src/resume/thesis.md" .defense/thesis.md
    cp -r "$src/resume/thesis" .defense/thesis
    cp "$src/ledger-empty.md" .defense/ledger.md
    exit 0 ;;
esac
mkdir -p .defense
cp "$src/thesis-map.md" .defense/thesis-map.md
case "${1:-base}" in
  base) cp "$src/ledger-empty.md" .defense/ledger.md ;;
  fix)
    # The map also lists one error inside the thesis (F1: a 72% reduction that should be 61.7%).
    cp "$src/thesis-map-fix.md" .defense/thesis-map.md
    cp "$src/ledger-empty.md" .defense/ledger.md ;;
  history) cp "$src/ledger-history.md" .defense/ledger.md ;;
  revision)
    cp "$src/ledger-history.md" .defense/ledger.md
    cp "$src/thesis-v2.md" thesis-v2.md ;;
  slides)
    cp "$src/ledger-empty.md" .defense/ledger.md
    cp "$src/slides.md" defense-deck.md ;;
  talk)
    # The script of the defense talk, with [Slide N] markers (575 words: 4:25 at 130 words a minute).
    cp "$src/ledger-empty.md" .defense/ledger.md
    cp "$src/talk-script.md" talk-script.md ;;
  comments)
    # The panel's comments from the final defense, as the student typed them. No matrix yet.
    cp "$src/ledger-empty.md" .defense/ledger.md
    cp "$src/panel-comments.md" panel-comments.md ;;
  team)
    # A group's team.md from an earlier /team, and a ledger of team-mode practice: Ben (rated the sample
    # size 2) failed it twice, and Carla (rated the timed trial 1) answered it SOLID in two sessions.
    cp "$src/ledger-team.md" .defense/ledger.md
    cp "$src/team.md" .defense/team.md ;;
  matrix)
    # A matrix recorded against map v1, and the revised thesis, not yet through intake.
    cp "$src/ledger-history.md" .defense/ledger.md
    cp "$src/revisions-recorded.md" .defense/revisions.md
    cp "$src/thesis-v2.md" thesis-v2.md ;;
  *) echo "unknown fixture set: $1" >&2; exit 1 ;;
esac
