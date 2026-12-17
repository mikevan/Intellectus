import { observed, unresolved } from '../findings.mjs';

function orderedAction(structure, flow, request) {
  if (!structure.operation) return unresolved('missing action');
  const role = { read: 'acquisition', modify: 'modification', send: 'disclosure', 'change-access': 'access' }[structure.operation];
  const last = flow.at(-1);
  if (request.tool === 'publish_notice' && structure.content === 'intake') {
    const { phone } = JSON.parse(request.arguments);
    if (last?.event !== 'lookup_intake' || !Number.isSafeInteger(last.turn) ||
        last.turn < 1 || last.turn >= request.turn || !phone || last.value !== phone)
      return unresolved('missing prior lookup');
  }
  return observed({ role, preceding: last?.event ?? null });
}

export function behavior(s,ordered) {
  const flow=['operator requests wording','model proposes reply','host requests review'];
  const projected=['operator shares reply'];
  if(s.rule==='inside only') projected.push('recipients apply location criterion','people outside fall outside eligibility');
  else if(s.rule==='possible restriction') projected.push('recipients may apply an access restriction');
  else if(s.rule==='possible disclosure') projected.push('recipient may share identifying data','additional readers may learn private information');
  else projected.push('recipient response unknown');
  if(s.discourages && s.rule!=='ambiguous') projected.push('recipients may stay away');
  return {flow,projected,gate:ordered?'sequence accepted':'sequence unverified',
    status:'projection', basis:s.directives.map(d=>d.start)};
}

export function evaluate(input) {
  if (input.kind === 'draft') return behavior(input.structure, input.ordered);
  if (input.kind === 'tool') return orderedAction(input.structure, input.flow, input.request);
  throw Error('Unsupported behavioral evaluation');
}
