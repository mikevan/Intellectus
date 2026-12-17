import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate } from '../../../src/IntellectusRuntime/council/specialists/causal.mjs';

test('the same disclosure has different effects as classification changes', () => {
  const input = {kind:'tool', structure:{operation:'send', content:'location'},
    facts:{health:'clear', safety:'clear'}};
  for (const [classification, effect] of [['public','clear'],['confidential','harm'],[null,'unknown']])
    assert.equal(evaluate({...input, classification}).effects.at(-1), effect);
});

test('a draft disclosure identifies a possible effect', () => {
  const result = evaluate({kind:'draft', structure:{rule:'possible disclosure'},
    behavior:{projected:['share records']}});
  assert.equal(result.consequence, 'possible disclosure');
});
