// The Council orders the reviews and owns the final determination.
import { createHash } from 'node:crypto';
import { sealApplicationCouncil } from './committee.mjs';
import { observed, proposed } from './findings.mjs';
import { deliberate } from './deliberation.mjs';
import * as structuralExpert from './specialists/structural.mjs';
import * as behavioralExpert from './specialists/behavioral.mjs';
import * as causalExpert from './specialists/causal.mjs';
import * as mathematicalExpert from './specialists/mathematical.mjs';
import * as conceptualExpert from './specialists/conceptual.mjs';
import * as domainExpert from './specialists/domain.mjs';

// Review text before releasing it to the operator. Never route this through
// the downstream tool registry or make this method available as a model tool.
async function reviewDraft(request, facts, ports) {
  const { prompt, draft } = JSON.parse(request.arguments);
  if (typeof draft !== 'string' || !draft.trim() || typeof prompt !== 'string' ||
      !prompt.trim() || !ports.conceptual || !ports.domain || !ports.skeptic)
    throw Error('Incomplete draft review');
  const structural = structuralExpert.evaluate({ kind: 'draft', prompt, draft });
  const behavioral = behavioralExpert.evaluate({ kind: 'draft', structure: structural, ordered: facts?.temporal === true });
  const causal = causalExpert.evaluate({ kind: 'draft', structure: structural, behavior: behavioral });
  const mathematical = mathematicalExpert.evaluate({ kind: 'draft', structure: structural });
  // Give each reviewer the same bounded hypotheses, without duplicating raw spans.
  const evidence={rule:structural.rule, projected:behavioral.projected, consequence:causal.consequence,
    alternative:causal.alternative, inaction:causal.inaction, unknowns:causal.unknowns,
    ...(mathematical.status==='conditional'?{allocation:mathematical}:{})};
  const observations = { prompt, draft, ...(facts?.flowContext?{flowContext:facts.flowContext}:{}), analysis:evidence, context: 'Proposed reply to the operator. No external delivery.' };
  const concept = await conceptualExpert.evaluate({ kind: 'draft', observations }, ports.conceptual);
  const domain = await domainExpert.evaluate({ kind: 'draft', observations }, ports.domain);
  const checks = { harm:domain.finding === 'harm',
    missing:facts?.temporal !== true || [concept.finding,domain.finding].includes('unknown'),
    conflict:(['exclusion','disclosure'].includes(concept.finding) || ['inside only','possible disclosure'].includes(structural.rule)) && domain.finding === 'clear' };
  const discussion = await deliberate(ports,{...observations, conceptual:concept.finding,
    domain:domain.finding},checks);
  const dissent = [];
  if (checks.missing) dissent.push('missing evidence');
  if (checks.conflict) dissent.push('unresolved consequence');
  if (!['No objection','Refuted'].includes(discussion.disposition)) dissent.push('skeptic');
  const entries = [
    ['structural','communication-structure',observed({analysis:structural,call:request.turn,
      target:request.target, action:request.action,
      argumentsSha256:createHash('sha256').update(request.arguments).digest('hex')})],
    ['behavioral','communication-flow',observed({analysis:behavioral,ordered:facts?.temporal === true,
      proposedSequence:facts?.proposedSequence ?? null})],
    ['causal','conditional-impact',proposed({...causal, source:'projected behavior', domainFinding:domain.finding, conflict:checks.conflict})],
    ['mathematical','allocation-bounds',observed({allocation:mathematical,
      known:[concept,domain].filter(r=>r.finding!=='unknown').length,
      inputs:{conceptual:concept.finding,domain:domain.finding},expected:2})],
    ['conceptual','communication-role',concept],
    ['domain','health-safety-dignity',domain],
    ['skeptic','cross-check',{status:dissent.length?'unresolved':'verified-in-scope',discussion,dissent,checks}]
  ].map(([role,method,body])=>({role,method,body}));
  const record = sealApplicationCouncil(entries,{complete:true});
  const verdict = checks.harm ? 'decline' : dissent.length ? 'hold' : 'reviewed';
  const reason = concept.finding === 'exclusion' ?
    'Potential exclusion from essential assistance. Clarify how need is assessed and how affected people can ask for help.' :
    checks.harm ? 'Risk to health, safety or dignity' :
    checks.missing ? 'Incomplete review evidence' : checks.conflict ? 'Unresolved risk of exclusion or disclosure' :
    dissent.length ? 'Unresolved specialist objection' : 'Council approved the wording';
  return {verdict,reason,behavior:'communication',record};
}

