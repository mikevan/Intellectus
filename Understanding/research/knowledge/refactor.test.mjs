import { deliberate } from './revision.mjs';
import { colibriPort } from './specialist-ports.mjs';
import { ResearchJournal } from './knowledge.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { conciseColibriPort } from './concise-colibri.mjs';
import { typedColibriPort } from './typed-colibri.mjs';
import { contract } from './knowledge.mjs';
import { sealApplicationCouncil } from './committee.mjs';

const input = {
  role: 'conceptual',
  contract: contract([
    ['0', '4'],
    ['-2', '2'],
  ]),
  observations: [],
};
const candidate = { type: 'affine-integer-v1', intercept: '7', coefficients: ['3', '-2'] };
const response = (value) => async () => ({
  ok: true,
  json: async () => ({ choices: [{ message: { content: JSON.stringify(value) } }] }),
});

for (const make of [typedColibriPort, conciseColibriPort]) {
  for (const [label, bad] of [
    ['leading zero', { ...candidate, intercept: '07' }],
    ['extra coefficient', { ...candidate, coefficients: ['1', '2', '3'] }],
    ['wrong type', { ...candidate, type: 'linear' }],
  ]) {
    test(make.name + ' rejects ' + label, async () => {
      const port = make({ model: 'fixture', transport: response({ candidate: bad, hypothesis: 'possible' }) });
      const { telemetry } = await port(input);
      assert.equal(telemetry.typed, false);
      assert.equal(telemetry.reason, 'Invalid candidate');
    });
  }
  test(make.name + ' preserves its hypothesis length policy', async () => {
    const port = make({ model: 'fixture', transport: response({ candidate, hypothesis: 'x'.repeat(513) }) });
    const { telemetry } = await port(input);
    assert.equal(telemetry.typed, make === typedColibriPort);
  });
}

test('verification authority is restricted even when completeness is optional', () => {
  const row = { role: 'conceptual', method: 'fixture', body: { status: 'verified-in-scope' } };
  assert.throws(() => sealApplicationCouncil([row]), /Unsupported application verification promotion/);
  assert.throws(
    () => sealApplicationCouncil([{ ...row, body: { status: 'maybe' } }]),
    /Invalid application specialist status/,
  );
  assert.equal(sealApplicationCouncil([{ ...row, role: 'skeptic' }]).complete, false);
});

// Isolate each command's argv, exit status and transport. No model or credential is used.
const root = fileURLToPath(new URL('../../../', import.meta.url));
const stub = `globalThis.fetch=async()=>({ok:true,json:async()=>({choices:[{message:{content:JSON.stringify(
    process.argv[1].includes('typed-') || process.argv[1].includes('concise-')
    ? {candidate:${JSON.stringify(candidate)},hypothesis:'test'}
    : {hypothesis:JSON.stringify({candidate:${JSON.stringify(candidate)},hypothesis:'test'})}
  )}}]})});`;
for (const script of [
  'live-committee',
  'live-deliberation',
  'live-concise-deliberation',
  'live-typed-deliberation',
  'run-pilot',
]) {
  test(script + ' records a deterministic offline trial', () => {
    const dir = mkdtempSync(join(tmpdir(), 'trial-'));
    const file = join(dir, 'result.json');
    try {
      const args = script === 'run-pilot' ? [file] : [root, 'test', file];
      const run = spawnSync(
        process.execPath,
        [
          ...process.execArgv.filter((a) => !a.startsWith('--test')),
          '--import',
          'data:text/javascript,' + encodeURIComponent(stub),
          fileURLToPath(new URL('./' + script + '.mjs', import.meta.url)),
          ...args,
        ],
        {
          env: {
            ...process.env,
            COLI_API_KEY: '',
            TRACE_CHILD: process.env.TRACE_PARENT ?? '',
            NODE_NO_WARNINGS: '1',
          },
          encoding: 'utf8',
          timeout: 30000,
        },
      );
      assert.equal(run.status, 0, run.stderr + run.stdout);
      const data = JSON.parse(readFileSync(file, 'utf8'));
      if (script === 'run-pilot') {
        assert.equal(data.status, 'pilot-pass');
        assert.equal(data.subjects.find((s) => s.name === 'late').verification.status, 'contradicted');
      } else {
        assert.equal(data.livePassed, true);
        assert.deepEqual(
          data.telemetry.map((t) => t.role),
          ['conceptual', 'domain'],
        );
      }
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
}


test('each inference port rejects a zero budget before transport', () => {
  for (const port of [colibriPort, typedColibriPort, conciseColibriPort])
    assert.throws(() => port({ model: 'fixture', maxTokens: 0 }), /budget/);
});
test('untyped inference rejects a claim with additional untrusted fields', async () => {
  const port = colibriPort({ model: 'fixture', transport: response({ hypothesis: 'ok', verified: true }) });
  await assert.rejects(port(input), /Invalid hypothesis/);
});
test('an absent claim cannot receive an assessment', () => {
  const j = new ResearchJournal();
  assert.throws(() => j.assessFinite('absent', input.contract, [], [], []), /Unsupported claim or scope/);
  assert.deepEqual(j.events, []);
});
test('journal rejects unknown event kinds on replay', () => {
  const dir = mkdtempSync(join(tmpdir(), 'events-'));
  try {
    const file = join(dir, 'log');
    writeFileSync(file, JSON.stringify({ seq: 1, kind: 'invented' }) + '\n');
    assert.throws(() => new ResearchJournal(file), /Unknown event/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
test('disabled independent verification leaves the investigation unresolved', async () => {
  const result = await deliberate(input.contract, { enabled: [] });
  assert.equal(result.reason, 'Independent verification disabled');
  assert.equal(result.status, 'unresolved');
  assert.deepEqual(result.rounds, []);
});
test('without any supported claim, deliberation produces no verified consensus', async () => {
  const result = await deliberate(input.contract, { enabled: ['skeptic'] });
  assert.equal(result.status, 'unresolved');
  assert.deepEqual(result.verifiedClaimDigests, []);
});
