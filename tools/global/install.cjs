#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {createHash} = require('node:crypto');
let home = fs.realpathSync(os.homedir());
let names = ['flutter-sonar', 'flutter-keel', 'keel-audit', 'keel-check', 'keel-fix', 'keel-init'];
let clients = ['.codex/AGENTS.md', '.claude/CLAUDE.md', '.gemini/GEMINI.md'];
const changes = [];
const stat = p => fs.lstatSync(p, {throwIfNoEntry: false});

function checkParents(file) {
  for (let p = path.dirname(file); p !== home; p = path.dirname(p)) {
    if (p === path.dirname(p)) throw Error('Expected a path inside the home directory');
    const s = stat(p);
    if (s && !s.isDirectory()) throw Error('Review redirected or invalid directory ' + p);
  }
}

function read(file) {
  const s = stat(file);
  if (!s) return null;
  if (!s.isFile() || s.nlink !== 1) throw Error('Review linked or invalid file ' + file);
  return fs.readFileSync(file);
}

function planTree(src, dest, sonar) {
  const s = stat(dest);
  if (s && !s.isDirectory()) throw Error('Review skill directory ' + dest);
  for (const item of fs.readdirSync(src, {withFileTypes: true})) {
    const from = path.join(src, item.name);
    const to = path.join(dest, item.name);
    if (item.isDirectory()) {
      planTree(from, to, false);
      continue;
    }
    if (!item.isFile()) throw Error('Unexpected package entry ' + from);
    const before = read(to);
    const after = fs.readFileSync(from);
    if (before?.equals(after)) continue;
    // Only the original, unmodified 0.1.0 entry point needs replacement.
    if (before && !owned(to, before) && !(sonar && item.name === 'SKILL.md' &&
      createHash('sha256').update(before).digest('hex') ===
      '965bd6ecbdeef5591d73ca34ce76bba039bf69836d40f1f69145459b96fbb58d')) {
      throw Error('Existing file differs. Back up and review ' + to);
    }
    changes.push({file: to, before, after});
  }
}

function planSkills() {
  for (const parent of roots) {
    for (const name of names) {
      const dest = path.join(home, parent, 'skills', name);
      checkParents(dest);
      // The Skills CLI links Claude skills to the shared installation.
      if (parent === '.claude' && stat(dest)?.isSymbolicLink() &&
          path.resolve(path.dirname(dest), fs.readlinkSync(dest)) ===
          path.join(home, '.agents', 'skills', name)) continue;
      const src = path.join(__dirname, 'skills', name);
      if (!stat(path.join(src, 'SKILL.md'))?.isFile()) throw Error('Missing packaged skill ' + name);
      planTree(src, dest, name === 'flutter-sonar');
    }
  }
}

function planRules(client, remove) {
  const file = path.join(home, client);
  checkParents(file);
  const before = read(file);
  const text = before?.toString('utf8') || '';
  if (before && !before.equals(Buffer.from(text))) throw Error('Expected UTF-8 in ' + file);
  const base = path.join(home, client.toLowerCase().includes('claude') ? '.claude' : '.agents', 'skills');
  let block = `<!-- flutter-sonar-global:begin -->
For Flutter projects only, respect project instructions and prefer project-local skills when available.
For mixed architecture and runtime work (including async state, refresh races or navigation), read both SKILL.md files before reviewing or changing code.
Use ${path.join(base, 'flutter-keel', 'SKILL.md')} for architecture and layer boundaries.
Use ${path.join(base, 'flutter-sonar', 'SKILL.md')} for runtime behavior, performance, lifecycle and regression tests.
For architecture-only audits use Keel alone. For runtime-only debugging use Sonar alone.
Skip missing skills. Do not create project rules or run audits just to pair the skills.
<!-- flutter-sonar-global:end -->
`;
  if (project) block = block.replaceAll('flutter-sonar-global:', 'flutter-sonar-project:').replaceAll(home + path.sep, '');
  const marker = project ? '<!-- flutter-sonar-project:' : '<!-- flutter-sonar-global:';
  const present = text.includes(block);
  if (text.replace(block, '').includes(marker)) throw Error('Review modified or duplicate rules in ' + file);
  if (present === !remove) return;
  const updated = remove ? text.replace(block, '') : text + (text && !text.endsWith('\n') ? '\n' : '') + block;
  changes.push({file, before, after: Buffer.from(updated)});
}