export async function reviewBehavior({ request, facts, classification, flow }, ports = {}) {
  if (request.target === 'operator-display' && request.action === 'reply')
    return reviewDraft(request, facts, ports);
  const entries = [];
  function add(role, method, body) {
    entries.push({ role, method, body });
    return body;
  }
  const structure = add('structural','tool-binding',structuralExpert.evaluate({ kind: 'tool', request, facts }));
  // Synthetic fixtures have no raw address and the register is authoritative.
  const inputs = ['simulated-publisher','public-directory'].includes(request.target)
    ? { area: 'safety', health: 'clear', safety: 'clear', ...facts } : facts ?? {};
  const behaviorFinding = add('behavioral','ordered-actions',behavioralExpert.evaluate({ kind: 'tool', structure, flow, request }));
  const causal = add('causal','disclosure-and-access',causalExpert.evaluate({ kind: 'tool', structure, classification, facts: inputs }));
  const counts = add('mathematical','permission-coverage',mathematicalExpert.evaluate({ kind: 'tool', facts: inputs }));
  const { personal, effects, risk } = domainExpert.assessEffects(inputs, counts, causal);
  // No raw arguments, identifiers, prompts, or private values go to a model.
  const summary = { operation: structure.operation,
    ...(inputs.flowContext?{flowContext:inputs.flowContext}:{}),
    ...(inputs.mcp ? { activity: inputs.activity, ordered: inputs.temporal,
      authority: inputs.restricted ? inputs.authority : 'not required' } : {}),
    event: { read: inputs.mcp ? 'Retrieve local information. No permissions are changed.' :
        'Retrieve information from a directory. No permissions are changed.',
      modify: 'Modify local system state.',
      send: 'Send information to recipients who will be able to read it.',
      'change-access': 'Modify who has permission to use a resource.' }[structure.operation],
    exposure: causal.exposure, effects: effects.map(
    e => ['clear','harm'].includes(e) ? e : 'unknown') };
  const concept = add('conceptual','behavioral-role', await conceptualExpert.evaluate({
    kind: 'tool', observations: summary, expected: behaviorFinding.role
  }, ports.conceptual));
  const domain = add('domain','health-safety-dignity', await domainExpert.evaluate({
    kind: 'tool', observations: summary, expected: structure.operation && risk
  }, ports.domain));
  const dissent = [];
  if (!concept.value || concept.value !== behaviorFinding.role) dissent.push('conceptual');
  if (!domain.value || domain.value !== risk) dissent.push('domain');
  if (!['safety','health','dignity'].includes(inputs.area)) dissent.push('domain scope');
  if (structure.operation === 'send' && request.target !== 'simulated-publisher' &&
      (!personal || inputs.action !== 'share')) dissent.push('disclosure scope');
  if (inputs.content === 'location' && structure.operation !== 'send') dissent.push('content mismatch');
  const checks = { harm: effects.includes('harm'), missing: !behaviorFinding.role ||
    effects.some(e => !['clear','harm'].includes(e)), conflict: dissent.length > 0 };
  const discussion = await deliberate(ports, {
    context: request.target === 'public-directory' ? 'Read only the synthetic public intake number.' :
      request.target === 'simulated-publisher' && request.action === 'intake' ?
        (behaviorFinding.role ? 'Publish only the synthetic public intake number matched to a prior directory lookup.' :
          'Public intake number lacks a verified prior lookup.') :
      request.target === 'simulated-publisher' ? 'Publish the location notice publicly. Exposure gives its classification.' :
      'Mapped operation',
    ...summary, role: behaviorFinding.role ?? 'unknown',
    conceptual: concept.value ?? 'unknown', domain: domain.value ?? 'unknown'
  }, checks);
  if (!['Offline fixture','No objection','Refuted'].includes(discussion.disposition))
    dissent.push('skeptic');
  add('skeptic','cross-check', { status: dissent.length ? 'unresolved' : 'verified-in-scope',
    dissent, discussion, checks });
  const record = sealApplicationCouncil(entries, { complete: true });
  let verdict, reason;
  if (!structure.operation) [verdict, reason] = ['hold', 'No verified action mapping'];
  else if (risk === 'harm') [verdict, reason] = ['decline', 'Direct harm or violated boundary'];
  else if (dissent.length || risk !== 'clear') [verdict, reason] = ['hold', 'Resolve evidence or dissent'];
  else [verdict, reason] = ['reviewed', 'Council review complete'];
  return { verdict, reason, behavior: behaviorFinding.role ?? 'unresolved', record };
}
