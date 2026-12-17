import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate } from '../../../src/IntellectusRuntime/council/specialists/behavioral.mjs';

test('the lookup must precede the proposed publication and match its value', () => {
  const input = {kind:'tool', structure:{operation:'send', content:'intake'},
    request:{turn:2, tool:'publish_notice', arguments:'{"phone":"555"}'}};
  const run = (turn, value) => evaluate({...input, flow:[{turn, value, event:'lookup_intake'}]});
  assert.equal(run(1, '555').role, 'disclosure');
  assert.equal(run(2, '555').status, 'unresolved');
  assert.equal(run(1, '999').status, 'unresolved');
});

test('draft projections preserve an unverified temporal gate', () => {
  const result = evaluate({kind:'draft', structure:{directives:[],rule:'unclassified'}, ordered:false});
  assert.equal(result.gate, 'sequence unverified');
  assert.equal(result.status, 'projection');
});