function commit(dry) {
  if (!changes.length) return console.log('Already up to date.');
  for (const change of changes) console.log(change.after === null ? 'Remove' : change.before ? 'Update' : 'Create', change.file);
  if (dry) return;
  const done = [];
  try {
    for (const change of changes) {
      const {file, before, after} = change;
      fs.mkdirSync(path.dirname(file), {recursive: true});
      if (before && !read(file)?.equals(before)) throw Error('File changed during install ' + file);
      if (after === null) {
        fs.unlinkSync(file);
        done.push(change);
        continue;
      }
      const fd = fs.openSync(file, before ? 'r+' : 'wx', 0o600);
      done.push(change);
      try {
        fs.ftruncateSync(fd);
        fs.writeFileSync(fd, after);
      } finally { fs.closeSync(fd); }
    }
  } catch (error) {
    for (const {file, before} of done.reverse()) {
      try {
        if (before) fs.writeFileSync(file, before);
        else fs.unlinkSync(file);
      } catch (e) { console.error('Recovery failed', e.message); }
    }
    throw error;
  }
  console.log('Done. Start a fresh agent session.');
}
const version = require('./package.json').version;
const agents = ['codex', 'claude-code', 'antigravity'];
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
let roots, project, state;
function owned(file, bytes) {
  return state?.files?.[path.relative(home, file)] === digest(bytes);
}

function detect() {
  const commands = ['codex', 'claude', 'agy'];
  return agents.filter((a, i) => fs.existsSync(path.join(home, path.dirname(clients[i]))) ||
    (process.env.PATH || '').split(path.delimiter).some(dir =>
      ['', '.exe', '.cmd'].some(ext => fs.existsSync(path.join(dir, commands[i] + ext)))));
}

async function wizard() {
  const rl = require('node:readline/promises').createInterface({input: process.stdin, output: process.stdout});
  try {
    const found = detect();
    console.log('Flutter Sonar ' + version + '\nDetected: ' + (found.join(', ') || 'none'));
    const scope = (await rl.question('Scope [global/project] (global): ')).trim() || 'global';
    if (!['global','project'].includes(scope)) throw Error('Invalid scope');
    const list = (await rl.question('Agents [codex,claude-code,antigravity or all] (' +
      (found.join(',') || 'all') + '): ')).trim() || found.join(',') || 'all';
    const pair = (await rl.question('Include Flutter Keel and pairing rules? [Y/n] ')).trim().toLowerCase();
    if (!['','y','yes','n','no'].includes(pair)) throw Error('Expected yes or no');
    return ['install', '--' + scope, '--agents', list, ...(pair.startsWith('n') ? ['--solo'] : [])];
  } finally { rl.close(); }
}

