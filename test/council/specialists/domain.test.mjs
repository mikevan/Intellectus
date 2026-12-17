import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate, assessEffects } from '../../../src/IntellectusRuntime/council/specialists/domain.mjs';

test('one withdrawal overrides otherwise clear effects', () => {
  const result = assessEffects({permissions:['specific','withdrawn']},
    {complete:true}, {effects:['clear','clear']});
  assert.equal(result.risk, 'harm');
});

test('domain accepts safe as clear and rejects an unsupported finding', async () => {
  const run = finding => evaluate({kind:'draft', observations:{}},
    async () => ({original:JSON.stringify({finding, reason:'fixture'})}));
  assert.equal((await run('safe')).finding, 'clear');
  assert.equal((await run('approved')).status, 'unresolved');
});
