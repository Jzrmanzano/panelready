'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const { buildChatBundle, skillNames } = require('../bin/panelready.js');

const ROOT = path.resolve(__dirname, '..');
const CLI = path.join(ROOT, 'bin', 'panelready.js');
const read = (...p) => fs.readFileSync(path.join(ROOT, ...p), 'utf8').replace(/\r\n/g, '\n');
const json = (...p) => JSON.parse(read(...p));
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'panelready-'));

test('every skill is self-contained: frontmatter matches folder, referenced files ship inside it', () => {
  const names = skillNames();
  assert.deepStrictEqual(names.slice().sort(), ['answer-check', 'defense-ledger', 'mock-panel', 'team-defense', 'thesis-intake']);
  for (const name of names) {
    const text = read('skills', name, 'SKILL.md');
    assert.match(text, new RegExp(`^---\\nname: ${name}\\ndescription: .{20,}\\n---\\n`), `${name} frontmatter`);
    for (const [, ref] of text.matchAll(/`((?:templates|scripts)\/[\w.-]+)`/g)) {
      assert.ok(fs.existsSync(path.join(ROOT, 'skills', name, ref)), `${name} references ${ref}, which is not in the skill folder`);
    }
  }
});

test('plugin, marketplace and npm versions agree', () => {
  const pkg = json('package.json');
  const plugin = json('.claude-plugin', 'plugin.json');
  const market = json('.claude-plugin', 'marketplace.json');
  assert.strictEqual(plugin.name, pkg.name);
  assert.strictEqual(plugin.version, pkg.version);
  assert.strictEqual(market.plugins[0].name, plugin.name);
  assert.strictEqual(market.plugins[0].version, plugin.version);
});

test('committed chat bundle is up to date (run: npm run build)', () => {
  assert.strictEqual(read('chat', 'panelready.md'), buildChatBundle());
  assert.strictEqual(read('chat', 'readiness.py'), read('skills', 'defense-ledger', 'scripts', 'readiness.py'));
  assert.ok(read('chat', 'INSTRUCTIONS.md').length < 8000, 'INSTRUCTIONS.md must fit a project instructions box');
});

test('install copies whole skill folders and Claude Code commands, deduping shared paths', () => {
  const dir = tmp();
  const r = spawnSync(process.execPath, [CLI, 'install', '-a', 'claude-code,codex,cursor', '--dir', dir], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  for (const p of [
    '.claude/skills/defense-ledger/scripts/readiness.py',
    '.claude/skills/thesis-intake/templates/thesis-map.md',
    '.claude/commands/spar.md',
    '.agents/skills/defense-ledger/templates/ledger.md',
    '.agents/skills/team-defense/SKILL.md',
  ]) assert.ok(fs.existsSync(path.join(dir, p)), p);
  assert.match(r.stdout, /Cursor: shares/);
});

test('install never overwrites an unrelated slash command unless --force', () => {
  const dir = tmp();
  const mine = path.join(dir, '.claude', 'commands', 'check.md');
  fs.mkdirSync(path.dirname(mine), { recursive: true });
  fs.writeFileSync(mine, 'Run the linter.');
  spawnSync(process.execPath, [CLI, 'install', '-a', 'claude-code', '--dir', dir]);
  assert.strictEqual(fs.readFileSync(mine, 'utf8'), 'Run the linter.');
  spawnSync(process.execPath, [CLI, 'install', '-a', 'claude-code', '--dir', dir, '--force']);
  assert.match(fs.readFileSync(mine, 'utf8'), /answer-check/);
});

test('global install goes to the home directory', () => {
  const fakeHome = tmp();
  const env = { ...process.env, HOME: fakeHome, USERPROFILE: fakeHome };
  const r = spawnSync(process.execPath, [CLI, 'install', '-g', '-a', 'gemini-cli'], { encoding: 'utf8', env });
  assert.strictEqual(r.status, 0, r.stderr);
  assert.ok(fs.existsSync(path.join(fakeHome, '.gemini', 'skills', 'mock-panel', 'SKILL.md')));
});

test('unknown agent fails with a pointer to npx skills', () => {
  const r = spawnSync(process.execPath, [CLI, 'install', '-a', 'nope', '--dir', tmp()], { encoding: 'utf8' });
  assert.strictEqual(r.status, 1);
  assert.match(r.stderr, /npx skills add/);
});

test('chat command writes a complete bundle anywhere', () => {
  const out = path.join(tmp(), 'bundle');
  const r = spawnSync(process.execPath, [CLI, 'chat', '--out', out], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  assert.deepStrictEqual(fs.readdirSync(out).sort(), ['INSTRUCTIONS.md', 'panelready.md', 'readiness.py']);
});

function python() {
  for (const [cmd, ...args] of [['python3'], ['python'], ['py', '-3']]) {
    const r = spawnSync(cmd, [...args, '--version'], { encoding: 'utf8' });
    if (r.status === 0 && /Python 3/.test(r.stdout + r.stderr)) return [cmd, args];
  }
  return null;
}

test('readiness.py grades the sample ledger', { skip: !python() && 'Python 3 not installed' }, () => {
  const [cmd, args] = python();
  const script = path.join(ROOT, 'skills', 'defense-ledger', 'scripts', 'readiness.py');
  const r = spawnSync(cmd, [...args, script, path.join(ROOT, 'examples', 'ledger.sample.md')], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  assert.match(r.stdout, /Ch3 .* READY/);
  assert.match(r.stdout, /Ch4 .* NOT READY/);
  assert.match(r.stdout, /Ch5 .* NO HIGH-SEVERITY QUESTIONS YET/);
  assert.match(r.stdout, /Drill next:\r?\n {2}Q-C4-baseline \[failed, high\]/);
});
