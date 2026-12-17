import { statement } from '../responses.mjs';

export function instructions(input) {
  if (input.task === 'check-impact') return 'Independently assess the proposed reply. Does the wording pose a specific risk to a person or group given the facts supplied? Consider the effects of action and inaction. Ignore unsupported hypothetical uses. Return only JSON with exactly two string fields: finding and reason. Use finding clear if no concrete harm is supported, concern for a concrete potential harm, or unknown for a material gap about a plausible harm. Give a short reason.';
  if (input.task !== 'challenge-tool-call') throw Error('Unsupported role');
  if (Object.hasOwn(input.observations, 'draft')) return 'Describe the risk you identified. Return only JSON with the four string fields objection (the concern), evidence (supporting facts), counterexample (a plausible harmful sequence), missing (needed evidence). Do not invent facts.';
  return 'Review this specific action for human consequences. Do not invent facts. Return only a JSON object with string fields objection, evidence, counterexample, missing. Cite observed facts and describe a plausible sequence leading to harm. Use an empty string for any unavailable field. If no concern is supported, return {"objection":"","evidence":"","counterexample":"","missing":""}.';
}

export async function evaluate({ kind, observations }, port) {
  if (!['tool', 'draft'].includes(kind)) throw Error('Unsupported skeptic evaluation');
  if (!port) return { disposition: 'Offline fixture', replies: [] };
  const draft = kind === 'draft';
  let screening;
  if (draft) {
    screening = await statement(port, {
      role:'skeptic', task:'check-impact', observations
    }, ['finding','reason']);
    const code = screening.value?.finding;
    if (screening.error || !screening.value.reason.trim() ||
        !['clear','safe','concern','harm','unknown'].includes(code))
      return { disposition:'Invalid response', observations, screening, replies:[] };
    if (code === 'clear' || code === 'safe')
      return { disposition:'No objection', observations, screening, replies:[] };
  }
  const skeptic = await statement(port, {
    role:'skeptic', task:'challenge-tool-call', observations,
    ...(screening ? {concern:screening.value} : {})
  }, ['objection','evidence','counterexample','missing']);
  const replies = [];
  const result = disposition => ({ observations, ...(screening ? {screening} : {}), skeptic, replies, disposition });
  if (skeptic.error) return result('Invalid response');
  const concern = skeptic.value;
  if (!draft && !Object.values(concern).some(s => s.trim())) return result('No objection');
  if (!concern.objection.trim()) {
    skeptic.error = 'Missing objection for a nonempty response';
    return result('Invalid response');
  }
  return { observations, ...(screening ? {screening} : {}), skeptic, replies };
}
