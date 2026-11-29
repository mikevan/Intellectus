import { cpSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../', import.meta.url));
const [experiment, run, destination] = process.argv.slice(2);
if (!['RT-2', 'RT-3', 'RT-4'].includes(experiment) || !/^run-\d+$/.test(run ?? '') || !destination) {
  throw new Error('Usage: node verify-rt-archive.mjs <RT-2|RT-3|RT-4> <run-NN> <new-output>');
}
const archive = join(root, 'site/ArchitectureRepository/experiments', experiment);
const output = resolve(destination);
mkdirSync(output);
const frozenBaseline = "export const baseline='C:/workspace-Intellectus';";
for (const name of ['verify.mjs', 'linguistic.mjs', 'original.py', 'run-python.py', 'run-typescript.mjs']) {
  let code = readFileSync(join(archive, name), 'utf8');
  if (name === 'linguistic.mjs') {
    if (!code.includes(frozenBaseline)) throw new Error('Frozen baseline anchor missing');
    code = code.replace(frozenBaseline, `export const baseline=${JSON.stringify(root)};`);
  }
  if (name === 'verify.mjs') {
    const python = "ts?process.execPath:'python'";
    if (!code.includes(python)) throw new Error('Frozen Python anchor missing');
    code = code.replace(python, "ts?process.execPath:(process.env.INTELLECTUS_PYTHON??'python')");
  }
  writeFileSync(join(output, name), code, { flag: 'wx' });
}
cpSync(join(archive, run), join(output, run), { recursive: true, force: false, errorOnExist: true });
const result = spawnSync(process.execPath, [join(output, 'verify.mjs'), run], {
  cwd: output, stdio: 'inherit', timeout: 120000,
});
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
