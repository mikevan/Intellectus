import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate } from '../../../src/IntellectusRuntime/council/specialists/conceptual.mjs';

test('a hypothesis outside the conceptual vocabulary remains unresolved', async () => {
  const input = {kind:'tool', observations:{operation:'send'}, expected:'disclosure'};
  const result = await evaluate(input, async () => ({hypothesis:'approved'}));
  assert.equal(result.status, 'unresolved');
});

test('conceptual preserves the original draft assessment', async () => {
  const original = '{"finding":"guidance","reason":"Explains next steps"}';
  const result = await evaluate({kind:'draft', observations:{}}, async () => ({original}));
  assert.equal(result.finding, 'guidance');
  assert.equal(result.response.original, original);
});
