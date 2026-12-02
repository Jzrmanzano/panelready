'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const { buildChatBundle, skillNames } = require('../cli/panelready.js');

const ROOT = path.resolve(__dirname, '..');
const CLI = path.join(ROOT, 'cli', 'panelready.js');
const SCRIPT = path.join(ROOT, 'skills', 'panelready-ledger', 'scripts', 'readiness.py');
const SKILLS = ['panelready-check', 'panelready-intake', 'panelready-ledger', 'panelready-spar', 'panelready-team'];
const OLD_NAMES = ['thesis-intake', 'mock-panel', 'answer-check', 'defense-ledger', 'team-defense'];
const read = (...p) => fs.readFileSync(path.join(ROOT, ...p), 'utf8').replace(/\r\n/g, '\n');
const json = (...p) => JSON.parse(read(...p));
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'panelready-'));
const cli = (args, opts = {}) => spawnSync(process.execPath, [CLI, ...args], { encoding: 'utf8', ...opts });

// ---- skills ----

test('every skill is self-contained: frontmatter matches folder, referenced files ship inside it', () => {
  assert.deepStrictEqual(skillNames().slice().sort(), SKILLS);
  for (const name of SKILLS) {
    const text = read('skills', name, 'SKILL.md');
    assert.match(text, new RegExp(`^---\\nname: ${name}\\ndescription: PanelReady .{40,1000}\\n---\\n`), `${name} frontmatter`);
    for (const [, ref] of text.matchAll(/`((?:templates|scripts)\/[\w.-]+)`/g)) {
      assert.ok(fs.existsSync(path.join(ROOT, 'skills', name, ref)), `${name} references ${ref}, which is not in the skill folder`);
    }
  }
});

