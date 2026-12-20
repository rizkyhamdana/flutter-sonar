#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {createHash} = require('node:crypto');
const home = fs.realpathSync(os.homedir());
const names = ['flutter-sonar', 'flutter-keel', 'keel-audit', 'keel-check', 'keel-fix', 'keel-init'];
const clients = ['.codex/AGENTS.md', '.claude/CLAUDE.md', '.gemini/GEMINI.md'];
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
    if (before && !(sonar && item.name === 'SKILL.md' &&
      createHash('sha256').update(before).digest('hex') ===
      '965bd6ecbdeef5591d73ca34ce76bba039bf69836d40f1f69145459b96fbb58d')) {
      throw Error('Existing file differs. Back up and review ' + to);
    }
    changes.push({file: to, before, after});
  }
}

function planSkills() {
  for (const parent of ['.agents', '.claude']) {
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
  const base = path.join(home, client.startsWith('.claude') ? '.claude' : '.agents', 'skills');
  const block = `<!-- flutter-sonar-global:begin -->
For Flutter projects only, respect project instructions and prefer project-local skills when available.
For mixed architecture and runtime work (including async state, refresh races or navigation), read both SKILL.md files before reviewing or changing code.
Use ${path.join(base, 'flutter-keel', 'SKILL.md')} for architecture and layer boundaries.
Use ${path.join(base, 'flutter-sonar', 'SKILL.md')} for runtime behavior, performance, lifecycle and regression tests.
For architecture-only audits use Keel alone. For runtime-only debugging use Sonar alone.
Skip missing skills. Do not create project rules or run audits just to pair the skills.
<!-- flutter-sonar-global:end -->
`;
  const marker = '<!-- flutter-sonar-global:';
  const present = text.includes(block);
  if (text.replace(block, '').includes(marker)) throw Error('Review modified or duplicate rules in ' + file);
  if (present === !remove) return;
  const updated = remove ? text.replace(block, '') : text + (text && !text.endsWith('\n') ? '\n' : '') + block;
  changes.push({file, before, after: Buffer.from(updated)});
}

function main() {
  const args = process.argv.slice(2);
  const remove = args.includes('--unpair');
  if (remove === args.includes('--global-pair') ||
      args.some(arg => !['--global-pair', '--unpair', '--dry-run'].includes(arg))) {
    throw Error('Choose --global-pair or --unpair, optionally with --dry-run');
  }
  if (!remove) planSkills();
  for (const client of clients) planRules(client, remove);
  if (!changes.length) return console.log('Already up to date.');
  for (const change of changes) console.log(change.before ? 'Update' : 'Create', change.file);
  if (args.includes('--dry-run')) return;
  const done = [];
  try {
    for (const change of changes) {
      const {file, before, after} = change;
      fs.mkdirSync(path.dirname(file), {recursive: true});
      if (before && !read(file)?.equals(before)) throw Error('File changed during install ' + file);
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
  console.log(remove ? 'Global pairing removed. Skills retained.' : 'Installed. Start a fresh agent session.');
}
try { main(); } catch (error) { console.error(error.message); process.exitCode = 1; }
