import assert from 'node:assert/strict';
import {contract} from '../research/knowledge/knowledge.mjs';
import {observeFixture, discoverAffine, predict} from '../research/knowledge/observation.mjs';
import {deliberate} from '../research/knowledge/revision.mjs';

const scope = contract([['0','4'],['-2','2']]);
const training = observeFixture('python', scope, [['0','-2'],['1','-2'],['0','-1']]);
const discovered = discoverAffine(scope, training.rows);
assert.equal(discovered.status, 'proposed');
// Seed the same false claim as revision.test.mjs. No live model participates.
const seed = {type:'affine-integer-v1', intercept:'11', coefficients:['3','5']};
const result = await deliberate(scope, {conceptual: async feedback => ({
  hypothesis: JSON.stringify({hypothesis:'candidate',
    candidate:feedback.counterexample ? discovered.candidate : seed})
})}, 1);
const first = result.initial.deliberation.results.find(r => r.role === 'conceptual');
const revised = result.rounds[0].checked.results[0];
assert.equal(first.status, 'contradicted');
assert.equal(revised.status, 'verified-in-scope');
assert.equal(revised.original.revisionOf, first.claimDigest);
const python = observeFixture('python', scope).rows;
const typescript = observeFixture('typescript', scope).rows;
assert.deepEqual(python, typescript);
assert.equal(python.length, 25);
const comparisons = python.map(({input, outcome}, i) => {
  const corrected = predict(revised.original.candidate, input);
  assert.equal(corrected, outcome.value);
  return {input, initial:predict(seed,input), python:outcome.value,
    typescript:typescript[i].outcome.value, corrected};
});
console.log(JSON.stringify({
  scope:scope.bounds, training:training.rows, initial:first, revised, comparisons
}, null, 2));