test('skills and commands only reference skills that exist, never the old names', () => {
  const files = [
    ...SKILLS.map((s) => ['skills', s, 'SKILL.md']),
    ...fs.readdirSync(path.join(ROOT, 'commands')).map((f) => ['commands', f]),
    ['chat', 'INSTRUCTIONS.md'],
  ];
  for (const parts of files) {
    const text = read(...parts);
    for (const [, ref] of text.matchAll(/`(panelready-[a-z-]+)`/g)) assert.ok(SKILLS.includes(ref), `${parts.join('/')} references unknown skill ${ref}`);
    for (const old of OLD_NAMES) assert.ok(!text.includes('`' + old + '`'), `${parts.join('/')} still references ${old}`);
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
  assert.strictEqual(read('chat', 'readiness.py'), read('skills', 'panelready-ledger', 'scripts', 'readiness.py'));
  assert.ok(read('chat', 'INSTRUCTIONS.md').length < 8000, 'INSTRUCTIONS.md must fit a project instructions box');
});

// ---- installer ----

test('install copies whole skill folders and Claude Code commands, deduping shared paths', () => {
  const dir = tmp();
  const r = cli(['install', '-a', 'claude-code,codex,cursor', '--dir', dir]);
  assert.strictEqual(r.status, 0, r.stderr);
  for (const p of [
    '.claude/skills/panelready-ledger/scripts/readiness.py',
    '.claude/skills/panelready-intake/templates/thesis-map.md',
    '.claude/commands/spar.md',
    '.agents/skills/panelready-ledger/templates/ledger.md',
    '.agents/skills/panelready-team/SKILL.md',
  ]) assert.ok(fs.existsSync(path.join(dir, p)), p);
  assert.match(r.stdout, /Cursor: shares/);
});

test('install removes old-name PanelReady skills but keeps unrelated skills with those names', () => {
  const dir = tmp();
  const skills = path.join(dir, '.claude', 'skills');
  fs.mkdirSync(path.join(skills, 'thesis-intake'), { recursive: true });
  fs.writeFileSync(path.join(skills, 'thesis-intake', 'SKILL.md'), '---\nname: thesis-intake\n---\nBuilds `.defense/thesis-map.md`.');
  fs.mkdirSync(path.join(skills, 'mock-panel'), { recursive: true });
  fs.writeFileSync(path.join(skills, 'mock-panel', 'SKILL.md'), '---\nname: mock-panel\n---\nSomeone else\'s skill.');
  const r = cli(['install', '-a', 'claude-code', '--dir', dir]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.ok(!fs.existsSync(path.join(skills, 'thesis-intake')), 'old PanelReady skill removed');
  assert.ok(fs.existsSync(path.join(skills, 'mock-panel', 'SKILL.md')), 'unrelated skill kept');
  assert.match(r.stdout, /Removed old PanelReady skill names: thesis-intake/);
});

test('install never overwrites an unrelated slash command unless --force, but updates old PanelReady ones', () => {
  const dir = tmp();
  const cmds = path.join(dir, '.claude', 'commands');
  fs.mkdirSync(cmds, { recursive: true });
  fs.writeFileSync(path.join(cmds, 'check.md'), 'Run the linter.');
  fs.writeFileSync(path.join(cmds, 'spar.md'), 'Use the `mock-panel` skill.');
  cli(['install', '-a', 'claude-code', '--dir', dir]);
  assert.strictEqual(fs.readFileSync(path.join(cmds, 'check.md'), 'utf8'), 'Run the linter.');
  assert.match(fs.readFileSync(path.join(cmds, 'spar.md'), 'utf8'), /panelready-spar/);
  cli(['install', '-a', 'claude-code', '--dir', dir, '--force']);
  assert.match(fs.readFileSync(path.join(cmds, 'check.md'), 'utf8'), /panelready-check/);
});

test('global install goes to the home directory', () => {
  const fakeHome = tmp();
  const r = cli(['install', '-g', '-a', 'gemini-cli'], { env: { ...process.env, HOME: fakeHome, USERPROFILE: fakeHome } });
  assert.strictEqual(r.status, 0, r.stderr);
  assert.ok(fs.existsSync(path.join(fakeHome, '.gemini', 'skills', 'panelready-spar', 'SKILL.md')));
});

test('unknown agent fails with a pointer to npx skills', () => {
  const r = cli(['install', '-a', 'nope', '--dir', tmp()]);
  assert.strictEqual(r.status, 1);
  assert.match(r.stderr, /npx skills add/);
});

test('chat command writes a complete bundle anywhere', () => {
  const out = path.join(tmp(), 'bundle');
  const r = cli(['chat', '--out', out]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.deepStrictEqual(fs.readdirSync(out).sort(), ['INSTRUCTIONS.md', 'panelready.md', 'readiness.py']);
});

// ---- readiness.py ----

function python() {
  for (const [cmd, ...args] of [['python3'], ['python'], ['py', '-3']]) {
    const r = spawnSync(cmd, [...args, '--version'], { encoding: 'utf8' });
    if (r.status === 0 && /Python 3/.test(r.stdout + r.stderr)) return [cmd, args];
  }
  return null;
}
const PY = python();
const noPython = !PY && 'Python 3 not installed';

function readiness(ledgerText) {
  const file = path.join(tmp(), 'ledger.md');
  fs.writeFileSync(file, ledgerText);
  const [cmd, args] = PY;
  const r = spawnSync(cmd, [...args, SCRIPT, file], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  return r.stdout.replace(/\r\n/g, '\n');
}

const BANK = '| QID | Chapter | Severity | Map IDs | Question |\n|-----|---------|----------|---------|----------|\n';
const LOG = '| QID | Chapter | Severity | Topic | Session | Grade |\n|-----|---------|----------|-------|---------|-------|\n';

test('readiness.py grades the sample ledger, including a reset question', { skip: noPython }, () => {
  const out = readiness(read('examples', 'ledger.sample.md'));
  assert.match(out, /Ch3 .* READY\n/);
  assert.match(out, /Ch4 +2 +0 +0 +1 +1  NOT READY/);
  assert.match(out, /Ch5 .* NO HIGH-SEVERITY QUESTIONS YET/);
  assert.match(out, /Drill next:\n {2}Q-C4-baseline \[failed, high\].*\n {2}Q-C4-accuracy \[stale, high\]/);
  assert.doesNotMatch(out, /Warnings:/);
});

test('readiness.py: a reset question needs two new SOLIDs; a retired one stops counting', { skip: noPython }, () => {
  const bank = BANK + '| Q-a | Ch1 | high | N1 | a? |\n| Q-b | Ch1 | high | N2 | b? |\n';
  const solidTwice = '| Q-a | Ch1 | high | t | s1 | SOLID |\n| Q-a | Ch1 | high | t | s2 | SOLID |\n';
  const retiredB = '| Q-b | Ch1 | high | t | s1 | FAILED |\n| Q-b | Ch1 | high | N2 removed | map-v2 | RETIRED |\n';
  assert.match(readiness(bank + '\n' + LOG + solidTwice + retiredB), /Ch1 +1 .* READY\n[\s\S]*Retired \(not counted\): Q-b/);
  const reset = solidTwice + '| Q-a | Ch1 | high | N1 changed | map-v2 | RESET |\n';
  assert.match(readiness(bank + '\n' + LOG + reset), /NOT READY[\s\S]*Q-a \[stale, high\]/);
  const redone = reset + '| Q-a | Ch1 | high | t | s3 | SOLID |\n| Q-a | Ch1 | high | t | s4 | SOLID |\n';
  assert.match(readiness(bank + '\n' + LOG + redone), /Ch1 .* READY\n/);
});

test('readiness.py warns about unregistered and duplicate questions', { skip: noPython }, () => {
  const bank = BANK + '| Q-C3-n | Ch3 | high | M2, N1 | How many? |\n| Q-C3-sample | Ch3 | high | N1,M2 | Sample size? |\n';
  const out = readiness(bank + '\n' + LOG + '| Q-C3-other | Ch3 | med | x | s1 | SHAKY |\n');
  assert.match(out, /Q-C3-other is graded but not registered/);
  assert.match(out, /Possible duplicate questions .*: Q-C3-n, Q-C3-sample\. Keep using Q-C3-n\./);
});

test('readiness.py still reads an old one-table ledger', { skip: noPython }, () => {
  const out = readiness('# Ledger\n\n' + LOG + '| Q-x | Ch2 | high | t | s1 | SOLID |\n| Q-x | Ch2 | high | t | s2 | SOLID |\n');
  assert.match(out, /Ch2 .* READY\n/);
  assert.match(out, /No Questions table/);
});

test('readiness.py uses the bank severity over the attempt rows', { skip: noPython }, () => {
  const out = readiness(BANK + '| Q-x | Ch2 | low | N1 | q |\n\n' + LOG + '| Q-x | Ch2 | high | t | s1 | FAILED |\n');
  assert.match(out, /Q-x \[failed, low\]/);
});
