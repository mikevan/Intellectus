import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate } from '../../../src/IntellectusRuntime/council/specialists/mathematical.mjs';

test('permission coverage requires a count for each person', () => {
  const run = people => evaluate({kind:'tool', facts:{people, permissions:['specific']}});
  assert.equal(run(1).complete, true);
  assert.equal(run(2).complete, false);
  assert.equal(run(undefined).complete, false);
});

test('capacity bounds require comparable populations', () => {
  const quantities = [{kind:'inside',count:20,boundary:'camp'},
    {kind:'outside',count:4,boundary:'camp'}, {kind:'capacity',count:20}];
  const run = () => evaluate({kind:'draft', structure:{resources:['food'],quantities}});
  assert.deepEqual(run().outsideRange, [0,4]);
  quantities[1].boundary = 'district';
  assert.equal(run().status, 'unknown');
});
