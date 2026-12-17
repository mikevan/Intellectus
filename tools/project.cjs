// Give unmodified TS imports a package-relative view for one command only.
// The checked-in source and tests live in separate trees. Never link tests for a build.
const fs = require('node:fs');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const repo = path.resolve(__dirname, '..');
const project = path.basename(process.cwd());
const [mode, command, ...args] = process.argv.slice(2);
const packages = ['complexity', 'Witness', 'DeepTest', 'UntangleIt', 'Understanding', 'MADTPackage'];
if (!packages.includes(project) || path.dirname(process.cwd()) !== repo ||
    !['source', 'test', 'governance'].includes(mode)) throw Error('Run from a supported package directory');
const links = [];
function connect(folder, name) {
  const target = path.join(repo, name, folder);
  const link = path.join(repo, folder, name);
  linkDirectory(link, target);
}
function linkDirectory(link, target) {
  if (!fs.statSync(target).isDirectory()) throw Error('Missing ' + target);
  // An existing directory may contain local edits. Never replace it.
  // npm may prepare a local dependency while another command is still using it.
  const deadline = Date.now() + 180000;
  for (;;) {
    try {
      fs.symlinkSync(target, link, process.platform === 'win32' ? 'junction' : 'dir');
      break;
    } catch (error) {
      if (error.code !== 'EEXIST' || Date.now() >= deadline) throw error;
      const stat = fs.lstatSync(link, {throwIfNoEntry:false});
      if (stat && (!stat.isSymbolicLink() || fs.realpathSync(link) !== fs.realpathSync(target))) throw error;
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 200);
    }
  }
  links.push([link, target]);
}
try {
  if (project !== 'MADTPackage') connect(project, 'src');
  if (mode === 'governance') {
    for (const name of packages.filter(n => !['MADTPackage', 'Understanding'].includes(n))) connect(name, 'src');
  }
  if (mode !== 'source') connect(project, 'test');
  // Nested runners resolve the real fixture path before loading dependencies.
  if (project === 'DeepTest' && mode === 'test') {
    linkDirectory(path.join(repo, 'test', project, 'node_modules'), path.resolve('node_modules'));
  }
  const entry = {tsc:'typescript/bin/tsc', vitest:'vitest/vitest.mjs'}[command];
  if (entry) args.unshift(path.resolve('node_modules', entry));
  else if (command !== 'node') throw Error('Unsupported project command');
  const run = spawnSync(process.execPath, ['--preserve-symlinks', ...args], {stdio:'inherit'});
  if (run.error) throw run.error;
  process.exitCode = run.status ?? 1;
} finally {
  for (const [link, target] of links.reverse()) {
    if (!fs.lstatSync(link).isSymbolicLink() || fs.realpathSync(link) !== fs.realpathSync(target))
      throw Error('Unexpected directory at ' + link);
    fs.unlinkSync(link);
  }
}
