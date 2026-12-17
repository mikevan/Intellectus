import { proposed, unresolved } from './findings.mjs';

// Preserve the exact completion separately from its interpretation, even on failure.
export async function statement(port, input, fields) {
  let original = null, finish = null;
  try {
    ({ original, finish = null } = await port(input));
  } catch {
    return { original, finish, error: 'Specialist unavailable' };
  }
  if (finish && finish !== 'stop') return { original, finish, error: 'Incomplete response' };
  if (typeof original !== 'string') return { original: null, finish, error: 'No text response' };
  let value;
  try { value = JSON.parse(original); }
  catch { return { original, finish, error: 'Invalid JSON' }; }
  if (!value || Object.keys(value).length !== fields.length ||
      fields.some(f => typeof value[f] !== 'string' || value[f].length > 2000))
    return { original, finish, error: 'Expected string fields ' + fields.join(', ') };
  return { original, finish, value };
}

export async function hypothesis(port, role, observations, vocabulary, choices) {
  const result = await port({ role, vocabulary, observations,
    task: 'Classify this synthetic action. Set hypothesis to exactly one of: ' + choices.join(', ') });
  if (!choices.includes(result?.hypothesis)) return unresolved('invalid hypothesis');
  return proposed({ value: result.hypothesis, source: 'specialist' });
}

export async function assess(port, role, observations, labels, normalize = value => value) {
  const response = await statement(port, { role, task:'assess-draft', observations }, ['finding','reason']);
  const finding = normalize(response.value?.finding);
  const valid = !response.error && labels.includes(finding) && response.value.reason.trim();
  return { status: valid ? 'proposed' : 'unresolved', response, finding: valid ? finding : 'unknown' };
}

export async function answer(port, role, observations, concern) {
  const reply = await statement(port, {
    role, task: 'answer-objection', observations, concern
  }, ['stance','reason']);
  if (!reply.error && (!['uphold','refute','unresolved'].includes(reply.value.stance) ||
      !reply.value.reason.trim())) reply.error = 'Expected a stance and a reason';
  return { role, ...reply };
}
