'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const { buildChatBundle, skillNames } = require('../cli/panelready.js');
const { SHARED } = require('../tools/build.js');

const ROOT = path.resolve(__dirname, '..');
const CLI = path.join(ROOT, 'cli', 'panelready.js');
const SCRIPT = path.join(ROOT, 'skills', 'panelready-ledger', 'scripts', 'readiness.py');
const EXTRACT = path.join(ROOT, 'skills', 'panelready-intake', 'scripts', 'extract.py');
const SKILLS = ['panelready-check', 'panelready-intake', 'panelready-ledger', 'panelready-slides', 'panelready-spar', 'panelready-team'];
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

test('shared scripts are copied into every skill that uses them (run: npm run build)', () => {
  for (const [src, copies] of Object.entries(SHARED)) {
    for (const dest of copies) assert.strictEqual(read(dest), read(src), `${dest} differs from ${src}`);
  }
});

test('committed chat bundle is up to date (run: npm run build)', () => {
  assert.strictEqual(read('chat', 'panelready.md'), buildChatBundle());
  assert.strictEqual(read('chat', 'readiness.py'), read('skills', 'panelready-ledger', 'scripts', 'readiness.py'));
  assert.strictEqual(read('chat', 'extract.py'), read('skills', 'panelready-intake', 'scripts', 'extract.py'));
  assert.strictEqual(read('chat', 'render.py'), read('skills', 'panelready-intake', 'scripts', 'render.py'));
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
  assert.deepStrictEqual(fs.readdirSync(out).sort(), ['INSTRUCTIONS.md', 'extract.py', 'panelready.md', 'readiness.py', 'render.py']);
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
  assert.match(out, /Ch4 +2 +0 +0 +1 +1 +0  NOT READY/);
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

test('readiness.py prints any characters on Windows, and reads an escaped pipe and a BOM', { skip: noPython }, () => {
  // The output is piped, as when an agent runs it; on Windows a pipe defaults to a code page without "→".
  const bank = '﻿' + BANK + '| Q-x | Ch4 | high | N4 | 120 \\| 118: which one? |\n\n';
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

function renderMap(mapText) {
  const dir = tmp();
  const mapFile = path.join(dir, 'thesis-map.md');
  fs.writeFileSync(mapFile, mapText);
  const [cmd, args] = PY;
  const r = spawnSync(cmd, [...args, RENDER, mapFile], { encoding: 'utf8' });
  assert.strictEqual(r.status, 0, r.stderr);
  return fs.readFileSync(path.join(dir, 'thesis-map.html'), 'utf8');
}

test('render.py turns a thesis map into one self-contained page, key sections first', { skip: noPython }, () => {
  const page = renderMap(read('evals', 'fixtures', 'thesis-map.md'));
  assert.match(page, /^<!doctype html>/);
  assert.match(page, /<h1>EnrollEase: A Web-Based Enrollment System for Northfield State College<\/h1>/);
  assert.match(page, /<span class="status partial">Partial<\/span>/);
  assert.match(page, /<span class="status no">Not answered<\/span>/);
  assert.ok(page.indexOf('<h2>Objectives</h2>') < page.indexOf('Weak spots the panel'), 'objectives come before weak spots');
  assert.ok(page.indexOf('Weak spots the panel') < page.indexOf('<summary>Claims'), 'reference tables come last');
  assert.match(page, /<td class="loc" data-label="Locator">§1\.2<\/td>/, 'page locator sits in the margin column');
  assert.doesNotMatch(page, /<link|<script src|@import|https?:\/\//, 'no external resources');
});

test('render.py shows fixes and severities, hides template rows, and escapes HTML', { skip: noPython }, () => {
  const template = read('skills', 'panelready-intake', 'templates', 'thesis-map.md');
  const blank = renderMap(template);
  assert.doesNotMatch(blank, /the arithmetic, or both statements/, 'template example rows are hidden');
  const filled = template
    .replace('| F1 | | (the arithmetic, or both statements) | | |', '| F1 | Grand mean misstated | 20.48 / 5 = 4.10, not 4.26 | p. 43 | N10 |')
    .replace('| C1 | | | | |', '| C1 | Uses <script>alert(1)</script> & more | p. 2 | x | "shows" |');
  const page = renderMap(filled);
  assert.match(page, /<section class="fix"><h2>Fix before the defense<\/h2>/);
  assert.match(page, /Grand mean misstated/);
  assert.match(page, /<span class="sev high">High<\/span>/);
  assert.match(page, /Uses &lt;script&gt;alert\(1\)&lt;\/script&gt; &amp; more/);
  assert.doesNotMatch(page, /<script>alert/);
});

test('render.py marks status only in the Status column, and keeps an escaped pipe in its cell', { skip: noPython }, () => {
  const template = read('skills', 'panelready-intake', 'templates', 'thesis-map.md');
  const page = renderMap(template
    .replace('| C1 | | | | |', '| C1 | Users enroll faster | p. 40 | Partially, Table 4.2 | suggests |')
    .replace('| N1 | | | | |', '| N1 | 120 \\| 118 | respondents | sample size | §3.3 |'));
  assert.match(page, /<td data-label="Evidence offered">Partially, Table 4\.2<\/td>/);
  assert.doesNotMatch(page, /class="status/);
  assert.match(page, /<td data-label="Value">120 \| 118<\/td>/);
  assert.doesNotMatch(page, /<p>-<\/p>/, 'the empty Gaps item is not shown as a dash');
});
