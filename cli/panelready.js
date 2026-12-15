#!/usr/bin/env node
'use strict';
// PanelReady installer. Zero dependencies, Node 18+.
//   npx panelready install [--agent <id,...>] [--global] [--dir <path>] [--force]
//   npx panelready chat [--out <dir>]
//   npx panelready agents | doctor | help

const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const SKILLS_DIR = path.join(ROOT, 'skills');
const COMMANDS_DIR = path.join(ROOT, 'commands');
const CHAT_DIR = path.join(ROOT, 'chat');
const READINESS = path.join(SKILLS_DIR, 'panelready-ledger', 'scripts', 'readiness.py');
const EXTRACT = path.join(SKILLS_DIR, 'panelready-intake', 'scripts', 'extract.py');
const RENDER = path.join(SKILLS_DIR, 'panelready-intake', 'scripts', 'render.py');
const STATS = path.join(SKILLS_DIR, 'panelready-intake', 'scripts', 'stats.py');
const REFS = path.join(SKILLS_DIR, 'panelready-intake', 'scripts', 'refs.py');
const TALK = path.join(SKILLS_DIR, 'panelready-slides', 'scripts', 'talk.py');
const SKILL_ORDER = ['panelready-intake', 'panelready-spar', 'panelready-check', 'panelready-slides', 'panelready-ledger', 'panelready-team',
  'panelready-revisions'];
// Skill names before 0.2.0. Installs remove these folders when they are PanelReady's, so agents don't load both copies.
const LEGACY_SKILLS = ['thesis-intake', 'mock-panel', 'answer-check', 'defense-ledger', 'team-defense'];
const SKIP = new Set(['__pycache__', '.DS_Store']);

// Paths follow the vercel-labs/skills agent table. For any agent not listed: npx skills add Jzrmanzano/panelready
const AGENTS = {
  'claude-code': { name: 'Claude Code', project: '.claude/skills', global: '~/.claude/skills', detect: '~/.claude',
    commands: { project: '.claude/commands', global: '~/.claude/commands' } },
  codex: { name: 'Codex', project: '.agents/skills', global: '~/.agents/skills', detect: '~/.codex' },
  cursor: { name: 'Cursor', project: '.agents/skills', global: '~/.cursor/skills', detect: '~/.cursor' },
  'gemini-cli': { name: 'Gemini CLI', project: '.agents/skills', global: '~/.gemini/skills', detect: '~/.gemini' },
  'github-copilot': { name: 'GitHub Copilot', project: '.agents/skills', global: '~/.copilot/skills', detect: '~/.copilot' },
  opencode: { name: 'OpenCode', project: '.agents/skills', global: '~/.config/opencode/skills', detect: '~/.config/opencode' },
  windsurf: { name: 'Windsurf', project: '.windsurf/skills', global: '~/.codeium/windsurf/skills', detect: '~/.codeium/windsurf' },
  'kiro-cli': { name: 'Kiro', project: '.kiro/skills', global: '~/.kiro/skills', detect: '~/.kiro' },
  universal: { name: 'Any other agent (.agents/skills)', project: '.agents/skills', global: '~/.config/agents/skills' },
};

const home = (p) => (p.startsWith('~/') ? path.join(os.homedir(), p.slice(2)) : p);

function fail(message) {
  console.error(message);
  process.exit(1);
}

function parseArgs(argv) {
  const opts = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    let a = argv[i];
    let inline; // --agent=codex
    if (a.startsWith('--') && a.includes('=')) [a, inline] = [a.slice(0, a.indexOf('=')), a.slice(a.indexOf('=') + 1)];
    const value = () => {
      const v = inline !== undefined ? inline : argv[++i];
      if (!v || (inline === undefined && v.startsWith('-'))) fail(`${a} needs a value. Run "panelready help" for examples.`);
      return v;
    };
    if (a === '--global' || a === '-g') opts.global = true;
    else if (a === '--force' || a === '-f') opts.force = true;
    else if (a === '--all') opts.all = true;
    else if (a === '--agent' || a === '-a') opts.agent = (opts.agent || []).concat(value().split(','));
    else if (a === '--dir') opts.dir = value();
    else if (a === '--out') opts.out = value();
    else if (a === '--help' || a === '-h') opts._.unshift('help');
    else if (a.startsWith('-')) fail(`Unknown option: ${a}. Run "panelready help" for the options.`);
    else opts._.push(a);
  }
  return opts;
}

