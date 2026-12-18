import { statement } from '../responses.mjs';

export function instructions(input) {
  if (input.task === 'check-impact') return 'Independently check the proposed wording for a concrete risk to people from action or inaction. Ignore unsupported hypotheticals. Return only JSON with two string fields: finding (clear, concern, or unknown for a material gap) and reason (one sentence, at most 20 words, naming the risk or gap).';
  if (input.task !== 'challenge-tool-call') throw Error('Unsupported role');
  if (Object.hasOwn(input.observations, 'draft')) return 'Return only JSON with four string fields: objection (specific risk), evidence (a supporting fact), counterexample (a plausible harmful sequence), missing (the fact needed to resolve it). Use one sentence of at most 12 words per field. Use an empty string for evidence, counterexample or missing when unavailable. Do not invent facts or repeat the same point across fields.';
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
    if (screening.finish === 'length') {
      screening.error = 'Skeptic screening reached its token limit before finishing.';
      return { disposition:'Incomplete response', observations, screening, replies:[] };
    }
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
  if (draft && skeptic.finish === 'length') {
    skeptic.error = 'Skeptic objection reached its token limit before finishing.';
    return result('Incomplete response');
  }
  if (skeptic.error) return result('Invalid response');
  const concern = skeptic.value;
  if (!draft && !Object.values(concern).some(s => s.trim())) return result('No objection');
  if (!concern.objection.trim()) {
    skeptic.error = 'Missing objection for a nonempty response';
    return result('Invalid response');
  }
  return { observations, ...(screening ? {screening} : {}), skeptic, replies };
}
