#!/usr/bin/env bash
# Copies the fictional EnrollEase capstone into an eval workspace.
# Usage (from a case's fixture.sh): setup.sh base|history|revision
set -eu
src="$(cd "$(dirname "$0")" && pwd)"
mkdir -p .defense
cp "$src/thesis-map.md" .defense/thesis-map.md
case "${1:-base}" in
  base) cp "$src/ledger-empty.md" .defense/ledger.md ;;
  history) cp "$src/ledger-history.md" .defense/ledger.md ;;
  revision)
    cp "$src/ledger-history.md" .defense/ledger.md
    cp "$src/thesis-v2.md" thesis-v2.md ;;
  *) echo "unknown fixture set: $1" >&2; exit 1 ;;
esac
