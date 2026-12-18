import * as conceptual from './specialists/conceptual.mjs';
import * as domain from './specialists/domain.mjs';
import * as skeptic from './specialists/skeptic.mjs';

export async function deliberate(ports, observations, checks, measure = (_role, _task, work) => work()) {
  const kind = Object.hasOwn(observations, 'draft') ? 'draft' : 'tool';
  const challenge = await measure('skeptic', 'cross-check', () => skeptic.evaluate({ kind, observations }, ports.skeptic));
  if (challenge.disposition) return challenge;
  const concern = challenge.skeptic.value;
  const { replies } = challenge;
  const result = disposition => ({ ...challenge, disposition });
  // Sequential replies share one local inference worker.
  for (const [role, specialist] of Object.entries({ conceptual, domain })) {
    replies.push(await measure(role, 'objection reply', () =>
      specialist.evaluate({ kind: 'reply', observations, concern }, ports[role])));
  }
  if (replies.some(r => r.error)) return result('Incomplete deliberation');
  if (replies.every(r => r.value.stance === 'uphold')) return result('Upheld');
  if (!Object.values(checks).some(Boolean) && replies.every(r => r.value.stance === 'refute'))
    return result('Refuted');
  return result('Unresolved');
}