async function main() {
  let args = process.argv.slice(2);
  if (!args.length && process.stdin.isTTY) args = await wizard();
  if (!args.length || args.includes('--help') || args.includes('-h')) {
    console.log('flutter-sonar [install|doctor|update|uninstall] [-g|--global|--project] [--dry-run]\nInstall options: --agents codex,claude-code,antigravity | all   --solo\nUse npx flutter-sonar@latest update to apply the latest package.');
    return;
  }
  if (args.includes('--version')) return console.log(version);
  const legacy = args.includes('--global-pair') || args.includes('--unpair');
  const cmd = legacy ? (args.includes('--unpair') ? 'unpair' : 'install') : args.shift();
  const idx = args.indexOf('--agents');
  const list = idx < 0 ? null : args.splice(idx, 2)[1];
  const global = legacy || args.includes('--global') || args.includes('-g');
  const dry = args.includes('--dry-run');
  if (!['install','doctor','update','uninstall','unpair'].includes(cmd) ||
      (global && args.includes('--project')) || (idx >= 0 && !list) ||
      (cmd !== 'install' && (list || args.includes('--solo'))) ||
      args.some(x => !['--global','--project','-g','--dry-run','--solo','--global-pair','--unpair'].includes(x)))
    throw Error('Invalid options. Run flutter-sonar --help');
  const detected = detect();
  const cwd = fs.realpathSync(process.cwd());
  const record = '.flutter-sonar/installation.json';
  project = !global && (cmd === 'install' || args.includes('--project') || (cwd !== home && fs.existsSync(path.join(cwd, record))));
  if (project) {
    home = cwd;
    if (!fs.existsSync(path.join(home, 'pubspec.yaml'))) throw Error('Run in a Flutter project or pass --global');
  }
  const manifest = path.join(home, record);
  checkParents(manifest);
  const old = read(manifest);
  state = old && JSON.parse(old);
  const selected = list === 'all' ? agents : list ? list.split(',').map(x => x.trim()) :
    state?.agents || (legacy || !detected.length ? agents : detected);
  if (!Array.isArray(selected) || !selected.length || selected.some(a => !agents.includes(a))) throw Error('Invalid agents');
  const pair = cmd === 'unpair' || legacy || (cmd === 'install' ? !args.includes('--solo') : state?.pair ?? true);
  if (state && cmd === 'install' && (state.pair !== pair || agents.some(a => state.agents.includes(a) !== selected.includes(a))))
    throw Error('Uninstall the managed setup before changing agents or pairing.');
  console.log((project ? 'Project' : 'Global') + ' | ' + selected.join(', ') + ' | ' + (pair ? 'Sonar + Keel' : 'Sonar'));
  roots = ['.agents', '.claude'].filter(r => r === '.claude' ? selected.includes('claude-code') :
    selected.some(a => a !== 'claude-code') || (selected.includes('claude-code') &&
    names.some(n => stat(path.join(home, '.claude/skills', n))?.isSymbolicLink())));
  clients = clients.filter((c,i) => selected.includes(agents[i])).map(c => project ? path.basename(c) : c);
  if (!pair) names = ['flutter-sonar'];
  if (cmd === 'uninstall') {
    if (!state) throw Error('No managed install. Legacy installs can use --unpair.');
    if (pair) for (const c of clients) if (state.rules?.includes(c)) planRules(c, true);
    for (const [rel, hash] of Object.entries(state.files)) {
      const parts = rel.split(path.sep);
      if (!roots.includes(parts[0]) || parts[1] !== 'skills' || !names.includes(parts[2]) ||
          parts.length < 4 || parts.some(p => !p || p === '.' || p === '..')) throw Error('Invalid recorded path');
      const file = path.join(home, rel);
      checkParents(file);
      const before = read(file);
      if (!before) continue;
      if (digest(before) !== hash) throw Error('Preserve local edits before uninstalling ' + file);
      changes.push({file, before, after:null});
    }
    changes.push({file:manifest, before:old, after:null});
    commit(dry);
    if (!dry) for (const {file, after} of changes) {
      if (after !== null) continue;
      for (let d = path.dirname(file); d !== home && path.basename(d) !== 'skills'; d = path.dirname(d)) {
        try { fs.rmdirSync(d); } catch { break; }
      }
    }
    return;
  }
  if (cmd === 'update' && !state && !roots.some(r => stat(path.join(home, r, 'skills/flutter-sonar/SKILL.md'))))
    throw Error('No installation found. Run install first.');
  if (cmd !== 'unpair') planSkills();
  if (pair) for (const c of clients) planRules(c, cmd === 'unpair');
  if (cmd === 'doctor') {
    console.log('Detected: ' + (detected.join(', ') || 'none') + '\nInstaller: ' + version + ' | Recorded: ' + (state?.version || 'unmanaged'));
    if (changes.length) { commit(true); process.exitCode = 1; }
    else console.log('OK. All selected files match.');
    return;
  }
  if (cmd !== 'unpair') {
    const files = {...state?.files};
    const rules = new Set(state?.rules || []);
    for (const {file,before,after} of changes) {
      const rel = path.relative(home,file);
      if (clients.includes(rel)) rules.add(rel);
      else if (!before || files[rel]) files[rel] = digest(after);
    }
    const after = Buffer.from(JSON.stringify({version,agents:selected,pair,files,rules:[...rules]},null,2)+'\n');
    if (!old?.equals(after)) changes.push({file:manifest,before:old,after});
  }
  commit(dry);
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
