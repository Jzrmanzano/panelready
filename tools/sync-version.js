#!/usr/bin/env node
'use strict';
// Copy package.json's version into the Claude plugin manifests.
// Runs automatically from `npm version <patch|minor|major>` (see "version" in package.json),
// so the release tag, npm and the plugin always agree.
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const { name, version } = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8'));

function update(file, apply) {
  const full = path.join(ROOT, file);
  const json = JSON.parse(fs.readFileSync(full, 'utf8'));
  apply(json);
  fs.writeFileSync(full, JSON.stringify(json, null, 2) + '\n');
  console.log(`${file}: ${version}`);
}

update('.claude-plugin/plugin.json', (j) => { j.version = version; });
update('.claude-plugin/marketplace.json', (j) => {
  for (const plugin of j.plugins) if (plugin.name === name) plugin.version = version;
});
