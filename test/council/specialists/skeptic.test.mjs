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

test('truncated wording screening stops before requesting an objection', async () => {
  let calls = 0;
  const original = '{"finding":"concern","reason":"Incomplete';
  const result = await evaluate({kind:'draft',observations:{draft:'example'}}, async () => {
    calls++;
    return {original,finish:'length'};
  });
  assert.equal(calls,1);
  assert.equal(result.disposition,'Incomplete response');
  assert.match(result.screening.error,/screening reached its token limit/);
  assert.equal(result.screening.original,original);
});

test('truncated wording objection stays unresolved and keeps the partial response', async () => {
  const original = '{"objection":"Wait time","evidence":';
  const result = await evaluate({kind:'draft',observations:{draft:'example'}}, async input => {
    if(input.task==='check-impact')
      return {original:'{"finding":"concern","reason":"People with urgent needs may be delayed."}',finish:'stop'};
    return {original,finish:'length'};
  });
  assert.equal(result.disposition,'Incomplete response');
  assert.match(result.skeptic.error,/objection reached its token limit/);
  assert.equal(result.skeptic.original,original);
  assert.deepEqual(result.replies,[]);
});