function skillNames() {
  const found = fs.readdirSync(SKILLS_DIR).filter((d) => fs.existsSync(path.join(SKILLS_DIR, d, 'SKILL.md')));
  return SKILL_ORDER.filter((s) => found.includes(s)).concat(found.filter((s) => !SKILL_ORDER.includes(s)).sort());
}

function detectAgents() {
  return Object.keys(AGENTS).filter((id) => AGENTS[id].detect && fs.existsSync(home(AGENTS[id].detect)));
}

function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (SKIP.has(entry.name)) continue;
    const s = path.join(src, entry.name);
    const d = path.join(dest, entry.name);
    if (entry.isDirectory()) copyDir(s, d);
    else fs.copyFileSync(s, d);
  }
}

// A command file is ours if it points at one of our skills; never overwrite someone else's /check or /team.
function isOurCommand(file) {
  const text = fs.readFileSync(file, 'utf8');
  return skillNames().concat(LEGACY_SKILLS).some((s) => text.includes('`' + s + '`'));
}

// An old skill folder is ours only if its SKILL.md has PanelReady's name and works with .defense/.
function removeLegacySkills(skillsTarget) {
  const removed = [];
  for (const name of LEGACY_SKILLS) {
    const file = path.join(skillsTarget, name, 'SKILL.md');
    if (!fs.existsSync(file)) continue;
    const text = fs.readFileSync(file, 'utf8');
    if (new RegExp(`^name: ${name}$`, 'm').test(text) && text.includes('.defense/')) {
      fs.rmSync(path.join(skillsTarget, name), { recursive: true, force: true });
      removed.push(name);
    }
  }
  return removed;
}

function install(opts) {
  let ids;
  if (opts.all) ids = Object.keys(AGENTS);
  else if (opts.agent) {
    ids = opts.agent.map((s) => s.trim()).filter(Boolean);
    if (!ids.length) fail('No agent given. Run "panelready agents" for the list.');
  } else {
    ids = detectAgents();
    if (!ids.length) {
      ids = ['universal'];
      console.log('No agent folders found in your home directory; installing to .agents/skills (read by most agents).');
    } else {
      console.log('Detected: ' + ids.map((id) => AGENTS[id].name).join(', '));
    }
  }
  const unknown = ids.filter((id) => !AGENTS[id]);
  if (unknown.length) {
    fail(`Unknown agent: ${unknown.join(', ')}. Run "panelready agents" for the list,\n` +
      'or use: npx skills add Jzrmanzano/panelready -a <agent>');
  }

  const scope = opts.global ? 'global' : 'project';
  const base = path.resolve(opts.dir || process.cwd());
  const resolve = (p) => (opts.global ? home(p) : path.join(base, p));
  const skills = skillNames();
  const done = new Set();

  for (const id of ids) {
    const agent = AGENTS[id];
    const skillsTarget = resolve(agent[scope]);
    if (!done.has(skillsTarget)) {
      done.add(skillsTarget);
      for (const s of skills) copyDir(path.join(SKILLS_DIR, s), path.join(skillsTarget, s));
      console.log(`  ${agent.name}: ${skills.length} skills -> ${skillsTarget}`);
      const removed = removeLegacySkills(skillsTarget);
      if (removed.length) console.log(`  Removed old PanelReady skill names: ${removed.join(', ')}`);
    } else {
      console.log(`  ${agent.name}: shares ${skillsTarget}`);
    }
    if (agent.commands) {
      const cmdTarget = resolve(agent.commands[scope]);
      fs.mkdirSync(cmdTarget, { recursive: true });
      const skipped = [];
      let n = 0;
      for (const f of fs.readdirSync(COMMANDS_DIR).filter((f) => f.endsWith('.md'))) {
        const dest = path.join(cmdTarget, f);
        if (fs.existsSync(dest) && !opts.force && !isOurCommand(dest)) { skipped.push('/' + f.slice(0, -3)); continue; }
        fs.copyFileSync(path.join(COMMANDS_DIR, f), dest);
        n++;
      }
      console.log(`  ${agent.name}: ${n} slash commands -> ${cmdTarget}`);
      if (skipped.length) console.log(`  Kept your existing ${skipped.join(', ')} (not PanelReady). Use --force to replace.`);
    }
  }

  console.log('\nDone. Your thesis data will live in .defense/ in your project; add it to .gitignore if the repo is public.');
  console.log('Start with: /intake <thesis file> in Claude Code, or ask your agent to "run PanelReady intake on <thesis file>".');
  if (!findPython()) console.log(`Note: Python 3 was not found. ${WITHOUT_PYTHON}`);
}

