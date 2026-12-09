#!/usr/bin/env node
'use strict';
// Maintainer build: copy shared scripts into every skill that uses them (skills must stay
// self-contained), then regenerate the chat bundle. `npm test` fails if either is stale.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
// Source -> copies. Edit the source only; the build overwrites the copies.
const SHARED = {
  'skills/panelready-intake/scripts/extract.py': ['skills/panelready-slides/scripts/extract.py', 'skills/panelready-revisions/scripts/extract.py'],
  'skills/panelready-intake/scripts/render.py': ['skills/panelready-revisions/scripts/render.py', 'skills/panelready-ledger/scripts/render.py'],
  'skills/panelready-ledger/templates/ledger.md': ['skills/panelready-intake/templates/ledger.md'],
  'skills/panelready-ledger/scripts/readiness.py': ['skills/panelready-revisions/scripts/readiness.py'],
};

function build() {
  for (const [src, copies] of Object.entries(SHARED)) {
    for (const dest of copies) {
      fs.mkdirSync(path.dirname(path.join(ROOT, dest)), { recursive: true });
      fs.copyFileSync(path.join(ROOT, src), path.join(ROOT, dest));
      console.log(`${src} -> ${dest}`);
    }
  }
  execFileSync(process.execPath, [path.join(ROOT, 'cli', 'panelready.js'), 'chat', '--out', path.join(ROOT, 'chat')], { stdio: 'inherit' });
}

if (require.main === module) build();

module.exports = { SHARED };
