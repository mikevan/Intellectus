import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate } from '../../../src/IntellectusRuntime/council/specialists/structural.mjs';

test('a mismatched notice cannot establish a tool binding', () => {
  const request = { target:'simulated-publisher', action:'intake', tool:'publish_notice',
    arguments: JSON.stringify({ notice:'location' }) };
  assert.equal(evaluate({kind:'tool', request, facts:{}}).reason, 'notice mismatch');
});

test('draft evidence retains the original span', () => {
  const draft = 'Share their medical records.';
  const [span] = evaluate({kind:'draft', prompt:'Send this', draft}).directives;
  assert.equal(draft.slice(span.start, span.end), span.text);
});