const WITHOUT_PYTHON = 'PanelReady still works, but it reads Word and PDF files less precisely, ' +
  'applies the /ledger rules by hand, and skips the Word copy of the map. Install Python 3 for all three.';

function findPython() {
  for (const [cmd, ...args] of [['python3'], ['python'], ['py', '-3']]) {
    const r = spawnSync(cmd, [...args, '--version'], { encoding: 'utf8' });
    if (r.status === 0 && /Python 3/.test((r.stdout || '') + (r.stderr || ''))) return [cmd, ...args].join(' ');
  }
  return null;
}

function hasPypdf(python) {
  const [cmd, ...args] = python.split(' ');
  return spawnSync(cmd, [...args, '-c', 'import pypdf'], { encoding: 'utf8' }).status === 0;
}

// ---- chat bundle (ChatGPT, Gemini, Claude.ai Projects and any chat app) ----

function stripFrontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  if (!m) return { meta: {}, body: text };
  const meta = {};
  for (const line of m[1].split(/\r?\n/)) {
    const i = line.indexOf(':');
    if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  return { meta, body: text.slice(m[0].length) };
}

function demoteHeadings(body) {
  let fence = false;
  return body.split('\n').map((line) => {
    if (/^\s*```/.test(line)) fence = !fence;
    return !fence && /^#{1,5} /.test(line) ? '#' + line : line;
  }).join('\n');
}

// Instructions only some students need (a study approach, a revised thesis) live in skills/<skill>/parts/<name>.md,
// outside the shared core: a chat app pays for panelready.md on every message. Each part ships as its own file,
// panelready-<name>.md, with one section per skill. A new part needs an entry here.
const PARTS = {
  qualitative: {
    title: 'qualitative and mixed-methods studies',
    use: 'add it to the Project files only if the study is qualitative or mixed methods (in Gemini, attach it in each chat)',
  },
  developmental: {
    title: 'developmental studies, which build and evaluate a system',
    use: 'add it to the Project files only if the thesis builds a system (in Gemini, attach it in each chat)',
  },
  feasibility: {
    title: 'feasibility studies (market, technical, management and financial studies of a business or project)',
    use: 'add it to the Project files only if the thesis is a feasibility study (in Gemini, attach it in each chat)',
  },
  proposal: {
    title: 'a proposal defense (a thesis with no results yet)',
    use: 'add it to the Project files only while you prepare for a proposal defense (in Gemini, attach it in each chat)',
  },
  'pre-defense': {
    title: 'a pre-defense (pre-oral or pre-final: some results in, others still to come)',
    use: 'add it to the Project files only while you prepare for a pre-defense (in Gemini, attach it in each chat)',
  },
  answers: {
    title: 'keeping your own SOLID answers for the night before',
    use: 'add it to the Project files only if you want to keep your answers (in Gemini, attach it in each practice chat)',
  },
  'real-panel': {
    title: 'your real panel, once you know its members',
    use: 'add it to the Project files only once you know your panel (in Gemini, attach it in each chat)',
  },
  talk: {
    title: 'the spoken presentation (a script or rehearsal transcript, and the time limit)',
    use: 'attach it, with `talk.py`, only in the chat where you check your talk',
  },
  update: {
    title: 'a revised thesis (intake update mode)',
    use: 'attach it, with `panelready-intake.md`, only in the chat where intake updates the map for a revised thesis',
  },
  report: {
    title: 'the progress report for your adviser and the defense card (Word files)',
    use: 'attach it, with `render.py`, only in the chat where you make the report or the card',
  },
};

function partFiles(name) {
  return skillNames().map((s) => path.join(SKILLS_DIR, s, 'parts', `${name}.md`)).filter((f) => fs.existsSync(f));
}

function partNames() {
  const found = new Set();
  for (const s of skillNames()) {
    const dir = path.join(SKILLS_DIR, s, 'parts');
    if (fs.existsSync(dir)) for (const f of fs.readdirSync(dir)) if (f.endsWith('.md')) found.add(f.slice(0, -3));
  }
  for (const name of found) if (!PARTS[name]) throw new Error(`skills/*/parts/${name}.md has no entry in PARTS (cli/panelready.js)`);
  return Object.keys(PARTS).filter((n) => found.has(n));
}

function buildChatPart(name) {
  const { title, use } = PARTS[name];
  const out = [`# PanelReady part: ${title}`, '',
    `<!-- Generated from skills/*/parts/${name}.md by \`npx panelready chat\`. Do not edit by hand. -->`, '',
    `Read this only when a PanelReady skill says to read \`parts/${name}.md\`, and then only that skill's section.`,
    'In it, `SKILL.md` means that skill\'s instructions: its section of `panelready.md`, or the skill\'s own file, such as `panelready-intake.md`.',
    '`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.',
    `For the user: ${use}.`];
  for (const file of partFiles(name)) {
    const skill = path.basename(path.dirname(path.dirname(file)));
    out.push('', '---', '', `## ${skill}`, '', demoteHeadings(readText(file).trim().replace(/^# .*\n+/, '')));
  }
  return out.join('\n') + '\n';
}

// A skill a student needs in one chat only ships as its own file, <skill>.md, outside the core, with the
// templates and scripts only it uses.
const SEPARATE_SKILLS = {
  'panelready-intake': {
    use: 'attach it only in the chat where you run intake (a first intake, a resumed one or a revised thesis), with the thesis, `extract.py`, `render.py`, `stats.py` and `refs.py`',
    notes: [
      '`scripts/render.py` means the attached `render.py`: if you have a Python tool, run it on the thesis map and',
      'give the user the `thesis-map.docx` and `defense-card.docx` it writes; otherwise skip it. Never write those',
      'documents yourself.',
      '`scripts/stats.py` and `scripts/refs.py` mean the attached `stats.py` and `refs.py`: run them if you have a',
      'Python tool; otherwise skip them and say so.',
    ],
  },
  'panelready-revisions': {
    use: 'attach it only in the chats where you record the panel\'s comments after a defense or check a revised thesis against them, with `render.py` (and `extract.py` if the comments are in a Word or PDF file)',
    notes: [
      '`scripts/render.py` means the attached `render.py`: if you have a Python tool, run it on the revision matrix and',
      'give the user the `revisions.docx` it writes; otherwise skip it. Never write that document yourself.',
      '`scripts/extract.py` means the attached `extract.py`.',
      '`scripts/readiness.py` means the `readiness.py` in the Project or attached: run it if you have a Python tool;',
      'otherwise skip the comparison with the practice and say so.',
    ],
  },
  'panelready-team': {
    use: 'add it to the Project files only for a group capstone, next to `team.md` once you have it (in Gemini, attach both in each chat)',
    notes: [],
  },
  'panelready-slides': {
    use: 'attach it only in the chat where you check your slides or your talk, with the deck and `extract.py` (for the talk, also the script or transcript, `panelready-talk.md` and `talk.py`)',
    notes: [
      '`scripts/extract.py` means the attached `extract.py`: run it on the deck if you have a Python tool; otherwise',
      'read the deck directly and say that chart values may be missing.',
    ],
  },
};
const separateSkills = () => skillNames().filter((s) => SEPARATE_SKILLS[s]);
const coreSkills = () => skillNames().filter((s) => !SEPARATE_SKILLS[s]);
const readText = (p) => fs.readFileSync(p, 'utf8').replace(/\r\n/g, '\n');

function skillSection(name) {
  const { meta, body } = stripFrontmatter(readText(path.join(SKILLS_DIR, name, 'SKILL.md')));
  return ['', '---', '', `<!-- skill: ${meta.name || name} -->`, `> **When to use:** ${meta.description || ''}`, '',
    demoteHeadings(body.trim())];
}

function templateFiles(skills, skip = new Set()) {
  const templates = [];
  for (const name of skills) {
    const dir = path.join(SKILLS_DIR, name, 'templates');
    // A template shared by two skills (ledger.md) is listed once.
    if (fs.existsSync(dir)) {
      for (const f of fs.readdirSync(dir).sort()) {
        if (!skip.has(f) && !templates.some((t) => path.basename(t) === f)) templates.push(path.join(dir, f));
      }
    }
  }
  return templates;
}

function appendix(templates) {
  if (!templates.length) return [];
  const out = ['', '---', '', '## Appendix: templates'];
  for (const t of templates) out.push('', `### templates/${path.basename(t)}`, '', '````markdown', readText(t).trim(), '````');
  return out;
}

function buildChatSkill(name) {
  const core = new Set(templateFiles(coreSkills()).map((t) => path.basename(t)));
  const out = [`# PanelReady: ${name.replace(/^panelready-/, '')} for chat apps`, '',
    `<!-- Generated from skills/${name}/ by \`npx panelready chat\`. Do not edit by hand. -->`, '',
    `This file holds the ${name} skill. For the user: ${SEPARATE_SKILLS[name].use}. Follow it together with`,
    '`panelready.md`, whose rules for chat apps apply here too. `templates/...` means the appendix at the end of this',
    'file, or of `panelready.md` for a template that is not here.', ...SEPARATE_SKILLS[name].notes];
  out.push(...skillSection(name), ...appendix(templateFiles([name], core)));
  return out.join('\n') + '\n';
}

function buildChatBundle() {
  const out = [];
  out.push('# PanelReady: full instructions for chat apps');
  out.push('');
  out.push('<!-- Generated from skills/*/SKILL.md by `npx panelready chat`. Do not edit by hand. -->');
  out.push('');
  out.push('This file holds the shared core of PanelReady. Use it in ChatGPT, Gemini, Claude.ai or any chat app that');
  out.push('cannot load SKILL.md folders: add it to a Project together with `readiness.py`. Attach `extract.py`,');
  out.push('`render.py`, `stats.py` and `refs.py` only in the chat where you run intake, slides or revisions or make');
  out.push('the progress report, so later chats do not carry them. In Gemini, add it to a skill on its own: Gemini will');
  out.push('not use a skill that contains `.py` files.');
  out.push('');
  out.push('Files that only some chats or some students need are separate, so other chats do not carry them:');
  for (const name of separateSkills()) out.push(`- \`${name}.md\`, the ${name} skill: ${SEPARATE_SKILLS[name].use}.`);
  for (const name of partNames()) out.push(`- \`panelready-${name}.md\`, for ${PARTS[name].title}: ${PARTS[name].use}.`);
  out.push('');
  out.push('## How the skills map to chat');
  out.push('');
  out.push('| The user types | Follow skill |');
  out.push('|---|---|');
  out.push('| `intake` (and attaches the thesis and `panelready-intake.md`) | panelready-intake |');
  out.push('| `intake` with a revised thesis, the current map and ledger, `panelready-intake.md` and `panelready-update.md` | panelready-intake, update mode |');
  out.push('| `spar [live\\|coach] [chapter or N]` | panelready-spar |');
  out.push('| `check <question> \\| <answer>` | panelready-check |');
  out.push('| `slides` (and attaches the deck and `panelready-slides.md`, and for the talk, `panelready-talk.md` and `talk.py`) | panelready-slides |');
  out.push('| `ledger` (or `ledger report`, with `panelready-report.md` and `render.py`) | panelready-ledger |');
  out.push('| `team <names>` (with `panelready-team.md`) | panelready-team |');
  out.push('| `revisions` (with the panel\'s comments, or after a revised thesis went through intake, and `panelready-revisions.md`) | panelready-revisions |');
  out.push('');
  out.push('A leading slash is optional. Plain requests like "practice my defense" map to the same skills.');
  out.push('');
  out.push('## Files in a chat app');
  out.push('');
  out.push('There is no `.defense/` folder in a chat app. Wherever a skill says `.defense/<file>`, use the copy the');
  out.push('user uploaded, and whenever you change one, give the user the full updated file to download and keep');
  out.push('(or one code block if you cannot create files). `templates/...` means the appendix at the end of this file.');
  out.push('`scripts/readiness.py` means the uploaded `readiness.py`: run it if you have a Python tool, otherwise apply');
  out.push('the readiness rules by hand and say so. `scripts/extract.py` means the uploaded `extract.py`: run it on');
  out.push('`.docx`, `.pptx` and `.pdf` files if you have a Python tool, otherwise read the file directly.');
  out.push('`parts/<name>.md` means this skill\'s section of `panelready-<name>.md`: read it only when the skill says to.');
  out.push('If the user has not added that file, ask them to add it from PanelReady\'s `chat/` folder before you go on; if');
  out.push('they cannot, go on without it and say what that leaves out.');
  const separate = separateSkills().map((n) => `\`${n}\` (in \`${n}.md\`)`).join(', ');
  out.push(`Some skills are not in this file: ${separate}. When the user asks for one, or a skill here says to run`);
  out.push('it or to follow one of its sections, and its file is not attached, ask the user to attach it from');
  out.push('PanelReady\'s `chat/` folder.');

  for (const name of coreSkills()) out.push(...skillSection(name));
  out.push(...appendix(templateFiles(coreSkills())));
  return out.join('\n') + '\n';
}

function chat(opts) {
  const outDir = path.resolve(opts.out || 'panelready-chat');
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, 'panelready.md'), buildChatBundle());
  for (const name of separateSkills()) fs.writeFileSync(path.join(outDir, `${name}.md`), buildChatSkill(name));
  for (const name of partNames()) fs.writeFileSync(path.join(outDir, `panelready-${name}.md`), buildChatPart(name));
  fs.copyFileSync(READINESS, path.join(outDir, 'readiness.py'));
  fs.copyFileSync(EXTRACT, path.join(outDir, 'extract.py'));
  fs.copyFileSync(RENDER, path.join(outDir, 'render.py'));
  fs.copyFileSync(STATS, path.join(outDir, 'stats.py'));
  fs.copyFileSync(REFS, path.join(outDir, 'refs.py'));
  fs.copyFileSync(TALK, path.join(outDir, 'talk.py'));
  if (path.resolve(CHAT_DIR) !== outDir) fs.copyFileSync(path.join(CHAT_DIR, 'INSTRUCTIONS.md'), path.join(outDir, 'INSTRUCTIONS.md'));
  console.log(`Chat bundle written to ${outDir}`);
  console.log('  INSTRUCTIONS.md  paste into the Project (or Gemini skill) instructions');
  console.log('  panelready.md    add to the Project files (or the Gemini skill)');
  for (const name of separateSkills()) console.log(`  ${name}.md  ${SEPARATE_SKILLS[name].use}`);
  for (const name of partNames()) console.log(`  panelready-${name}.md  for ${PARTS[name].title}: ${PARTS[name].use}`);
  console.log('  readiness.py     add to the Project files (exact readiness when the app can run Python; not in Gemini)');
  console.log('  extract.py       attach in the intake, slides or revisions chat only (reads .docx, .pptx and .pdf)');
  console.log('  render.py        attach in the intake, revisions and report chats only (Word files: the thesis map and defense card,');
  console.log('                   the revision matrix, the progress report)');
  console.log('  stats.py         attach in the intake chat only (rechecks the p-values, Slovin sample size and NPV, IRR and payback the thesis reports)');
  console.log('  refs.py          attach in the intake chat only (checks citations against the reference list)');
  console.log('  talk.py          attach only in the chat where you check your talk (times it slide by slide)');
}

// ---- info ----

function agents() {
  console.log('Agent id         Project path        Global path');
  for (const [id, a] of Object.entries(AGENTS)) console.log(`${id.padEnd(17)}${a.project.padEnd(20)}${a.global}`);
  console.log('\nOther agents: npx skills add Jzrmanzano/panelready -a <agent>');
  console.log('Chat apps (ChatGPT, Gemini, Claude.ai): npx panelready chat');
}

function doctor() {
  const py = findPython();
  console.log(`Node ${process.version}`);
  console.log(py ? `Python: ${py}` : `Python 3: not found. ${WITHOUT_PYTHON}`);
  if (py) console.log(hasPypdf(py) ? 'pypdf: installed (reads PDF files)' : `pypdf: not installed. To read PDF files: ${py} -m pip install pypdf`);
  const detected = detectAgents();
  console.log('Agents detected: ' + (detected.length ? detected.map((id) => AGENTS[id].name).join(', ') : 'none'));
  const places = new Set();
  for (const a of Object.values(AGENTS)) { places.add(path.resolve(a.project)); places.add(home(a.global)); }
  const installed = [...places].filter((p) => fs.existsSync(path.join(p, 'panelready-intake', 'SKILL.md')));
  console.log('PanelReady installed at: ' + (installed.length ? '\n  ' + installed.join('\n  ') : 'nowhere yet (run: npx panelready install)'));
}

function help() {
  console.log(`PanelReady: thesis and capstone defense practice for AI agents

Usage
  npx panelready install              install into this project for every agent found on this computer
  npx panelready install -a codex     pick agents (comma-separated, see "agents")
  npx panelready install --all        every agent listed in "agents"
  npx panelready install --global     install for all your projects instead of this one
  npx panelready chat [--out dir]     files for ChatGPT, Gemini or Claude.ai Projects
  npx panelready agents               supported agents and where skills go
  npx panelready doctor               check Python and where PanelReady is installed

Claude Code plugin:  /plugin install panelready --marketplace Jzrmanzano/panelready
Other agents:        npx skills add Jzrmanzano/panelready`);
}

if (require.main === module) {
  const opts = parseArgs(process.argv.slice(2));
  const cmd = opts._[0] || 'help';
  const commands = { install, i: install, chat, agents, doctor, help };
  if (!commands[cmd]) { console.error(`Unknown command: ${cmd}\n`); help(); process.exit(1); }
  commands[cmd](opts);
}

module.exports = { AGENTS, buildChatBundle, buildChatPart, buildChatSkill, partNames, separateSkills, skillNames };
