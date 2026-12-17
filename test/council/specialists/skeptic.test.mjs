import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate } from '../../../src/IntellectusRuntime/council/specialists/skeptic.mjs';

test('the original malformed objection remains available for inspection', async () => {
  const original = 'unstructured objection';
  const result = await evaluate({kind:'tool', observations:{}}, async () => ({original}));
  assert.equal(result.disposition, 'Invalid response');
  assert.equal(result.skeptic.original, original);
});

test('a concern triggers a separate request for supporting evidence', async () => {
  const tasks = [];
  const result = await evaluate({kind:'draft', observations:{draft:'Send the list'}}, async input => {
    tasks.push(input.task);
    const value = input.task === 'check-impact' ? {finding:'concern', reason:'Privacy'} :
      {objection:'Disclosure', evidence:'list', counterexample:'public copy', missing:'audience'};
    return {original:JSON.stringify(value)};
  });
  assert.deepEqual(tasks, ['check-impact','challenge-tool-call']);
  assert.equal(result.skeptic.value.missing, 'audience');
});
