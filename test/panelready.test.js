'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const { buildChatBundle, buildChatPart, buildChatSkill, partNames, separateSkills, skillNames } = require('../cli/panelready.js');
const { SHARED } = require('../tools/build.js');

const ROOT = path.resolve(__dirname, '..');
const CLI = path.join(ROOT, 'cli', 'panelready.js');
const SCRIPT = path.join(ROOT, 'skills', 'panelready-ledger', 'scripts', 'readiness.py');
const EXTRACT = path.join(ROOT, 'skills', 'panelready-intake', 'scripts', 'extract.py');
const SKILLS = ['panelready-check', 'panelready-intake', 'panelready-ledger', 'panelready-revisions', 'panelready-slides', 'panelready-spar', 'panelready-team'];
const SEPARATE = ['panelready-intake', 'panelready-slides', 'panelready-team', 'panelready-revisions'];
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
    for (const [, ref] of text.matchAll(/`((?:templates|scripts|parts)\/[\w.-]+)`/g)) {
      assert.ok(fs.existsSync(path.join(ROOT, 'skills', name, ref)), `${name} references ${ref}, which is not in the skill folder`);
    }
  }
});

test('every part is read by its skill, starts with a title, and ships to chat apps as its own file', () => {
  const names = partNames(); // throws for a part with no PARTS entry in the CLI
  assert.deepStrictEqual(names, ['qualitative', 'developmental', 'feasibility', 'proposal', 'pre-defense', 'answers', 'real-panel', 'talk', 'update', 'report']);
  for (const skill of SKILLS) {
    const dir = path.join(ROOT, 'skills', skill, 'parts');
    if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir)) {
      assert.ok(read('skills', skill, 'SKILL.md').includes('`parts/' + f + '`'), `${skill}/SKILL.md never says when to read parts/${f}`);
      assert.match(read('skills', skill, 'parts', f), /^# .+\n\nRead this /, `${skill}/parts/${f} starts with a title and when to read it`);
    }
  }
  // The core chat file only points to the parts: their instructions are not in it.
  const core = buildChatBundle();
  assert.doesNotMatch(core, /Map each of these as a method decision|Qualitative counts|Keep the ID of every item that did not change|Never ask about findings|Cast each member as the persona/);
  assert.match(buildChatPart('real-panel'), /\n## panelready-spar\n[\s\S]*Cast each member as the persona/);
  assert.match(buildChatPart('developmental'), /\n## panelready-intake\n[\s\S]*\n## panelready-spar\n[\s\S]*\n## panelready-check\n/);
  assert.match(buildChatPart('feasibility'), /\n## panelready-intake\n[\s\S]*stats\.py[\s\S]*\n## panelready-spar\n[\s\S]*\n## panelready-check\n/);
  assert.match(buildChatPart('proposal'), /\n## panelready-intake\n[\s\S]*`PARTLY PLANNED`[\s\S]*\n## panelready-spar\n[\s\S]*\n## panelready-check\n/);
  assert.match(buildChatPart('pre-defense'), /\n## panelready-intake\n[\s\S]*`changed from <the plan>[\s\S]*\n## panelready-spar\n[\s\S]*\n## panelready-check\n/);
});

test('intake, slides, team and revisions ship to chat apps as their own files, with the templates only they use', () => {
  assert.deepStrictEqual(separateSkills(), SEPARATE);
  const core = buildChatBundle();
  const intake = buildChatSkill('panelready-intake');
  for (const s of SEPARATE) assert.ok(!core.includes(`<!-- skill: ${s} -->`), `${s} is not in the core`);
  for (const s of SKILLS.filter((n) => !SEPARATE.includes(n))) assert.ok(core.includes(`<!-- skill: ${s} -->`), `${s} is in the core`);
  assert.ok(intake.includes('<!-- skill: panelready-intake -->'));
  assert.match(core, /### templates\/ledger\.md/);
  assert.doesNotMatch(core, /templates\/thesis-map\.md\n/, 'the thesis map template travels with intake');
  assert.match(intake, /### templates\/thesis-map\.md/);
  assert.doesNotMatch(intake, /### templates\/ledger\.md/, 'the ledger template is in the core, so it is not repeated');
  assert.match(core, /`panelready-intake` \(in `panelready-intake\.md`\), `panelready-slides` \(in `panelready-slides\.md`\), `panelready-team` \(in `panelready-team\.md`\), `panelready-revisions` \(in `panelready-revisions\.md`\)[\s\S]*ask the user to attach it/);
  const slides = buildChatSkill('panelready-slides');
  assert.match(slides, /<!-- skill: panelready-slides -->[\s\S]*`parts\/talk\.md`/);
  assert.match(slides, /`scripts\/extract\.py` means the attached `extract\.py`/);
  const team = buildChatSkill('panelready-team');
  assert.match(team, /<!-- skill: panelready-team -->[\s\S]*### templates\/team\.md\n/);
  assert.doesNotMatch(core, /templates\/team\.md\n/, 'the team template travels with the team skill');
  const revisions = buildChatSkill('panelready-revisions');
  assert.match(revisions, /<!-- skill: panelready-revisions -->[\s\S]*### templates\/revisions\.md\n/);
  assert.match(revisions, /`scripts\/render\.py` means the attached `render\.py`/);
  assert.doesNotMatch(core, /templates\/revisions\.md\n/, 'the matrix template travels with the revisions skill');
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

test('each command is for the user to type, and loads its skill first', () => {
  // The model sees a command and its skill side by side. When it picked the command, it sometimes never
  // loaded the skill, and worked without its rules (eval slides-talk, 2026-12-14). So the model gets only
  // the skills, and a command a user types loads its skill before anything else.
  for (const f of fs.readdirSync(path.join(ROOT, 'commands'))) {
    const text = read('commands', f);
    assert.match(text, /^---\n(?:.*\n)*?disable-model-invocation: true\n(?:.*\n)*?---\n/, `commands/${f} needs disable-model-invocation: true`);
    assert.match(text, /\n---\n\nFirst load the `panelready-[a-z]+` skill with the Skill tool, then follow it/, `commands/${f} must load its skill first`);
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

test('shared scripts are copied into every skill that uses them (run: npm run build)', () => {
  for (const [src, copies] of Object.entries(SHARED)) {
    for (const dest of copies) assert.strictEqual(read(dest), read(src), `${dest} differs from ${src}`);
  }
});

test('committed chat bundle is up to date (run: npm run build)', () => {
  assert.strictEqual(read('chat', 'panelready.md'), buildChatBundle());
  for (const name of partNames()) assert.strictEqual(read('chat', `panelready-${name}.md`), buildChatPart(name));
  for (const name of separateSkills()) assert.strictEqual(read('chat', `${name}.md`), buildChatSkill(name));
  assert.strictEqual(read('chat', 'readiness.py'), read('skills', 'panelready-ledger', 'scripts', 'readiness.py'));
  assert.strictEqual(read('chat', 'extract.py'), read('skills', 'panelready-intake', 'scripts', 'extract.py'));
  assert.strictEqual(read('chat', 'render.py'), read('skills', 'panelready-intake', 'scripts', 'render.py'));
  assert.strictEqual(read('chat', 'stats.py'), read('skills', 'panelready-intake', 'scripts', 'stats.py'));
  assert.strictEqual(read('chat', 'refs.py'), read('skills', 'panelready-intake', 'scripts', 'refs.py'));
  assert.strictEqual(read('chat', 'talk.py'), read('skills', 'panelready-slides', 'scripts', 'talk.py'));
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
    '.claude/skills/panelready-revisions/scripts/render.py',
    '.claude/skills/panelready-ledger/scripts/render.py',
    '.claude/skills/panelready-revisions/scripts/readiness.py',
    '.claude/commands/revisions.md',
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

test('install refuses a mistyped option or a missing value instead of installing somewhere else', () => {
  const dir = tmp();
  const typo = cli(['install', '-a', 'codex', '--globl', '--dir', dir]);
  assert.strictEqual(typo.status, 1);
  assert.match(typo.stderr, /Unknown option: --globl/);
  const noValue = cli(['install', '--dir', dir, '-a']);
  assert.strictEqual(noValue.status, 1);
  assert.match(noValue.stderr, /-a needs a value/);
  assert.ok(!fs.existsSync(path.join(dir, '.agents')), 'nothing installed');
  const inline = cli(['install', '--agent=codex', `--dir=${dir}`]);
  assert.strictEqual(inline.status, 0, inline.stderr);
  assert.ok(fs.existsSync(path.join(dir, '.agents', 'skills', 'panelready-spar', 'SKILL.md')));
});

test('chat command writes a complete bundle anywhere', () => {
  const out = path.join(tmp(), 'bundle');
  const r = cli(['chat', '--out', out]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.deepStrictEqual(fs.readdirSync(out).sort(), ['INSTRUCTIONS.md', 'extract.py', 'panelready-answers.md', 'panelready-developmental.md', 'panelready-feasibility.md', 'panelready-intake.md', 'panelready-pre-defense.md', 'panelready-proposal.md',
    'panelready-qualitative.md', 'panelready-real-panel.md', 'panelready-report.md', 'panelready-revisions.md', 'panelready-slides.md', 'panelready-talk.md', 'panelready-team.md', 'panelready-update.md', 'panelready.md',
    'readiness.py', 'refs.py',
    'render.py', 'stats.py', 'talk.py']);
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

function runReadiness(ledgerText, extra = []) {
  const dir = tmp();
  const file = path.join(dir, 'ledger.md');
  fs.writeFileSync(file, ledgerText);
  const [cmd, args] = PY;
  const r = spawnSync(cmd, [...args, SCRIPT, file, ...extra.map((a) => a.replace('<dir>', dir))], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  return { dir, stdout: r.stdout.replace(/\r\n/g, '\n'), stderr: r.stderr.replace(/\r\n/g, '\n') };
}
const readiness = (ledgerText) => runReadiness(ledgerText).stdout;

const BANK = '| QID | Chapter | Severity | Map IDs | Question |\n|-----|---------|----------|---------|----------|\n';
const LOG = '| QID | Chapter | Severity | Topic | Session | Grade |\n|-----|---------|----------|-------|---------|-------|\n';
const LOG8 = '| QID | Chapter | Severity | Topic | Session | Grade | Labels | Member |\n' +
  '|-----|---------|----------|-------|---------|-------|--------|--------|\n';

test('readiness.py grades the sample ledger: reset, unasked and unstarted chapters, and patterns', { skip: noPython }, () => {
  const out = readiness(read('examples', 'ledger.sample.md'));
  assert.match(out, /^Chapter .*\nCh1 +1 +0 +0 +0 +0 +1  NOT READY\nCh2 +0 +0 +0 +0 +0 +0  NOT STARTED\nCh3 .* READY\n/);
  assert.match(out, /Ch4 +2 +0 +0 +1 +1 +0  NOT READY/);
  assert.match(out, /Ch5 .* NO HIGH-SEVERITY QUESTIONS YET/);
  assert.match(out, /Drill next:\n {2}Q-C4-baseline \[failed, high\].*\n {2}Q-C4-accuracy \[stale, high\].*\n {2}Q-C1-objective-3 \[unasked, high\]/);
  assert.match(out, /Patterns .*\n {2}OVERCLAIM +2 answers in 2 sessions, last 2026-12-02-a \(Ch3 1, Ch4 1\)\n/);
  assert.doesNotMatch(out, /NUMBER-MISMATCH|By member|Map coverage/, 'a label seen once is not a pattern; no members, no map');
  assert.doesNotMatch(out, /Warnings:/);
});

test('readiness.py: the Chapters line orders chapters, shows unstarted ones, and groups "Chapter 3" with Ch3', { skip: noPython }, () => {
  const bank = BANK + '| Q-a | Chapter 3 | high | N1 | a? |\n| Q-x | Appendix | low | T1 | x? |\n';
  const log = LOG8 + '| Q-a | Ch3 | high | t | s1 | SOLID | - | |\n| Q-a | ch3 | high | t | s2 | SOLID | - | |\n';
  const out = readiness('Chapters: Ch1, Ch2, Ch3, (more later)\n\n' + bank + '\n' + log);
  assert.match(out, /^Chapter .*\nCh1 .*NOT STARTED\nCh2 .*NOT STARTED\nCh3 +1 +1 .* READY\nAppendix .*NO HIGH-SEVERITY QUESTIONS YET\n/);
  assert.doesNotMatch(out, /Warnings:/);
  // Intake has filled the Chapters line, but nothing is registered or asked yet.
  assert.match(readiness('- **Chapters:** Ch1, Ch2\n\n' + BANK + '\n' + LOG8), /^Chapter .*\nCh1 .*NOT STARTED\nCh2 .*NOT STARTED\n$/);
});

test('readiness.py warns when a ledger has no chapter list, so weak spots get registered', { skip: noPython }, () => {
  const out = readiness(BANK + '| Q-a | Ch3 | high | N1 | a? |\n\n' + LOG8 + '| Q-a | Ch3 | high | t | s1 | SOLID | - | |\n| Q-a | Ch3 | high | t | s2 | SOLID | - | |\n');
  assert.match(out, /Ch3 .* READY\n/);
  assert.match(out, /Warnings:\n {2}No chapter list, .*READY too early\. Register them and fill in the 'Chapters:' line/);
});

test('readiness.py reads older rows under the new header, and newer rows under an old header', { skip: noPython }, () => {
  const bank = 'Chapters: Ch3\n\n' + BANK + '| Q-a | Ch3 | high | N1 | a? |\n\n';
  // An old row (6 cells) under the new header: padded, labels not recorded.
  const mixed = readiness(bank + LOG8 + '| Q-a | Ch3 | high | t | s1 | SOLID |\n| Q-a | Ch3 | high | t | s2 | SOLID | - | |\n');
  assert.match(mixed, /Ch3 +1 +1 .* READY\n/);
  assert.doesNotMatch(mixed, /Warnings:/);
  // New rows (8 cells) appended under an old 6-column header: read, with a warning to fix the header.
  const rows = '| Q-a | Ch3 | high | t | s1 | FAILED | NUMBER-MISMATCH | |\n| Q-a | Ch3 | high | t | s2 | FAILED | `number mismatch`, OVERCLAIM | |\n';
  const old = readiness(bank + LOG + rows);
  assert.match(old, /Ch3 +1 +0 +0 +1 .* NOT READY/);
  assert.match(old, /NUMBER-MISMATCH +2 answers in 2 sessions, last s2 \(Ch3 2\)/, 'backticks and spaces in labels are tidied');
  assert.match(old, /Add the missing columns \(Labels, Member\) to the header row/);
});

test('readiness.py warns about an unknown label and does not count SUPPORTED or "-"', { skip: noPython }, () => {
  const bank = 'Chapters: Ch4\n\n' + BANK + '| Q-a | Ch4 | high | N1 | a? |\n\n';
  const rows = '| Q-a | Ch4 | high | t | s1 | SHAKY | SUPPORTED, VAGUE | |\n| Q-a | Ch4 | high | t | s2 | SOLID | - | |\n' +
    '| Q-a | Ch4 | high | t | s3 | SOLID | none | |\n';
  const out = readiness(bank + LOG8 + rows);
  assert.doesNotMatch(out, /Patterns/);
  assert.match(out, /Line \d+: unknown label 'VAGUE'\. Use: CONTRADICTS, NUMBER-MISMATCH, UNSUPPORTED, OVERCLAIM, OUTSIDE-THESIS, EVASION, INCOMPLETE, or '-' for none\./);
});

test('readiness.py: two SOLIDs count only on different days, except the day before the defense or on it', { skip: noPython }, () => {
  const bank = 'Chapters: Ch3\n\nDefense date: 2026-12-20\n\n' + BANK +
    '| Q-a | Ch3 | high | M1 | a? |\n| Q-b | Ch3 | high | M2 | b? |\n| Q-c | Ch3 | high | M3 | c? |\n\n';
  const rows = [
    '| Q-a | Ch3 | high | same day | 2026-12-10-a | SOLID | - | |',
    '| Q-a | Ch3 | high | same day | 2026-12-10-b | SOLID | - | |',
    '| Q-b | Ch3 | high | two days | 2026-12-10-a | SOLID | - | |',
    '| Q-b | Ch3 | high | two days | 2026-12-11-a | SOLID | - | |',
    '| Q-c | Ch3 | high | day before | 2026-12-19-a | SOLID | - | |',
    '| Q-c | Ch3 | high | day before | 2026-12-19-b | SOLID | - | |',
  ].join('\n') + '\n';
  const out = runReadiness(bank + LOG8 + rows, ['--today', '2026-12-19']).stdout;
  assert.match(out, /Ch3 +3 +2 +1 +0 +0 +0 +NOT READY/, 'Q-a is not solid yet; Q-b and Q-c are');
  assert.match(out, /Q-a \[shaky, high\] same day \(solid twice on one day: answer it again on another day\)/);
  const noDate = runReadiness(bank.replace('Defense date: 2026-12-20', 'Defense date:') + LOG8 + rows).stdout;
  assert.match(noDate, /Ch3 +3 +1 +2 /, 'without a defense date, only Q-b is solid');
});

test('readiness.py counts INCOMPLETE as a label and reports it as a pattern', { skip: noPython }, () => {
  const rows = '| Q-a | Ch3 | high | size | s1 | SHAKY | INCOMPLETE | |\n| Q-b | Ch4 | high | time | s2 | SHAKY | INCOMPLETE, OVERCLAIM | |\n';
  const r = runReadiness('Chapters: Ch3, Ch4\n\n' + LOG8 + rows);
  assert.match(r.stdout, /Patterns[^\n]*\n +INCOMPLETE +2 answers in 2 sessions/);
  assert.doesNotMatch(r.stdout, /unknown label/);
});

test('readiness.py gives each team member their own statuses, and a reset applies to everyone', { skip: noPython }, () => {
  const bank = 'Chapters: Ch3, Ch4\n\n' + BANK + '| Q-a | Ch3 | high | M2 | a? |\n| Q-b | Ch4 | high | N4 | b? |\n| Q-c | Ch4 | med | C1 | c? |\n\n';
  const rows = [
    '| Q-a | Ch3 | high | sample (Ana) | s1 | SOLID | - | Ana |',
    '| Q-a | Ch3 | high | sample (Ana) | s2 | SOLID | - | Ana |',
    '| Q-a | Ch3 | high | sample (Ben) | s2 | FAILED | CONTRADICTS | Ben |',
    '| Q-c | Ch4 | med | claim (Ben) | s2 | SHAKY | OVERCLAIM | Ben |',
    '| Q-b | Ch4 | high | time (Ana) | s1 | SOLID | - | Ana |',
    '| Q-b | Ch4 | high | N4 changed | map-v2 | RESET | | |',
    '| Q-b | Ch4 | high | time (Ben) | s3 | SHAKY | UNSUPPORTED | Ben |',
  ].join('\n') + '\n';
  const out = readiness(bank + LOG8 + rows);
  assert.match(out, /Ch3 +1 +0 +0 +1 .* NOT READY/, 'chapters still count the whole team: Ben\'s FAILED is the latest');
  assert.match(out, /By member:\nMember +Questions +Solid +Shaky +Failed +Stale +Drill next\n/);
  assert.match(out, /\nAna +2 +1 +0 +0 +1 +Q-b\n/, 'Ana: Q-a solid, Q-b stale after the reset');
  assert.match(out, /\nBen +3 +0 +2 +1 +0 +Q-a, Q-b\n/, 'Ben: failed first, then high before med');
});

test('readiness.py --team checks self-ratings against each member\'s practice and finds the gaps', { skip: noPython }, () => {
  const dir = tmp();
  const team = path.join(dir, 'team.md');
  fs.writeFileSync(team, '# Team Defense\n\n| Area | Map IDs | Owner | Ana | Ben | Carla |\n|---|---|---|---|---|---|\n' +
    '| Development method | M1 | Ana | 2 | 1 | 1 |\n| Survey sample size | M2, N1 | Ben | 0 | 2 | 1 |\n' +
    '| Timed trial sampling | M4, N5 | Carla | 1 | 0 | 1 |\n| Enrollment time | C1, N3, N4 | Carla | 2 | 2 | 2 |\n');
  const bank = 'Chapters: Ch3, Ch4\n\n' + BANK + '| Q-size | Ch3 | high | M2, N1 | size? |\n| Q-trial | Ch3 | high | M4 | trial? |\n' +
    '| Q-time | Ch4 | high | C1, N3 | time? |\n\n';
  const rows = [
    '| Q-size | Ch3 | high | sample size | s1 | FAILED | NUMBER-MISMATCH | ben |',
    '| Q-trial | Ch3 | high | trial | s1 | SOLID | - | Carla |',
    '| Q-trial | Ch3 | high | trial | s2 | SOLID | - | Carla |',
    '| Q-time | Ch4 | high | time | s2 | SHAKY | OVERCLAIM | Ana |',
  ].join('\n') + '\n';
  const out = runReadiness(bank + LOG8 + rows, ['--team', team]).stdout;
  assert.match(out, /Team coverage/);
  assert.match(out, /Development method +M1 +2 +1 +1 +Ana only: single point of failure\n/);
  assert.match(out, /Survey sample size +M2, N1 +0 +2->1 +1 +nobody: blind spot\n/, 'Ben rated 2 but failed (names match in any case)');
  assert.match(out, /Timed trial sampling +M4, N5 +1 +0 +1->2 +Carla only: single point of failure\n/, 'solid on two different days counts as 2');
  assert.match(out, /Enrollment time +C1, N3, N4 +2 +2 +2 +Ana, Ben, Carla\n/, 'a SHAKY answer does not change a rating');
  assert.match(out, /Ben, Survey sample size: rated 2, but failed Q-size in practice\. Counted as 1\./);
  assert.match(out, /Carla, Timed trial sampling: rated 1, but solid on Q-trial in practice\. Counted as 2\./);

  const fresh = runReadiness('Chapters:\n\n' + BANK + LOG8, ['--team', team]).stdout;
  assert.match(fresh, /Timed trial sampling +M4, N5 +1 +0 +1 +nobody: blind spot\n/);
  assert.match(fresh, /No team-mode answers in the ledger yet/);

  const template = runReadiness(bank + LOG8 + rows, ['--team', path.join(ROOT, 'skills', 'panelready-team', 'templates', 'team.md')]).stdout;
  assert.match(template, /has no ownership matrix/);
  assert.doesNotMatch(template, /Team coverage/);
  assert.match(runReadiness(bank + LOG8 + rows, ['--team', '<dir>/nope.md']).stderr, /file not found, so team coverage is skipped/);
});

test('readiness.py --map reports map items never asked about, leaving out removed items', { skip: noPython }, () => {
  const map = ['# Thesis Map', '## Objectives', '| ID | Objective | Locator | Answered by | Where answered | Status |', '|---|---|---|---|---|---|',
    '| O1 | Build it | §1.2 | M1 | §4.1 | ANSWERED |', '| O2 | Test it | §1.2 | - | - | NOT ANSWERED |',
    '## Fix before the defense', '| ID | Problem | Evidence | Locator | Map IDs |', '|---|---|---|---|---|',
    '| F1 | | (the arithmetic, or both statements) | | |',
    '## Numbers', '| ID | Value | Unit | Meaning | Locator |', '|---|---|---|---|---|',
    ...Array.from({ length: 13 }, (_, i) => `| N${i + 1} | ${i} | min | m | Table 4.${i} |`),
    '| N14 | [REMOVED v2] 18 | min | old figure | Table 4.2 |'].join('\n');
  const bank = 'Chapters: Ch4\n\n' + BANK + '| Q-a | Ch4 | high | O1, N1 | a? |\n| Q-b | Ch4 | high | N2 | b? |\n| Q-c | Ch4 | high | N3 | c? |\n\n';
  const rows = '| Q-a | Ch4 | high | t | s1 | SHAKY | - | |\n| Q-b | Ch4 | high | t | s1 | SOLID | - | |\n| Q-b | Ch4 | high | N2 changed | map-v2 | RESET | | |\n';
  const { dir } = runReadiness('');
  fs.writeFileSync(path.join(dir, 'map.md'), map);
  const out = runReadiness(bank + LOG8 + rows, ['--map', path.join(dir, 'map.md')]).stdout;
  assert.match(out, /Map coverage \(items asked about at least once\):\n {2}Objectives +1 of 2 +not yet: O2\n {2}Numbers +1 of 13 +not yet: N2, N3, N4, N5, N6, N7, N8, N9, N10, N11 and 2 more\n$/,
    'a stale question no longer counts; the empty F1 template row and the removed N14 are left out');
  const missing = runReadiness(bank + LOG8 + rows, ['--map', '<dir>/nope.md']);
  assert.doesNotMatch(missing.stdout, /Map coverage/);
  assert.match(missing.stderr, /nope\.md: file not found, so map coverage is skipped/);
});

test('readiness.py --map counts related studies and the research gap and contribution', { skip: noPython }, () => {
  const template = read('skills', 'panelready-intake', 'templates', 'thesis-map.md');
  const { dir } = runReadiness('');
  fs.writeFileSync(path.join(dir, 'template.md'), template);
  const empty = runReadiness('Chapters: Ch2\n\n' + BANK + '| Q-a | Ch2 | high | R1 | a? |\n', ['--map', path.join(dir, 'template.md')]).stdout;
  assert.doesNotMatch(empty, /Map coverage/, 'the template example rows (R1, G1) are not map items');
  fs.writeFileSync(path.join(dir, 'map.md'), read('evals', 'fixtures', 'thesis-map.md'));
  const bank = 'Chapters: Ch2\n\n' + BANK + '| Q-new | Ch2 | med | G3, R1 | What is new? |\n\n';
  const out = runReadiness(bank + LOG8 + '| Q-new | Ch2 | med | t | s1 | SHAKY | OVERCLAIM | |\n', ['--map', path.join(dir, 'map.md')]).stdout;
  assert.match(out, /\n {2}Related studies +1 of 3 +not yet: R2, R3\n {2}Gap and contribution +1 of 3 +not yet: G1, G2\n {2}Claims /,
    'R and G items are counted, in map order');
});

test('readiness.py --map counts a proposal\'s plan items, after the method decisions', { skip: noPython }, () => {
  const map = ['# Thesis Map', '## Method decisions', '| ID | Choice | Justification as stated | Locator |', '|---|---|---|---|',
    '| M1 | Survey | - | §3.2 |', '## Plan', '| ID | What the proposal says | Kind | Locator |', '|---|---|---|---|',
    '| P1 | Data gathering, January 2027 | timeline | p. 31 |', '| P2 | Letter to the registrar, not yet sent | access | §3.3 |',
    '| P3 | [REMOVED v2] PHP 4,000 for hosting | budget | p. 32 |', '## Limitations', '| ID | Limitation | Locator |', '|---|---|---|',
    '| L1 | One campus | §1.6 |'].join('\n');
  const { dir } = runReadiness('');
  fs.writeFileSync(path.join(dir, 'map.md'), map);
  const bank = 'Chapters: Ch1, Ch2, Ch3\n\n' + BANK + '| Q-C3-timeline | Ch3 | med | P1 | Is two weeks enough? |\n\n';
  const out = runReadiness(bank + LOG8 + '| Q-C3-timeline | Ch3 | med | t | s1 | SHAKY | UNSUPPORTED | |\n', ['--map', path.join(dir, 'map.md')]).stdout;
  assert.match(out, /\n {2}Method decisions +0 of 1 +not yet: M1\n {2}Plan +1 of 2 +not yet: P2\n {2}Limitations +0 of 1 +not yet: L1\n$/,
    'plan items are counted after the method decisions; the removed P3 is left out');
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

test('readiness.py prints any characters on Windows, and reads an escaped pipe and a BOM', { skip: noPython }, () => {
  // The output is piped, as when an agent runs it; on Windows a pipe defaults to a code page without "→".
  const bank = '﻿Chapters: Ch4\n\n' + BANK + '| Q-x | Ch4 | high | N4 | 120 \\| 118: which one? |\n\n';
  const out = readiness(bank + LOG + '| Q-x | Ch4 | high | N4 changed 18 → 21 min | map-v2 | FAILED |\n');
  assert.match(out, /Q-x \[failed, high\] N4 changed 18 → 21 min/);
  assert.doesNotMatch(out, /Warnings:/);
});

test('readiness.py says when there are no questions yet', { skip: noPython }, () => {
  assert.match(readiness(read('skills', 'panelready-ledger', 'templates', 'ledger.md')), /^No questions yet\./);
});

test('readiness.py: a registered high question never asked keeps its chapter NOT READY', { skip: noPython }, () => {
  // Q-slide is what /slides registers: in the bank, with no attempts yet.
  const bank = BANK + '| Q-a | Ch4 | high | N1 | a? |\n' +
    '| Q-slide | Ch4 | high | N4 | Your slide says 62% faster. Faster than what, measured how, and for whom? |\n' +
    '| Q-low | Ch5 | low | S1 | c? |\n\n';
  const solidTwice = '| Q-a | Ch4 | high | t | s1 | SOLID |\n| Q-a | Ch4 | high | t | s2 | SOLID |\n';
  const out = readiness(bank + LOG + solidTwice);
  assert.match(out, /Ch4 +2 +1 +0 +0 +0 +1  NOT READY/);
  assert.match(out, /Ch5 +1 +0 +0 +0 +0 +1  NO HIGH-SEVERITY QUESTIONS YET/, 'an unasked low question does not block');
  assert.match(out, /Drill next:\n {2}Q-slide \[unasked, high\] Your slide says 62% faster\. Faster than what, measured\.\.\.\n {2}Q-low \[unasked, low\] c\?/);
  const answered = solidTwice + '| Q-slide | Ch4 | high | t | s1 | SOLID |\n| Q-slide | Ch4 | high | t | s2 | SOLID |\n';
  assert.match(readiness(bank + LOG + answered), /Ch4 +2 +2 +0 +0 +0 +0  READY/);
});

test('readiness.py counts down to the defense date: the days left, the pace, and solid answers due for review', { skip: noPython }, () => {
  const bank = BANK + '| Q-a | Ch3 | high | M2 | a? |\n| Q-b | Ch4 | high | N1 | b? |\n| Q-c | Ch4 | high | N2 | c? |\n\n';
  const rows = '| Q-a | Ch3 | high | t | 2026-11-20-a | SOLID | - | |\n| Q-a | Ch3 | high | t | 2026-11-21-a | SOLID | - | |\n' +
    '| Q-b | Ch4 | high | t | 2026-12-01-a | SOLID | - | |\n| Q-c | Ch4 | high | t | 2026-12-01-a | FAILED | - | |\n';
  const ledger = (date, extra = '') => `Chapters: Ch3, Ch4\n\nDefense date: ${date}\n\n` + bank + LOG8 + rows + extra;
  const at = (date, today, extra) => runReadiness(ledger(date, extra), ['--today', today]);
  // Q-b needs one more solid answer and Q-c two; Q-a is solid.
  const out = at('2026-12-18', '2026-12-09').stdout;
  assert.match(out, /^Defense: 2026-12-18, in 9 days\.\nPace: 2 questions keep a chapter from READY \(high severity and not yet solid, or failed\)\. They need at least 3 more solid answers: 1 a day\.\n\nChapter /);
  // Q-a was last answered 18 days ago: it still counts as solid, but it comes back for review, last.
  assert.match(out, /Ch3 +1 +1 +0 +0 +0 +0  READY\n/);
  assert.match(out, /Drill next:\n {2}Q-c \[failed, high\] t\n {2}Q-b \[shaky, high\] t\n {2}Q-a \[review, high\] t \(last solid 2026-11-21\)\n/);
  // A shaky medium question does not keep a chapter from READY.
  const med = at('2026-12-18', '2026-12-09', '| Q-d | Ch4 | med | t | 2026-12-01-a | SHAKY | - | |\n').stdout;
  assert.match(med, /Pace: 2 questions keep/);
  assert.match(at('2026-12-18', '2026-12-17').stdout, /^Defense: 2026-12-18, tomorrow\.\nPace: .*: 3 a day\.\n/);
  const today = at('2026-12-18', '2026-12-18').stdout;
  assert.match(today, /^Defense: today \(2026-12-18\)\.\n\nChapter /);
  assert.doesNotMatch(today, /Pace:|review/, 'no pace or review on the day itself');
  assert.match(at('2026-12-18', '2026-12-19').stdout, /^Defense date 2026-12-18 has passed\. If the defense moved, update the Defense date line in the ledger\.\n/);
  const bad = at('next Friday', '2026-12-09').stdout;
  assert.doesNotMatch(bad, /^Defense:/);
  assert.match(bad, /Defense date 'next Friday' is not a date like 2026-12-18/);
  assert.doesNotMatch(at('', '2026-12-09').stdout, /Defense|Pace|review/, 'no date, no countdown');
  assert.doesNotMatch(readiness(read('skills', 'panelready-ledger', 'templates', 'ledger.md')), /Defense|Warnings/, 'the template\'s empty line is fine');
});

test('readiness.py --revisions compares the panel\'s comments with the practice before the defense', { skip: noPython }, () => {
  const map = ['# Thesis Map', '## Fix before the defense', '| ID | Problem | Evidence | Locator | Map IDs |', '|---|---|---|---|---|',
    '| F1 | Totals differ | 47 vs 48 | Table 4.2 | N3, N4 |',
    '## Exposure list (ranked, highest risk first)', '1. **[high]** No justification for convenience sampling. (M4, L1; §3.4)',
    '## Method decisions', '| ID | Choice | Justification as stated | Locator |', '|---|---|---|---|', '| M1 | Agile | x | §3.1 |'].join('\n');
  const bank = BANK + '| Q-slovin | Ch3 | high | M2, N1 | a? |\n| Q-slide | Ch4 | high | C2 | b? |\n| Q-sus | Ch3 | high | M3 | c? |\n' +
    '| Q-C3-pc5-agile | Ch3 | high | M1 | Why Agile: what did you change? |\n\n';
  const rows = '| Q-slovin | Ch3 | high | t | 2026-12-10-a | SHAKY | - | |\n' +
    '| Q-sus | Ch3 | high | t | 2026-12-19-a | SOLID | - | |\n' + // after the defense
    '| Q-C3-pc5-agile | Ch3 | high | t | 2026-12-20-a | SOLID | - | |\n'; // registered from comment PC5
  const comments = ['PC1 | Chair | Justify Slovin\'s formula | M2', 'PC2 | Chair | Fix the totals in Table 4.2 | N4',
    'PC3 | Member | Justify convenience sampling | L1', 'PC4 | Member | Explain the SUS | M3', 'PC5 | Member | Why Agile? | M1',
    'PC6 | Member | Tone down the claim | C2', 'PC7 | Member | Fix the margins | -'].map((c) => `| ${c} | Ch3 | | | OPEN |`).join('\n');
  const template = read('skills', 'panelready-revisions', 'templates', 'revisions.md');
  const { dir } = runReadiness('');
  fs.writeFileSync(path.join(dir, 'map.md'), map);
  fs.writeFileSync(path.join(dir, 'revisions.md'), template.replace('- Date of defense:', '- Date of defense: 2026-12-18')
    .replace('| PC1 | | | | | | | OPEN |', comments));
  const args = ['--map', path.join(dir, 'map.md'), '--revisions', path.join(dir, 'revisions.md')];
  const out = runReadiness(bank + LOG8 + rows, args).stdout;
  assert.strictEqual(out, 'Panel comments and your practice (defense 2026-12-18):\n' +
    '  1 of 6 comments on thesis map items were practiced before the defense; 5 of 6 were in the question bank or the map\'s weak spots.\n' +
    '  Practiced:              PC1\n' +
    '  Flagged, not practiced: PC2 (N4), PC3 (L1), PC4 (M3), PC6 (C2)\n' +
    '  Not anticipated:        PC5 (M1)\n' +
    '  Not on the thesis map:  PC7\n', 'only the comparison: no readiness table after the defense');
  // With no date anywhere, all practice counts; the ledger's Defense date is used when the matrix has none.
  fs.writeFileSync(path.join(dir, 'revisions.md'), template.replace('| PC1 | | | | | | | OPEN |', comments));
  const undated = runReadiness(bank + LOG8 + rows, args).stdout;
  assert.match(undated, /^Panel comments and your practice \(no date of defense, so all practice counts\):\n {2}2 of 6 /);
  assert.match(runReadiness('Defense date: 2026-12-18\n\n' + bank + LOG8 + rows, args).stdout, /\(defense 2026-12-18\):\n {2}1 of 6 /);
  fs.writeFileSync(path.join(dir, 'revisions.md'), template);
  assert.match(runReadiness(bank + LOG8 + rows, args).stdout, /No panel comments recorded yet\./);
});

// ---- extract.py ----

function office() {
  const dir = tmp();
  const [cmd, args] = PY;
  const r = spawnSync(cmd, [...args, path.join(__dirname, 'make_office.py'), dir], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  return dir;
}

function extract(file) {
  const [cmd, args] = PY;
  const r = spawnSync(cmd, [...args, EXTRACT, file], { encoding: 'utf8' });
  return { ...r, stdout: (r.stdout || '').replace(/\r\n/g, '\n') };
}

test('extract.py keeps docx heading numbers, captions, tables, lists and footnotes', { skip: noPython }, () => {
  const r = extract(path.join(office(), 'thesis.docx'));
  assert.strictEqual(r.status, 0, r.stderr);
  const out = r.stdout;
  for (const line of ['# 1 Introduction', '## 1.1 Background', '## 1.2 Scope and Delimitations', '# 2 Methodology',
    '## 2.1 Survey sample', '*Table 4.1: Respondents*', '| Section | Count |', String.raw`| IT-2A \| IT-2B | 118 |`,
    '| Total 118 |  |', '- First bullet', '# Appendix A. Survey Instrument', '[^1]: Registrar office records, 2025.']) {
    assert.ok(out.split('\n').includes(line), `missing line: ${line}\n---\n${out}`);
  }
  assert.match(out, /The sample was 118 respondents\./, 'tracked insertion kept, deletion dropped');
  assert.doesNotMatch(out, /120/);
  assert.strictEqual(out.match(/Boxed note/g).length, 1, 'AlternateContent fallback not duplicated');
  assert.match(out, /- Second bullet\n\nBoxed note/, 'paragraph after a list starts a new block');
});

test('extract.py walks pptx slides in presentation order with tables, charts, pictures and notes', { skip: noPython }, () => {
  const r = extract(path.join(office(), 'deck.pptx'));
  assert.strictEqual(r.status, 0, r.stderr);
  const out = r.stdout;
  assert.ok(out.indexOf('## Slide 1: EnrollEase Results') < out.indexOf('## Slide 2: Limitations'), out);
  for (const line of ['- Enrollment time: 47 to 18 minutes', '  - 62% faster', '| SUS | 84.1 |', 'Chart: Enrollment time',
    '- Minutes: Manual = 47, EnrollEase = 18', '- Satisfied: Manual = 41%, EnrollEase = 92%',
    '[Picture: Bar chart of SUS scores]', '[Picture without alt text: check it by eye]',
    'Notes: Mention the 118 respondents.', '- Sandbox payments only']) {
    assert.ok(out.split('\n').includes(line), `missing line: ${line}\n---\n${out}`);
  }
  assert.doesNotMatch(out, /^- 7$/m, 'slide number placeholder skipped');
  assert.doesNotMatch(out, /slide image/, 'notes slide image placeholder skipped');
});

test('extract.py explains what to do with old .doc files', { skip: noPython }, () => {
  const file = path.join(tmp(), 'old.doc');
  fs.writeFileSync(file, 'not a zip');
  const r = extract(file);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /save as \.docx/);
});

// ---- extract.py: PDF and --split ----

function hasPypdf() {
  if (!PY) return false;
  const [cmd, args] = PY;
  return spawnSync(cmd, [...args, '-c', 'import pypdf'], { encoding: 'utf8' }).status === 0;
}
const noPypdf = !hasPypdf() && 'pypdf not installed';

function extractArgs(args) {
  const [cmd, pyArgs] = PY;
  const r = spawnSync(cmd, [...pyArgs, EXTRACT, ...args], { encoding: 'utf8' });
  return { ...r, stdout: (r.stdout || '').replace(/\r\n/g, '\n') };
}

test('extract.py marks PDF pages with printed page numbers and finds chapter titles', { skip: noPython || noPypdf }, () => {
  const r = extractArgs([path.join(office(), 'thesis.pdf')]);
  assert.strictEqual(r.status, 0, r.stderr);
  const lines = r.stdout.split('\n');
  for (const line of ['[p. ii · PDF page 1]', '# ABSTRACT', '# Definition of Terms', '[p. 1 · PDF page 4]', '# INTRODUCTION',
    '# METHODOLOGY', '# APPENDICES', '## Appendix A. Survey', 'We surveyed 118 students.', String.raw`\# import data`]) {
    assert.ok(lines.includes(line), `missing line: ${line}\n---\n${r.stdout}`);
  }
  for (const toc of ['INTRODUCTION 1', 'METHODOLOGY 2', 'Appendix A. Survey 3']) assert.ok(lines.includes(toc), `TOC line kept as text: ${toc}`);
  assert.ok(!lines.includes('xx') && !lines.includes('2'), 'bare page-number lines removed');
});

test('extract.py --split writes one file per chapter with exact page ranges', { skip: noPython || noPypdf }, () => {
  const dir = path.join(tmp(), 'split');
  const r = extractArgs([path.join(office(), 'thesis.pdf'), '--split', dir]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.deepStrictEqual(fs.readdirSync(dir).sort(), ['01-abstract.md', '02-definition-of-terms.md', '03-contents.md',
    '04-introduction.md', '05-methodology.md', '06-appendices.md', 'index.md']);
  const index = fs.readFileSync(path.join(dir, 'index.md'), 'utf8');
  assert.match(index, /\| 01-abstract\.md \| ABSTRACT \| ii \|/);
  assert.match(index, /\| 05-methodology\.md \| METHODOLOGY \| 2 \|/);
  assert.match(fs.readFileSync(path.join(dir, '05-methodology.md'), 'utf8'), /^\[p\. 2 · PDF page 5\]\n\n# METHODOLOGY/);
});

test('extract.py --split labels a page with no printed number by its PDF page', { skip: noPython || noPypdf }, () => {
  const dir = path.join(tmp(), 'split');
  const r = extractArgs([path.join(office(), 'titled.pdf'), '--split', dir]);
  assert.strictEqual(r.status, 0, r.stderr);
  const index = fs.readFileSync(path.join(dir, 'index.md'), 'utf8');
  assert.match(index, /\| 01-front-matter\.md \| Front matter \| PDF 1 \|/);
  assert.match(index, /\| ABSTRACT \| ii \|/);
});

test('extract.py --split also works on Word files', { skip: noPython }, () => {
  const dir = path.join(tmp(), 'split');
  const r = extractArgs([path.join(office(), 'thesis.docx'), '--split', dir]);
  assert.strictEqual(r.status, 0, r.stderr);
  const index = fs.readFileSync(path.join(dir, 'index.md'), 'utf8');
  for (const title of ['1 Introduction', '2 Methodology', 'Appendix A. Survey Instrument']) assert.ok(index.includes(`| ${title} |`), index);
});

test('extract.py joins "CHAPTER II" with its title and ignores contents lines, running headers and sentences', { skip: noPython || noPypdf }, () => {
  const dir = path.join(tmp(), 'split');
  const r = extractArgs([path.join(office(), 'chapters.pdf'), '--split', dir]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.deepStrictEqual(fs.readdirSync(dir).sort(), ['01-table-of-contents.md', '02-chapter-i-introduction.md',
    '03-chapter-ii-methodology-and-design.md', '04-references.md', 'index.md']);
  const index = fs.readFileSync(path.join(dir, 'index.md'), 'utf8');
  assert.match(index, /\| CHAPTER II: METHODOLOGY AND DESIGN \| 2-3 \|/, 'a blank page with no number does not widen the range');
  const lines = (f) => fs.readFileSync(path.join(dir, f), 'utf8').replace(/\r\n/g, '\n').split('\n');
  assert.ok(lines('01-table-of-contents.md').includes('CHAPTER I INTRODUCTION 1'), 'contents line kept as text');
  assert.ok(lines('02-chapter-i-introduction.md').includes('Chapter 2 describes the methods used in'), 'sentence kept as text');
  const ch2 = lines('03-chapter-ii-methodology-and-design.md');
  for (const line of ['# CHAPTER II: METHODOLOGY AND DESIGN', '## SUMMARY OF FINDINGS', 'Chapter II: Methodology and Design',
    '(No text on this page. It may be scanned or a picture: check it in the PDF.)']) {
    assert.ok(ch2.includes(line), `missing line: ${line}\n---\n${ch2.join('\n')}`);
  }
  assert.match(r.stderr, /1 of 6 pages have no text \(PDF pages 5\)/);
});

test('extract.py explains a password-protected or broken PDF instead of crashing', { skip: noPython || noPypdf }, () => {
  const dir = office();
  const locked = path.join(dir, 'locked.pdf');
  const [cmd, args] = PY;
  const lock = 'import sys\nfrom pypdf import PdfReader, PdfWriter\nw = PdfWriter(clone_from=PdfReader(sys.argv[1]))\n' +
    'w.encrypt(user_password="secret", algorithm="RC4-128")\nw.write(sys.argv[2])';
  assert.strictEqual(spawnSync(cmd, [...args, '-c', lock, path.join(dir, 'thesis.pdf'), locked]).status, 0);
  const r = extractArgs([locked]);
  assert.strictEqual(r.status, 1);
  assert.match(r.stderr, /is password-protected\. Save a copy without the password/);
  assert.doesNotMatch(r.stderr, /Traceback/);
  const broken = path.join(dir, 'broken.pdf');
  fs.writeFileSync(broken, '%PDF-1.4\nnot really a pdf\n');
  assert.match(extractArgs([broken]).stderr, /could not be read as a PDF/);
  assert.match(extractArgs([path.join(dir, 'missing.docx')]).stderr, /file not found/);
});

test('extract.py --split cuts a long Word chapter at a sub-heading, and clears an earlier split', { skip: noPython }, () => {
  const dir = tmp();
  const out = path.join(dir, 'split');
  const [cmd, args] = PY;
  const code = 'import sys\nsys.dont_write_bytecode = True\nsys.path.insert(0, sys.argv[1])\nimport extract\n' +
    'extract.split(open(sys.argv[2], encoding="utf-8").read(), sys.argv[3], int(sys.argv[4]))';
  const split = (text, maxChars) => {
    fs.writeFileSync(path.join(dir, 'in.md'), text);
    const r = spawnSync(cmd, [...args, '-c', code, path.dirname(EXTRACT), path.join(dir, 'in.md'), out, String(maxChars)], { encoding: 'utf8' });
    assert.strictEqual(r.status, 0, r.stderr);
    return fs.readdirSync(out).sort();
  };
  // About 270 characters a study, so the 500-character limit is passed at the heading of study 3.
  const para = 'A long paragraph about one related study. '.repeat(6);
  const studies = [1, 2, 3, 4].map((k) => `## 2.${k} Study ${k}\n\n${para}\n`).join('\n');
  assert.deepStrictEqual(split(`# t.docx\n\n# 1 Introduction\n\nShort.\n\n# 2 Review\n\n${studies}`, 500), ['01-1-introduction.md',
    '02-2-review-part-1-of-2.md', '03-2-review-part-2-of-2.md', 'index.md']);
  assert.match(fs.readFileSync(path.join(out, '03-2-review-part-2-of-2.md'), 'utf8'), /^## 2\.3 Study 3/);
  assert.deepStrictEqual(split('# t.docx\n\n# 1 Introduction\n\nShort.\n', 500), ['01-1-introduction.md', 'index.md']);
});

test('extract.py --slides turns PDF pages into slides', { skip: noPython || noPypdf }, () => {
  const r = extractArgs([path.join(office(), 'thesis.pdf'), '--slides']);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.match(r.stdout, /## Slide 4: INTRODUCTION\n\n- Background of the Study/);
});

test('extract.py says when a PDF has no text layer', { skip: noPython || noPypdf }, () => {
  const r = extractArgs([path.join(office(), 'scanned.pdf')]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /no text layer/);
});

// ---- render.py ----

const RENDER = path.join(ROOT, 'skills', 'panelready-intake', 'scripts', 'render.py');

// Every part must be well-formed XML: Word refuses a file with one bad part.
const DUMP_DOCX = 'import sys, zipfile, xml.dom.minidom\nz = zipfile.ZipFile(sys.argv[1])\n' +
  'for n in z.namelist():\n    xml.dom.minidom.parseString(z.read(n))\n' +
  'sys.stdout.reconfigure(encoding="utf-8")\nsys.stdout.write(z.read("word/document.xml").decode("utf-8"))';

function renderMap(mapText, before = () => {}) {
  const dir = tmp();
  const mapFile = path.join(dir, 'thesis-map.md');
  fs.writeFileSync(mapFile, mapText);
  before(dir);
  const [cmd, args] = PY;
  const r = spawnSync(cmd, [...args, RENDER, mapFile], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  const docx = path.join(dir, 'thesis-map.docx');
  const dump = spawnSync(cmd, [...args, '-c', DUMP_DOCX, docx], { encoding: 'utf8' });
  assert.strictEqual(dump.status, 0, dump.stderr);
  return { xml: dump.stdout, docx, dir, stdout: r.stdout };
}

// A run's text with its formatting: `<w:r><w:rPr>...</w:rPr><w:t>text</w:t></w:r>`.
const styledRun = (color, text) => new RegExp(`<w:color w:val="${color}"/>(?:(?!</w:r>).)*>${text}</w:t>`);

test('render.py writes a Word copy of the map: key sections first, as Word headings', { skip: noPython }, () => {
  const { xml, docx, stdout } = renderMap(read('evals', 'fixtures', 'thesis-map.md'));
  assert.match(stdout, /wrote .*thesis-map\.docx/);
  assert.match(xml, /<w:pStyle w:val="Heading1"\/>/, 'sections are headings, so Word lists them in the navigation pane');
  assert.match(xml, styledRun('B45309', 'Partial'), 'a partial objective is marked in amber');
  assert.match(xml, styledRun('B91C1C', 'Not answered'), 'an unanswered objective is marked in red');
  // Read it back with PanelReady's own converter: the structure survives.
  const lines = extract(docx).stdout.split('\n');
  for (const line of ['# EnrollEase: A Web-Based Enrollment System for Northfield State College', '# Objectives',
    '# Weak spots the panel is likely to probe', '## Related studies (3)', '## Research gap and contribution (3)', '## Claims (3)',
    '| §2.2 | G3 | "EnrollEase is the first fully online enrollment system for a state college in the region" | contribution |',
    '| §1.5 | S1 | Satellite campuses; the system covers the main campus only |']) {
    assert.ok(lines.includes(line), `missing line: ${line}\n---\n${lines.join('\n')}`);
  }
  const at = (l) => lines.indexOf(l);
  assert.ok(at('# Objectives') < at('# Weak spots the panel is likely to probe'), 'objectives come before weak spots');
  assert.ok(at('# Weak spots the panel is likely to probe') < at('## Claims (3)'), 'reference tables come last');
});

test('render.py shows fixes and severities, hides template rows, and escapes XML', { skip: noPython }, () => {
  const template = read('skills', 'panelready-intake', 'templates', 'thesis-map.md');
  assert.doesNotMatch(renderMap(template).xml, /the arithmetic, or both statements|gap \/ contribution/, 'template example rows are hidden');
  const { xml } = renderMap(template
    .replace('| F1 | | (the arithmetic, or both statements) | | |', '| F1 | Grand mean misstated | 20.48 / 5 = 4.10, not 4.26 | p. 43 | N10 |')
    .replace('| C1 | | | | |', '| C1 | Uses <script>alert(1)</script> & more\f | p. 2 | x | "shows" |'));
  assert.match(xml, styledRun('B91C1C', 'Fix before the defense'), 'the Fix heading is red');
  assert.match(xml, /Grand mean misstated/);
  assert.match(xml, styledRun('B91C1C', ' High '), 'a [high] tag becomes a red label');
  assert.match(xml, /Uses &lt;script&gt;alert\(1\)&lt;\/script&gt; &amp; more/, 'escaped, and the form feed is dropped');
});

test('render.py marks status only in the Status column, keeps an escaped pipe, and replaces an old HTML copy', { skip: noPython }, () => {
  const template = read('skills', 'panelready-intake', 'templates', 'thesis-map.md');
  const { xml, dir, stdout } = renderMap(template
    .replace('| C1 | | | | |', '| C1 | Users enroll faster | p. 40 | Partially, Table 4.2 | suggests |')
    .replace('| N1 | | | | |', '| N1 | 120 \\| 118 | respondents | sample size | §3.3 |'),
  (d) => fs.writeFileSync(path.join(d, 'thesis-map.html'), '<div class="bar"><div><strong>PanelReady</strong></div></div>'));
  assert.match(xml, />Partially, Table 4\.2<\/w:t>/);
  assert.doesNotMatch(xml, />Partial<\/w:t>/, 'no status label outside the Status column');
  assert.match(xml, />120 \| 118<\/w:t>/);
  assert.ok(!fs.existsSync(path.join(dir, 'thesis-map.html')), 'the outdated HTML copy is removed');
  assert.match(stdout, /removed .*thesis-map\.html/);
  // Someone else's file with that name is left alone.
  const kept = renderMap(template, (d) => fs.writeFileSync(path.join(d, 'thesis-map.html'), '<p>my notes</p>'));
  assert.ok(fs.existsSync(path.join(kept.dir, 'thesis-map.html')));
});

test('render.py shows a proposal\'s objectives as planned, partly planned or not planned', { skip: noPython }, () => {
  const template = read('skills', 'panelready-intake', 'templates', 'thesis-map.md');
  const { xml } = renderMap(template
    .replace('- Stage: proposal | pre-defense | final', '- Stage: proposal')
    .replace('- Objectives: 0 answered, 0 partial, 0 not answered', '- Objectives: 2 planned, 1 partly planned, 1 not planned')
    .replace('| ID | Objective or research question | Locator | Answered by | Where answered | Status |',
      '| ID | Objective or research question | Locator | Planned in | Where planned | Status |')
    .replace('| O1 | | | | | ANSWERED / PARTIAL / NOT ANSWERED |', [
      '| O1 | Build EnrollEase | §1.2 | M1, M5 | §3.1, §3.6 | PLANNED |',
      '| O3 | Compare enrollment time | §1.2 | M4 | §3.4 (no analysis named) | PARTLY PLANNED |',
      '| O4 | Assess staff workload | §1.2 | - | - | NOT PLANNED |'].join('\n')));
  assert.match(xml, /Research proposal: objectives are traced to the plan\./);
  assert.match(xml, styledRun('15803D', 'Planned'), 'planned in green');
  assert.match(xml, styledRun('B45309', 'Partly planned'), 'partly planned in amber');
  assert.match(xml, styledRun('B91C1C', 'Not planned'), 'not planned in red');
  assert.match(xml, /<w:color w:val="B91C1C"\/>(?:(?!<\/w:r>).)*>●<\/w:t>(?:(?!<\/w:p>).)*Objectives: 2 planned/, 'a not-planned objective makes the summary dot red');
  assert.match(xml, /<w:color w:val="5B6472"\/>(?:(?!<\/w:r>).)*>§3\.4 \(no analysis named\)<\/w:t>/, '"Where planned" is a locator column');
});

test('render.py turns a revision matrix into the table schools ask for, grouped by panelist, with signature lines', { skip: noPython }, () => {
  const rows = [
    '| PC1 | Dr. Ana Santos | Justify Slovin\'s formula & state the confidence level | M2, N7 | Ch3 | Added the justification and the 95% confidence level. | §3.3, p. 23 | ADDRESSED |',
    '| PC2 | Dr. Ana Santos | Answer Objective 4 or drop it | O4 | Ch4 | No result on staff workload in Chapters 4 or 5. | | NOT ADDRESSED |',
    '| PC3 | Prof. Ben Cruz | Add unit and integration testing | O1, M1 | Ch3 | Added unit testing; integration testing still missing. | p. 26 | PARTLY ADDRESSED |',
    '| PC4 | Prof. Ben Cruz | Use APA 7 for the references | - | all | | | OPEN |',
    '| PC5 | Prof. Ben Cruz | Use random sampling for the trial | M4 | Ch3 | Retained convenience sampling: only one college was allowed. | §3.4 | EXPLAINED |'];
  const template = read('skills', 'panelready-revisions', 'templates', 'revisions.md');
  const md = template
    .replace('- Thesis:', '- Thesis: EnrollEase')
    .replace('- Defense: proposal | pre-defense | final', '- Defense: final')
    .replace('- Date of defense:', '- Date of defense: 2026-12-05')
    .replace(/- Panel: \(.*\)/, '- Panel: Dr. Ana Santos, Chair; Prof. Ben Cruz, Member')
    .replace('| PC1 | | | | | | | OPEN |', rows.join('\n'));
  const dir = tmp();
  fs.writeFileSync(path.join(dir, 'revisions.md'), md);
  const [cmd, args] = PY;
  const r = spawnSync(cmd, [...args, RENDER, path.join(dir, 'revisions.md')], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  const docx = path.join(dir, 'revisions.docx');
  const dump = spawnSync(cmd, [...args, '-c', DUMP_DOCX, docx], { encoding: 'utf8' });
  assert.strictEqual(dump.status, 0, dump.stderr);
  const xml = dump.stdout;
  assert.match(xml, styledRun('B91C1C', ' Not yet addressed '), 'a comment not addressed is labelled in red');
  assert.match(xml, styledRun('B45309', ' Partly addressed '), 'a partly addressed one in amber');
  assert.match(xml, styledRun('5B6472', ' Open '), 'an open one in grey');
  assert.doesNotMatch(xml, />\s*(Addressed|Explained)\s*</, 'a finished comment shows its action only, ready to submit');
  assert.match(xml, /<w:gridSpan w:val="4"\/>(?:(?!<\/w:tr>).)*>Prof\. Ben Cruz<\/w:t>/, 'a panelist heads their comments across the table');
  assert.match(xml, /Justify Slovin&apos;s formula &amp; state|Justify Slovin's formula &amp; state/);
  const lines = extract(docx).stdout.split('\n');
  for (const line of ['# Revision Matrix', 'Final defense, 2026-12-05', '| No. | Comment or suggestion | Action taken | Page |',
    '| 1 | Justify Slovin\'s formula & state the confidence level | Added the justification and the 95% confidence level. | §3.3, p. 23 |',
    '| 5 | Use random sampling for the trial | Retained convenience sampling: only one college was allowed. | §3.4 |',
    'Dr. Ana Santos, Chair', 'Prof. Ben Cruz, Member']) {
    assert.ok(lines.includes(line), `missing line: ${line}\n---\n${lines.join('\n')}`);
  }
  assert.ok(!lines.some((l) => /M2, N7|Ch3 \|/.test(l)), 'map IDs and chapters stay in the Markdown, out of the submitted copy');
  // The empty template renders without its example row.
  fs.writeFileSync(path.join(dir, 'empty.md'), template);
  assert.strictEqual(spawnSync(cmd, [...args, RENDER, path.join(dir, 'empty.md')], { encoding: 'utf8' }).status, 0);
  assert.match(extract(path.join(dir, 'empty.docx')).stdout, /No comments recorded yet\./);
});

// ---- the defense card and the progress report ----

const RENDER_LEDGER = path.join(ROOT, 'skills', 'panelready-ledger', 'scripts', 'render.py');

function renderIn(dir, script, file, extra = []) {
  const [cmd, args] = PY;
  return spawnSync(cmd, [...args, script, path.join(dir, file), ...extra], { encoding: 'utf8' });
}

test('render.py writes a one-page defense card with the map: contribution, answers, numbers, limitations', { skip: noPython }, () => {
  const { dir, stdout } = renderMap(read('evals', 'fixtures', 'thesis-map-fix.md'));
  assert.match(stdout, /wrote .*defense-card\.docx/);
  const lines = extract(path.join(dir, 'defense-card.docx')).stdout.split('\n');
  for (const line of ['## Your contribution',
    '"EnrollEase is the first fully online enrollment system for a state college in the region" §2.2',
    '| Objective | Answer | Page |',
    '| O3 Compare enrollment time with the manual process | EnrollEase reduced average enrollment time from 47 to 18 minutes | §4.2, Table 4.2, §5.1 |',
    '| O4 Assess the effect of EnrollEase on registrar staff workload | Not answered |  |',
    '| 72% | Reduction in average enrollment time, as stated Check F1 | §4.2 |',
    '| 118 respondents | Usability survey sample | §3.3, Table 4.1 |',
    '| The timed trial used 30 students from the College of Engineering only | §1.6 |']) {
    assert.ok(lines.includes(line), `missing line: ${line}\n---\n${lines.join('\n')}`);
  }
  // In a final thesis a method is not an answer: O1 shows only what is missing.
  assert.ok(lines.includes('| O1 Develop a web-based enrollment system (EnrollEase) | Partial (method only; no chapter describes the finished system, and §5.1 does not state it) | §3.1 |'));
  assert.ok(lines.some((l) => /^F1 The stated reduction .*72% reduction\. Correct it/.test(l)), 'the fix behind a flagged number is spelled out');
  const at = (prefix) => lines.findIndex((l) => l.startsWith(prefix));
  assert.ok(at('| The timed trial') < at('| Online payment'), 'the limitation in the higher-ranked weak spot comes first');
});

test('the defense card shows a proposal\'s plan, says when there is no contribution, and shrinks to fit one page', { skip: noPython }, () => {
  const fix = read('evals', 'fixtures', 'thesis-map-fix.md');
  const proposal = renderMap(fix.replace('- Version: v1', '- Stage: proposal\n- Version: v1')
    .replace('| Answered by | Where answered |', '| Planned in | Where planned |')
    .replace(/\| PARTIAL \|$/gm, '| PARTLY PLANNED |')
    .replace(/\| G3 \|.*\n/, ''));
  const lines = extract(path.join(proposal.dir, 'defense-card.docx')).stdout.split('\n');
  assert.ok(lines.includes('## Objectives and how you will answer them'));
  assert.ok(lines.some((l) => l.startsWith('| O1 Develop a web-based enrollment system (EnrollEase) | Partly planned Agile Scrum development')),
    'in a proposal the plan is the answer');
  assert.ok(lines.includes('Not stated Your thesis states no contribution. Prepare one sentence: what does your study add that the studies in Chapter 2 do not?'));
  // Ten long objectives: the card keeps eight, clips long cells, and points to the rest.
  const long = 'to determine the level of acceptability of the proposed system in terms of functionality, reliability, usability and efficiency as evaluated by IT experts and end users';
  const rows = Array.from({ length: 10 }, (_, i) => `| O${i + 1} | ${long} | §1.2 | C1 | §4.2 | ANSWERED |`).join('\n');
  const big = renderMap(fix.replace(/\| O1 \|[\s\S]*?\| O4 \|.*\n/, rows + '\n'));
  const text = extract(path.join(big.dir, 'defense-card.docx')).stdout;
  assert.match(text, /\| O8 to determine the level of acceptability of the proposed system in terms… \|/);
  assert.match(text, /And 2 more objectives in thesis-map\.docx\./);
});

test('a pre-defense map and card show the answers so far and the plan for the rest', { skip: noPython }, () => {
  const fix = read('evals', 'fixtures', 'thesis-map-fix.md');
  const pre = renderMap(fix.replace('- Version: v1', '- Stage: pre-defense\n- Version: v1')
    .replace('| O4 | Assess the effect of EnrollEase on registrar staff workload | §1.2 | - | - | NOT ANSWERED |',
      '| O4 | Assess the effect of EnrollEase on registrar staff workload | §1.2 | P1 | §3.7 | PLANNED |')
    .replace('## Limitations', ['## Plan', '| ID | What the thesis says is still to come | Kind | Locator |', '|---|---|---|---|',
      '| P1 | Interviews with 6 registrar staff, April 2027 | timeline | §3.7 |', '', '## Limitations'].join('\n')));
  assert.match(pre.xml, /Pre-defense: objectives with no results yet are traced to the plan\./);
  assert.match(pre.xml, styledRun('15803D', 'Planned'), 'a planned objective in green');
  const lines = extract(path.join(pre.dir, 'defense-card.docx')).stdout.split('\n');
  for (const line of ['## Objectives: the answers so far, and the plan for the rest', '| Objective | Answer or plan | Page |',
    // A result is the answer where there is one; the plan answers an objective with none, and is marked as planned.
    '| O3 Compare enrollment time with the manual process | EnrollEase reduced average enrollment time from 47 to 18 minutes | §4.2, Table 4.2, §5.1 |',
    '| O4 Assess the effect of EnrollEase on registrar staff workload | Planned Interviews with 6 registrar staff, April 2027 | §3.7 |']) {
    assert.ok(lines.includes(line), `missing line: ${line}\n---\n${lines.join('\n')}`);
  }
  assert.ok(lines.some((l) => l.includes('(map v1, pre-defense)')), 'the card says which defense it is for');

  // The revision matrix from a pre-defense says "Pre-defense", not "Pre-defense defense".
  const dir = tmp();
  fs.writeFileSync(path.join(dir, 'revisions.md'), read('skills', 'panelready-revisions', 'templates', 'revisions.md')
    .replace('- Defense: proposal | pre-defense | final', '- Defense: pre-defense')
    .replace('- Date of defense:', '- Date of defense: 2027-02-15'));
  assert.strictEqual(renderIn(dir, RENDER, 'revisions.md').status, 0);
  assert.ok(extract(path.join(dir, 'revisions.docx')).stdout.split('\n').includes('Pre-defense, 2027-02-15'));
});

test('render.py turns the ledger into a progress report: readiness, open fix items and the drill list', { skip: noPython }, () => {
  const dir = tmp();
  fs.writeFileSync(path.join(dir, 'thesis-map.md'), read('evals', 'fixtures', 'thesis-map-fix.md'));
  fs.writeFileSync(path.join(dir, 'ledger.md'), read('examples', 'ledger.sample.md')
    .replace('| Q-C5-scope |', '| Q-C4-fix-time | Ch4 | high | F1, N3, N4, N8 | How much faster is enrollment with EnrollEase? |\n| Q-C5-scope |'));
  const r = renderIn(dir, RENDER_LEDGER, 'ledger.md');
  assert.strictEqual(r.status, 0, r.stderr);
  assert.match(r.stdout, /wrote .*progress-report\.docx/);
  const docx = path.join(dir, 'progress-report.docx');
  const [cmd, args] = PY;
  assert.strictEqual(spawnSync(cmd, [...args, '-c', DUMP_DOCX, docx], { encoding: 'utf8' }).status, 0, 'every part is well-formed XML');
  const lines = extract(docx).stdout.split('\n');
  for (const line of ['# Defense progress report', 'EnrollEase: A Web-Based Enrollment System for Northfield State College',
    'Practice so far: 4 sessions (2026-12-01 to 2026-12-03), 8 answers graded: 5 solid, 1 shaky, 2 failed.', 'Chapters ready: 1 of 5.',
    '| Ch2 | 0 | 0 | 0 | 0 | 0 | Not started |', '| Ch3 | 2 | 1 | 1 | 0 | 0 | Ready |', '| Ch4 | 3 | 0 | 0 | 1 | 2 | Not ready |',
    '# Errors to fix before the defense (1 still open)',
    '| §4.2, Table 4.2 | F1 The stated reduction in enrollment time does not match Table 4.2 | (47 - 18) / 47 = 61.7%, but §4.2 states a 72% reduction | Not practiced yet |',
    '| 1 | Ch4 | Why this baseline and not a stronger one? | High | Failed |',
    '| 2 | Ch4 | Your system is 92% accurate. Accurate against what? | High | Practice again: the thesis changed |',
    '| 6 | Ch5 | Would your results hold on other campuses? | Low | Solid once: needs a second session |']) {
    assert.ok(lines.includes(line), `missing line: ${line}\n---\n${lines.join('\n')}`);
  }
  assert.ok(lines.some((l) => /^Made by PanelReady from ledger\.md and thesis-map\.md on \d{4}-\d{2}-\d{2}\. .*It does not predict the defense\./.test(l)));
});

test('the progress report and the defense card show the defense date from the ledger', { skip: noPython }, () => {
  const dir = tmp();
  fs.writeFileSync(path.join(dir, 'thesis-map.md'), read('evals', 'fixtures', 'thesis-map-fix.md'));
  fs.writeFileSync(path.join(dir, 'ledger.md'), read('examples', 'ledger.sample.md')
    .replace('Chapters: Ch1, Ch2, Ch3, Ch4, Ch5', 'Chapters: Ch1, Ch2, Ch3, Ch4, Ch5\n\n**Defense date:** 2026-12-18'));
  const r = renderIn(dir, RENDER_LEDGER, 'ledger.md', ['--today', '2026-12-17']);
  assert.strictEqual(r.status, 0, r.stderr);
  const lines = extract(path.join(dir, 'progress-report.docx')).stdout.split('\n');
  for (const line of ['Map v1 · 2026-12-17',
    'Defense: Friday 18 December 2026, tomorrow. 3 questions keep a chapter from ready: at least 6 more solid answers, about 6 a day.',
    '| 5 | Ch5 | Would your results hold on other campuses? | Low | Solid once: needs a second session |',
    '| 6 | Ch3 | How many respondents did you have, and how did you arrive at that number? | High | Review: solid 14 days ago |']) {
    assert.ok(lines.includes(line), `missing line: ${line}\n---\n${lines.join('\n')}`);
  }
  assert.ok(lines.includes('Failed first, then no valid answer yet, then shaky, then solid ones not practiced for two weeks; higher severity first.'));
  assert.strictEqual(renderIn(dir, RENDER_LEDGER, 'thesis-map.md').status, 0);
  assert.match(extract(path.join(dir, 'defense-card.docx')).stdout, /^DEFENSE CARD · FRIDAY 18 DECEMBER 2026$/m, 'the card takes the date from the ledger beside the map');
  fs.unlinkSync(path.join(dir, 'ledger.md'));
  assert.strictEqual(renderIn(dir, RENDER_LEDGER, 'thesis-map.md').status, 0);
  assert.match(extract(path.join(dir, 'defense-card.docx')).stdout, /^DEFENSE CARD$/m);
});

test('the progress report says what is missing without a map, and needs readiness.py beside render.py', { skip: noPython }, () => {
  const dir = tmp();
  fs.writeFileSync(path.join(dir, 'ledger.md'), read('skills', 'panelready-ledger', 'templates', 'ledger.md'));
  const r = renderIn(dir, RENDER_LEDGER, 'ledger.md');
  assert.strictEqual(r.status, 0, r.stderr);
  assert.match(r.stderr, /thesis-map\.md not found/);
  const text = extract(path.join(dir, 'progress-report.docx')).stdout;
  assert.match(text, /No answers graded yet/);
  assert.match(text, /No thesis map was found next to the ledger/);
  // The intake skill's copy has no readiness.py next to it: it says so instead of failing with a traceback.
  const intake = renderIn(dir, RENDER, 'ledger.md');
  assert.strictEqual(intake.status, 1);
  assert.match(intake.stderr, /needs readiness\.py in the same folder as render\.py/);
});

test('render.py turns the saved answers into a Word copy: the latest per question, by chapter, flagged if the thesis changed', { skip: noPython }, () => {
  const dir = tmp();
  const section = (qid, ch, sev, q, session, answer) =>
    `## ${qid}\n- Chapter: ${ch}\n- Severity: ${sev}\n- Question: ${q}\n- Session: ${session}\n- Answer: ${answer}\n\n`;
  fs.writeFileSync(path.join(dir, 'answers.md'), '# Your Answers\n\nYour own words.\n\n' +
    section('Q-time', 'Ch4', 'high', 'How much faster is it?', '2026-11-20-a', 'An older answer that is replaced.') +
    section('Q-size', 'Ch3', 'high', 'How many respondents, and why that many?', '2026-12-01-a',
      "Slovin's formula, po, at 5% on 168 students <so> 118.\n\nKasi yun ang required ng college namin.") +
    section('Q-time', 'Ch4', 'high', 'How much faster is it?', '2026-11-29-a', 'From 47 minutes down to 18.'));
  fs.writeFileSync(path.join(dir, 'ledger.md'), 'Chapters: Ch3, Ch4\n\n' + BANK +
    '| Q-size | Ch3 | high | M1 | size? |\n| Q-time | Ch4 | high | N4 | time? |\n\n' + LOG8 + [
    '| Q-size | Ch3 | high | size | 2026-12-01-a | SOLID | - | |',
    '| Q-time | Ch4 | high | time | 2026-11-29-a | SOLID | - | |',
    '| Q-time | Ch4 | high | N4 changed 18 -> 21 min | map-v2 | RESET | | |',
  ].join('\n') + '\n');
  const r = renderIn(dir, RENDER_LEDGER, 'answers.md');
  assert.strictEqual(r.status, 0, r.stderr);
  assert.match(r.stdout, /answers\.docx/);
  const [cmd, args] = PY;
  const dump = spawnSync(cmd, [...args, '-c', DUMP_DOCX, path.join(dir, 'answers.docx')], { encoding: 'utf8' });
  assert.strictEqual(dump.status, 0, dump.stderr);
  const text = dump.stdout.replace(/<[^>]+>/g, '');
  assert.ok(text.indexOf('Chapter 3') < text.indexOf('Chapter 4'), 'sorted by chapter');
  assert.match(text, /Slovin's formula, po, at 5% on 168 students &lt;so&gt; 118\./, 'their own words, escaped');
  assert.match(text, /Kasi yun ang required ng college namin\./);
  assert.match(text, /From 47 minutes down to 18\./);
  assert.doesNotMatch(text, /An older answer/, 'only the latest answer to a question');
  assert.match(text, /Check again.*The thesis changed under this question after you gave this answer/);
  assert.strictEqual((text.match(/Check again/g) || []).length, 1, 'only the answer given before the reset');
});

test('the mock panel never reads the saved answers, and the answers part ships to chat apps', () => {
  assert.match(read('skills', 'panelready-spar', 'SKILL.md'), /Never read `\.defense\/answers\.md`/);
  assert.match(read('skills', 'panelready-check', 'SKILL.md'), /read `parts\/answers\.md`/);
  const part = read('skills', 'panelready-check', 'parts', 'answers.md');
  assert.match(part, /Do not correct, shorten or improve it/);
  assert.match(part, /Save nothing for a `SHAKY` or `FAILED` answer/);
  assert.match(read('chat', 'panelready-answers.md'), /## panelready-check/);
});

// ---- stats.py ----

const STATS = path.join(ROOT, 'skills', 'panelready-intake', 'scripts', 'stats.py');

function stats(args) {
  const [cmd, pyArgs] = PY;
  const r = spawnSync(cmd, [...pyArgs, STATS, ...args], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  return r.stdout.replace(/\r\n/g, '\n');
}

test('stats.py recomputes p for t, F, r, chi-square and z, allowing for rounding', { skip: noPython }, () => {
  // Reference values from scipy: t(28) = 2.10 gives p = .0449, F(2, 57) = 3.40 gives .0403.
  const out = stats(['Table 4.3: t(28) = 2.10, p = .045', 'F(2, 57) = 3.40, p = .040', 'p. 41: χ²(3, N = 120) = 9.10, p = .028',
    'r(48) = .32, p = .023', 'z = 1.96, p = .05', 'Table 4.5: t = 2.10, df = 58, p-value = .040', 'F(1, 98) = 0.85, p > .05']);
  assert.match(out, /^OK +Table 4\.3: t\(28\) = 2\.10, p = \.045 +\[recomputed p = \.0444 to \.0453 \(two-tailed\)\]$/m);
  assert.match(out, /^OK +F\(2, 57\) = 3\.40, p = \.040 +\[recomputed p = \.0401 to \.0405 \(upper tail\)\]$/m);
  assert.match(out, /^OK +p\. 41: χ²\(3, N = 120\)/m, 'reads chi-square with N, and prints any characters');
  assert.match(out, /^OK +Table 4\.5: t = 2\.10, df = 58/m, 'reads a separate df');
  assert.match(out, /Checked 7: 7 OK$/m);
});

test('stats.py flags results that do not fit, and says why', { skip: noPython }, () => {
  const out = stats(['t(58) = 1.20, p = .03', 't(30) = 1.80, p < .05', 't(40) = 2.10, p = .032', 'r(30) = 1.20, p = .01',
    'chi-square(2) = 4.20, p < .05', 't(28) = −3.50, p = .000', 't = 2.1, p = .04', 'M = 3.45, SD = 0.5']);
  assert.match(out, /^DECISION FLIPS +t\(58\) = 1\.20, p = \.03 +\[recomputed p = \.2331 to \.2370 \(two-tailed\); reported as significant at alpha 0\.05, but it is not\]$/m);
  assert.match(out, /^ONE-TAILED\? +t\(30\) = 1\.80, p < \.05 .*fits a one-tailed test/m);
  assert.match(out, /^INCONSISTENT +t\(40\) = 2\.10, p = \.032 +\[recomputed p = \.0416 to \.0425/m, 'same side of .05, but the wrong p');
  assert.match(out, /^IMPOSSIBLE +r\(30\) = 1\.20.*r cannot be beyond -1 or 1/m);
  assert.match(out, /^DECISION FLIPS +chi-square\(2\) = 4\.20/m);
  assert.match(out, /^INCONSISTENT +t\(28\) = −3\.50, p = \.000 +\[recomputed p = \.0016/m, 'SPSS .000 means below .0005');
  assert.match(out, /^UNREADABLE +t = 2\.1, p = \.04 +\[give the degrees of freedom/m);
  assert.match(out, /^UNREADABLE +M = 3\.45, SD = 0\.5 +\[no test result/m);
});

test('stats.py reads a file of results and uses the alpha it is given', { skip: noPython }, () => {
  const file = path.join(tmp(), 'results.txt');
  fs.writeFileSync(file, '﻿p. 44: t(28) = 2.10, p = .008\n\n');
  assert.match(stats(['-f', file]), /^INCONSISTENT +p\. 44/m, 'both significant at .05');
  assert.match(stats(['-f', file, '--alpha', '.01']), /^DECISION FLIPS +p\. 44.*at alpha 0\.01, but it is not/m);
});

test('stats.py recomputes a feasibility study\'s NPV, IRR, payback, ROI and break-even point', { skip: noPython }, () => {
  // At 12%: 420,000/1.12 + 480,000/1.12^2 + 520,000/1.12^3 + 560,000/1.12^4 + 600,000/1.12^5 = 1,824,125.03, less 1,500,000.
  const flows = 'flows = -1,500,000; 420,000; 480,000; 520,000; 560,000; 600,000; rate = 12%';
  const out = stats([`Table 6.9: ${flows}; NPV = 324,125; IRR = 19.9%; payback = 3 years and 2 months; discounted payback = 4.1 years`,
    'p. 88: investment = P1,500,000, flows = 420,000; 480,000; 520,000; 560,000; 600,000, rate = 12%, NPV = 289,395',
    `p. 89: ${flows}; NPV = 1,824,125`, `p. 90: ${flows}; NPV = (25,000); IRR = 10%`, `p. 91: ${flows}; payback = 2.91 years`,
    'p. 92: flows = -1,500,000; 100,000; 100,000; payback = 3 years', 'flows = -100; -50; IRR = 5%', 'NPV = 324,125',
    'Table 6.12: ROI = 16.7%, net income = 250,000, investment = 1,500,000', 'Table 6.13: BEP = 10,000 units, fixed costs = 600,000, price = 150, variable cost = 90',
    'BEP in sales = P1,500,000, fixed costs = 600,000, price = 150, variable cost = 90', 'BEP = 9,000 units, fixed costs = 600,000, price = 150, variable cost = 90',
    'BEP = 5,000, fixed costs = 600,000, price = 80, variable cost = 90']);
  assert.match(out, /^OK +Table 6\.9: NPV = 324,125 +\[NPV at 12% = 324,125\.03 \(year 0 not discounted\)\]$/m);
  assert.match(out, /^OK +Table 6\.9: IRR = 19\.9% +\[IRR = 19\.87% \(NPV is 0 at that rate\)\]$/m);
  assert.match(out, /^OK +Table 6\.9: payback = 3 years and 2 months +\[payback = 3\.14 years \(3 years and 1\.7 months\)\]$/m);
  assert.match(out, /^OK +Table 6\.9: discounted payback = 4\.1 years +\[discounted payback = 4\.05 years/m);
  assert.match(out, /^INCONSISTENT +p\. 88: NPV = 289,395 .*fits only if year 0 was discounted too, as Excel's NPV\(\) does/m, 'the investment can be given apart');
  assert.match(out, /^INCONSISTENT +p\. 89: NPV = 1,824,125 .*the present value of the inflows alone, before the investment is subtracted\]$/m);
  assert.match(out, /^DECISION FLIPS +p\. 90: NPV = \(25,000\) .*; reported as negative, but the recomputed NPV is positive\]$/m);
  assert.match(out, /^DECISION FLIPS +p\. 90: IRR = 10% .*; reported below the 12% rate, but the recomputed IRR is above it\]$/m);
  assert.match(out, /^INCONSISTENT +p\. 91: payback = 2\.91 years .*the investment divided by the average yearly inflow, right only when the inflows are equal\]$/m);
  assert.match(out, /^IMPOSSIBLE +p\. 92: payback = 3 years +\[the cash flows never recover the investment within the 2 years given\]$/m);
  assert.match(out, /^IMPOSSIBLE +IRR = 5% +\[the cash flows never change sign, so they have no IRR\]$/m);
  assert.match(out, /^UNREADABLE +NPV = 324,125 +\[give the cash flows from year 0/m);
  assert.match(out, /^OK +Table 6\.12: ROI = 16\.7% +\[ROI = 250,000\.00 \/ 1,500,000\.00 = 16\.67%\]$/m);
  assert.match(out, /^OK +Table 6\.13: BEP = 10,000 units +\[BEP = 600,000\.00 \/ \(150\.00 - 90\.00\) = 10,000\.00 units, or 1,500,000\.00 in sales\]$/m);
  assert.match(out, /^OK +BEP in sales = P1,500,000 /m);
  assert.match(out, /^INCONSISTENT +BEP = 9,000 units /m);
  assert.match(out, /^IMPOSSIBLE +BEP = 5,000 +\[the price does not cover the variable cost/m);
  assert.match(out, /^Checked 17: 2 DECISION FLIPS, 3 IMPOSSIBLE, 4 INCONSISTENT, 7 OK, 1 UNREADABLE$/m);
});

test('stats.py recomputes a Slovin sample size from N and e', { skip: noPython }, () => {
  // 168 / (1 + 168 x .05^2) = 118.31; 1250 / (1 + 1250 x .05^2) = 303.03; 400 / (1 + 400 x .05^2) = 200 exactly.
  const out = stats(['§3.3: Slovin N = 168, e = 5%, n = 118', 'Slovin N = 168, e = .05, n = 119', "Yamane's formula: N = 1,250, e = 0.05, n = 303",
    'Slovin N = 400, e = 5, n = 200', 'p. 23: Slovin N = 168, e = 5%, n = 100', 'Slovin N = 168, e = 5%, n = 150', 'Slovin N = 400, e = .05, n = 201',
    'Slovin N = 100, e = 5%, n = 120', 'Slovin N = 168, e = 120%, n = 50', 'Slovin N = 168, n = 118', 'Slovin N = 168, e = 5%, n = 118.31']);
  assert.match(out, /^OK +§3\.3: Slovin N = 168, e = 5%, n = 118 +\[N \/ \(1 \+ N e²\) = 168 \/ \(1 \+ 168 × 0\.05²\) = 118\.31 \(118 or 119\)\]$/m);
  assert.match(out, /^OK +Slovin N = 168, e = \.05, n = 119 /m, 'rounding up is fine');
  assert.match(out, /^OK +Yamane's formula: N = 1,250, e = 0\.05, n = 303 .*= 303\.03 \(303 or 304\)/m, 'Yamane, and a thousands separator');
  assert.match(out, /^OK +Slovin N = 400, e = 5, n = 200 .*= 200\]$/m, 'e = 5 means 5%, and an exact result is not pushed up to 201');
  assert.match(out, /^BELOW FORMULA +p\. 23: .*; the reported 100 is smaller\]$/m);
  assert.match(out, /^ABOVE FORMULA +Slovin N = 168, e = 5%, n = 150 .*right only if the thesis took the formula's result as a minimum/m);
  assert.match(out, /^ABOVE FORMULA +Slovin N = 400, e = \.05, n = 201 /m);
  assert.match(out, /^IMPOSSIBLE +Slovin N = 100, e = 5%, n = 120 +\[the sample n is larger than the population N\]$/m);
  assert.match(out, /^IMPOSSIBLE +Slovin N = 168, e = 120%, n = 50 +\[the margin of error must be between 0 and 100%\]$/m);
  assert.match(out, /^UNREADABLE +Slovin N = 168, n = 118 +\[give e, e\.g\./m);
  assert.match(out, /^OK +Slovin N = 168, e = 5%, n = 118\.31 /m, 'a sample given with decimals');
  assert.match(out, /^Checked 11: 2 ABOVE FORMULA, 1 BELOW FORMULA, 2 IMPOSSIBLE, 5 OK, 1 UNREADABLE$/m);
});

// ---- refs.py ----

const REFS = path.join(ROOT, 'skills', 'panelready-intake', 'scripts', 'refs.py');

function refs(args) {
  const [cmd, pyArgs] = PY;
  const r = spawnSync(cmd, [...pyArgs, REFS, ...args], { encoding: 'utf8' });
  return { ...r, stdout: r.stdout.replace(/\r\n/g, '\n') };
}

test('refs.py checks author-date citations in a Word thesis against its reference list', { skip: noPython }, () => {
  const file = path.join(tmp(), 'thesis.md');
  fs.writeFileSync(file, [
    '# thesis.docx', '', '# Chapter 2: Review of Related Literature', '', '## 2.1 Related Studies', '',
    'Online enrollment cuts queues (Santos, 2019; Cruz & Reyes, 2020). Mendoza et al. (2021) saw no change. ' +
    'According to dela Cruz (2018), students prefer mobile access.', '',
    'The Philippine Statistics Authority (PSA, 2020) reports the data, and later figures agree (PSA, 2020; see also Garcia, 2018). ' +
    'It began early (Lopez, 2017, as cited in Tan, 2019). Data privacy follows Republic Act No. 10173 (2012). ' +
    "Santos's (2019) study and Villareal (n.d.) agree (Bautista, 2015, p. 12).", '',
    '# REFERENCES', '',
    'Bautista, R. (2015). Old systems. Journal of Things, 2(1), 1-10.', '',
    'Cruz, M., & Reyes, A. (2020). Queues in Philippine colleges. Education Review, 5(2), 33-45.', '',
    'De la Cruz, A. (2018). Mobile access among students. Manila: Rex.', '',
    'Mendoza, L., Ramos, P., & Uy, K. (2020). Enrollment and change. Asian Journal, 9, 1-12.', '',
    'Philippine Statistics Authority. (2020). Enrollment statistics 2020. https://psa.gov.ph', '',
    'Santos, J. P. (2019). Online enrollment. Journal of IT, 3(1), 10-20.', '',
    'Tan, H. (2019). History of enrollment systems. Quezon City: UP Press.', '',
    'Villanueva, R. (2005). Teacher workload. Manila: Rex.', '',
    'Villareal, D. (n.d.). Notes on systems. https://example.org', '',
    '# APPENDICES', '', '## Appendix A', '', 'Survey item (Fake, 2001)', ''].join('\n'));
  const { status, stdout } = refs([file, '--year', '2026']);
  assert.strictEqual(status, 0);
  assert.match(stdout, /^Citations: author-date\. 9 sources cited in the text, 9 references listed\.$/m);
  assert.match(stdout, /not in the references .*\(1\):\n {2}Garcia \(2018\) {2}2\.1 Related Studies {2}".*see also Garcia, 2018/);
  assert.match(stdout, /Year differs from the references \(1\):\n {2}Mendoza et al\. \(2021\) .* the references have: Mendoza, L\., Ramos, P\., & Uy, K \(2020\)/);
  assert.match(stdout, /never cited .*\(1\):\n {2}Villanueva, R\. \(2005\)/, 'Mendoza is reported once, as a differing year');
  assert.doesNotMatch(stdout, /^ {2}(Lopez|Fake|Republic|PSA|Cruz|dela|Santos|Villareal|Bautista)\b/m,
    'as-cited-in, appendices, laws, acronyms, dela Cruz, possessives and n.d. all resolve');
  assert.match(stdout, /from 2021 on \(last 5 years\): 0 \(0%\)\n {2}from 2016 on \(last 10 years\): 6 \(75%\)\n {2}median 2019, oldest 2005/);
});

test('refs.py rebuilds wrapped PDF entries and gives printed pages, from a split folder', { skip: noPython }, () => {
  const dir = tmp();
  fs.writeFileSync(path.join(dir, 'index.md'), '# thesis.pdf (split)\n');
  fs.writeFileSync(path.join(dir, '01-chapter-ii.md'), ['[p. 12 · PDF page 24]', '', '# CHAPTER II: REVIEW', '',
    'Online enrollment cuts queues (Santos, 2019; Cruz & Reyes,', '2020). Mendoza et al. (2020) saw no change, and Garcia (2018)',
    'agrees with De la Cruz (2018).', '', '[p. 13 · PDF page 25]', '', 'The trend continues (Aquino, 2022).', ''].join('\n'));
  fs.writeFileSync(path.join(dir, '02-references.md'), ['[p. 60 · PDF page 72]', '', '# REFERENCES', '',
    'Cruz, M., & Reyes, A. (2020). Queues in Philippine colleges.', 'Education Review, 5(2), 33-45.',
    'De la Cruz, A. (2018). Mobile access among students.', 'Manila, Philippines: Rex Book Store.',
    'Mendoza, L., Ramos, P., Uy, K., Lim, S., Go, T., &', 'Chua, W. (2020). Enrollment and change. Asian Journal, 9,', '1-12.',
    'Santos, J. P. (2019). Online enrollment. Journal of IT,', '', '[p. 61 · PDF page 73]', '', '3(1), 10-20.',
    'Department of Education. (1998). Old memo on enrollment.', 'Aquino, B. (2022). Recent study. https://doi.org/10.1/abc', ''].join('\n'));
  const { status, stdout } = refs([dir, '--year', '2026']);
  assert.strictEqual(status, 0);
  assert.match(stdout, /6 references listed/, 'six entries, however their lines wrap');
  assert.match(stdout, /not in the references .*\(1\):\n {2}Garcia \(2018\) {2}p\. 12 /);
  assert.doesNotMatch(stdout, /Year differs/);
  assert.match(stdout, /never cited .*\(1\):\n {2}Department of Education\. \(1998\)/);
});

test('refs.py checks numbered citations, ranges included, and skips ranges of values', { skip: noPython }, () => {
  const file = path.join(tmp(), 'thesis.md');
  fs.writeFileSync(file, ['# thesis.docx', '', '## 2.1 Sensors', '',
    'Low-power sensing is well studied [1], [2]. Several boards exist [3]–[5], and [9] reports one. ' +
    'Timing follows [6, p. 4]. Pixel values lie in [0, 255].', '', '# References', '',
    '[1] J. Santos and M. Cruz, "Low-power sensing," IEEE Sensors J., vol. 3, pp. 1–9, 2019.', '',
    '[2] A. Reyes, "Battery life," in Proc. ICCE, 2021, pp. 4–7.', '', '[3] B. Lim, Embedded Boards. Manila: Rex, 2015.', '',
    '[4] C. Go, "Boards," 2016.', '', '[5] D. Chua, "More boards," 2017.', '', '[6] Espressif, "ESP32 datasheet," 2023.', '',
    '[7] E. Tan, "Unused," 2010.', '', '# Appendices', '', 'int x = arr[8];', ''].join('\n'));
  const { status, stdout } = refs([file, '--year', '2026']);
  assert.strictEqual(status, 0);
  assert.match(stdout, /^Citations: numbered\. 7 references, 6 cited in the text\.$/m);
  assert.match(stdout, /not in the references \(1\):\n {2}\[9\] {2}2\.1 Sensors/);
  assert.match(stdout, /never cited \(1\):\n {2}\[7\] E\. Tan/);
  assert.doesNotMatch(stdout, /\[255\]|\[8\]/, 'a range of values and code in the appendices are not citations');
});

test('refs.py reads Filipino and non-Latin citations', { skip: noPython }, () => {
  const file = path.join(tmp(), 'thesis.md');
  fs.writeFileSync(file, ['# thesis.docx', '', '## 2.1 Kaugnay na Pag-aaral', '',
    'Mas gusto ng mga estudyante ang online (Reyes at iba pa, 2021). Ayon kina Reyes at Cruz (2021), mas mabilis ito. ' +
    'Pumayag ang mga guro (Mendoza, 2020, na sinipi sa Garcia, 2020). Иванов (2015) and 王小明 (2018) agree.', '',
    '# References', '',
    'Garcia, A. (2020). Teachers and enrollment.', '',
    'Reyes, A., & Cruz, B. (2021). Online enrollment.', '',
    'Иванов, И. И. (2015). Затраты.', '',
    '王小明. (2018). 标题.', ''].join('\n'));
  const { status, stdout } = refs([file, '--year', '2026']);
  assert.strictEqual(status, 0);
  assert.match(stdout, /^Citations: author-date\. 4 sources cited in the text, 4 references listed\.$/m);
  assert.doesNotMatch(stdout, /not in the references|never cited|Year differs/,
    '"at iba pa", "Reyes at Cruz", "na sinipi sa", Cyrillic and Chinese names all resolve');
});

test('refs.py tells two works by one author in one year apart: 2021a and 2021b', { skip: noPython }, () => {
  const file = path.join(tmp(), 'thesis.md');
  fs.writeFileSync(file, ['# thesis.docx', '', '## 2.1 Related Studies', '',
    'Online systems help (Garcia, 2021a). Registrars agree (Santos, 2019b). Cruz (2020) said so, and so did Lim (2018c).', '',
    '# References', '',
    'Cruz, M. (2020a). Slow enrollment. Journal.', '', 'Cruz, M. (2020b). Fast enrollment. Journal.', '',
    'Garcia, L. (2021a). Online systems. Journal.', '', 'Garcia, L. (2021b). Registrars at work. Journal.', '',
    'Lim, T. (2018a). Queues. Journal.', '', 'Lim, T. (2018b). Lines. Journal.', '',
    'Santos, J. (2019). Online enrollment. Journal.', ''].join('\n'));
  const { status, stdout } = refs([file, '--year', '2026']);
  assert.strictEqual(status, 0);
  assert.match(stdout, /never cited .*\(1\):\n {2}Garcia, L\. \(2021b\)/, 'citing 2021a does not count for 2021b');
  assert.match(stdout, /Year differs from the references \(2\):\n {2}Cruz \(2020\) .* references have: Cruz, M \(2020a\); Cruz, M \(2020b\)\n {2}Lim \(2018c\) .* references have: Lim, T \(2018a\); Lim, T \(2018b\)/);
  assert.doesNotMatch(stdout, /Santos/, '"Santos (2019b)" for the one Santos (2019) entry is the same work');
});

test('refs.py finds a reference list headed in Filipino, and ends it at the appendices', { skip: noPython }, () => {
  const file = path.join(tmp(), 'thesis.md');
  fs.writeFileSync(file, ['# thesis.docx', '', '## Kabanata 2', '',
    'Mabilis ang online enrollment (Santos, 2019). Ayon kay Cruz (2020), tama ito.', '',
    '# Mga Sanggunian', '',
    'Cruz, B. (2020). Isang pag-aaral.', '',
    'Santos, J. (2019). Enrollment.', '',
    '## Apendiks A', '', 'Talatanungan (Fake, 2001)', '',
    '## Talambuhay ng Mananaliksik', '', 'Ipinanganak sa Batac (Ilocos, 1999).', ''].join('\n'));
  const { status, stdout } = refs([file, '--year', '2026']);
  assert.strictEqual(status, 0);
  assert.match(stdout, /^Citations: author-date\. 2 sources cited in the text, 2 references listed\.$/m,
    'the appendix and the biography are not references');
  const code = 'import sys; sys.path.insert(0, sys.argv[1]); from extract import pdf_heading_level as h\n' +
    'cases = [("TALASANGGUNIAN",1),("MGA SANGGUNIAN",1),("BIBLIOGRAPIYA",1),("MGA APENDIKS",1),("APENDIKS A",2),' +
    '("DAHONG-DAGDAG C",2),("Apendiks ang talatanungan na ginamit",0)]\n' +
    'bad = [c for c in cases if h(c[0]) != c[1]]\nprint(bad); sys.exit(1 if bad else 0)';
  const [cmd, pyArgs] = PY;
  const r = spawnSync(cmd, [...pyArgs, '-c', code, path.dirname(EXTRACT)], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stdout + r.stderr);
});

test('refs.py says when there is no reference list', { skip: noPython }, () => {
  const file = path.join(tmp(), 'thesis.md');
  fs.writeFileSync(file, '# thesis.docx\n\nNo list here (Santos, 2019).\n');
  const r = refs([file]);
  assert.strictEqual(r.status, 1);
  assert.match(r.stderr, /No reference list found.*--refs/);
});

// ---- talk.py ----

const TALK = path.join(ROOT, 'skills', 'panelready-slides', 'scripts', 'talk.py');
const say = (n) => Array(n).fill('word').join(' ');

function talk(text, args = [], name = 'talk.md') {
  const file = path.join(tmp(), name);
  fs.writeFileSync(file, text);
  const [cmd, pyArgs] = PY;
  const r = spawnSync(cmd, [...pyArgs, TALK, file, ...args], { encoding: 'utf8' });
  return { ...r, stdout: (r.stdout || '').replace(/\r\n/g, '\n') };
}

const TALK_SCRIPT = `# My defense script\n\n[Slide 1]\n\n[Slide 2]\n${say(130)}\n\nSlide 3: Background\n${say(390)}\n\n## Slide 4\n${say(130)}\n\nSlide 6\n${say(65)}\n`;

test('talk.py times a script slide by slide against the limit, and flags long and silent slides', { skip: noPython }, () => {
  const r = talk(TALK_SCRIPT, ['--limit', '5']);
  assert.strictEqual(r.status, 0, r.stderr);
  const out = r.stdout;
  assert.match(out, /^Talk: 715 words, 5:30\. Time estimated from the words at 130 words a minute\.\nLimit: 5:00, so 0:30 over \(10%\)\.\n/,
    'headings and slide titles are not counted as spoken');
  assert.match(out, /\nSlide +Words +Time +Share\n1 +0 +0:00 +0%\n2 +130 +1:00 +18%\n3 +390 +3:00 +55%\n4 +130 +1:00 +18%\n6 +65 +0:30 +9%\n/);
  assert.match(out, /OVER LIMIT +0:30 over the 5:00 limit: cut about \d+ words/);
  assert.match(out, /LONG SLIDE +slide 3 takes 3:00, 55% of the talk/);
  assert.match(out, /NO WORDS +slides 1, 5 \(fine for a title or closing slide\)/);
  assert.match(talk(TALK_SCRIPT, ['--limit', '6']).stdout, /NEAR LIMIT +5:30 of the 6:00 limit/);
  assert.match(talk(TALK_SCRIPT, ['--took', '7:00']).stdout, /at your read-through's pace: 715 words in 7:00 is 102 words a minute\.\nNo time limit given/);
  // A marker followed by a sentence is spoken; one followed by a short title is not.
  const spoken = talk('Slide 1: Good morning, panel. We are the EnrollEase team.\nSlide 2 shows our objectives and how we answered them\n').stdout;
  assert.match(spoken, /\n1 +8 +/);
  assert.match(spoken, /\n2 +8 +/);
});

test('talk.py counts only the speaker notes of a converted deck', { skip: noPython }, () => {
  const r = talk(read('evals', 'fixtures', 'slides.md'), ['--limit', '5']);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.match(r.stdout, /^Talk: 10 words, 0:05\. .*Only the speaker notes are counted/);
  assert.match(r.stdout, /\n5 +10 +0:05 +100%\n/);
  assert.match(r.stdout, /NO WORDS +slides 1, 2, 3, 4/);
});

test('talk.py takes the real time from a transcript, follows "next slide" cues, and flags fast slides', { skip: noPython }, () => {
  const vtt = ['WEBVTT', '', '1', '00:00:00.000 --> 00:00:30.000', `<v Ana Santos>Good morning panel. ${say(60)}</v>`, '',
    '2', '00:00:30.000 --> 00:01:00.000', `<v Ana Santos>${say(40)} Next slide, please. ${say(20)}</v>`, '',
    '3', '00:01:00.000 --> 00:01:20.000', `<v Ana Santos>On the next slide you will see ${say(54)}. Let us go to the next slide. ${say(30)}</v>`, ''].join('\n');
  const r = talk(vtt, ['--limit', '1', '--wpm', '100'], 'talk.vtt');
  assert.strictEqual(r.status, 0, r.stderr);
  const out = r.stdout;
  assert.match(out, /^Talk: 219 words, 1:20\. Time from the transcript's timestamps: 164 words a minute overall\. \(--wpm and --took are not used/);
  assert.match(out, /\nSlide +Words +Time +Share +Pace\n1 +103 +0:50 +62% +124 wpm\n2 +86 +0:24 +30% +217 wpm\n3 +30 +0:06 +8% +288 wpm\n/,
    '"on the next slide" is not a cue; "go to the next slide" is; the speaker tag is not counted');
  assert.match(out, /OVER LIMIT +0:20 over the 1:00 limit/);
  assert.match(out, /FAST +slide 2 at 217 words a minute/);
  assert.match(out, /FAST +164 words a minute overall/);
  // A speaker name and the time on their own line, as some apps write a transcript.
  const otter = talk(`Speaker 1  0:00\n${say(100)}\n\nSpeaker 1  1:00\n[next slide] ${say(100)}\n\nSpeaker 2  2:00\nWe finished at 10:30\n`, [], 'talk.txt');
  assert.match(otter.stdout, /\n1 +100 +1:00 +49% +100 wpm\n2 +105 +1:03 +51% +100 wpm\n/);
});

test('talk.py says when a talk has no slide markers or no words, and asks for a converted file', { skip: noPython }, () => {
  assert.match(talk('Just some talk with no markers at all, about the study.\n').stdout, /No slide markers found, so only the total is shown/);
  const empty = talk('\n\n');
  assert.strictEqual(empty.status, 1);
  assert.match(empty.stdout, /No spoken words found/);
  const docx = talk('not really', [], 'script.docx');
  assert.strictEqual(docx.status, 1);
  assert.match(docx.stderr, /convert it first with extract\.py/);
  assert.match(talk(TALK_SCRIPT, ['--limit', 'soon']).stderr, /give minutes, e\.g\. 15/);
});
