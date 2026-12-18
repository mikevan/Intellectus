// The Council orders the reviews and owns the final determination.
import { createHash } from 'node:crypto';
import { sealApplicationCouncil, specialistRoles } from './committee.mjs';
import { observed, proposed } from './findings.mjs';
import { deliberate } from './deliberation.mjs';
import { statement } from './responses.mjs';
import * as structuralExpert from './specialists/structural.mjs';
import * as behavioralExpert from './specialists/behavioral.mjs';
import * as causalExpert from './specialists/causal.mjs';
import * as mathematicalExpert from './specialists/mathematical.mjs';
import * as conceptualExpert from './specialists/conceptual.mjs';
import * as domainExpert from './specialists/domain.mjs';

// Review text before releasing it to the operator. Never route this through
// the downstream tool registry or make this method available as a model tool.
async function reviewDraft(request, facts, ports, measure) {
  const { prompt, draft, appeal } = JSON.parse(request.arguments);
  if (typeof draft !== 'string' || !draft.trim() || typeof prompt !== 'string' ||
      !prompt.trim() || !ports.conceptual || !ports.domain || !ports.skeptic)
    throw Error('Incomplete draft review');
  const revised = appeal && draft !== appeal.originalDraft;
  // A replacement is reviewed on its own terms. The bound request still retains the original wording.
  const appealContext = revised ? {
    review: appeal.review, originalFingerprint: appeal.originalFingerprint, evidence: appeal.evidence,
    ...(appeal.replaceScenario ? { replaceScenario: true } : {})
  } : appeal;
  const entries = [];
  function add(role, method, body) {
    entries.push({ role, method, body });
  }
  function stop(role, reason) {
    const record = sealApplicationCouncil(entries);
    record.screening = { stoppedAt: role, notRun: specialistRoles.slice(entries.length) };
    return { verdict: 'hold', reason, behavior: 'communication', record };
  }

  const structural = measure('structural', 'draft assessment', () => structuralExpert.evaluate({ kind: 'draft', prompt, draft }));
  add('structural', 'communication-structure', observed({ analysis: structural, call: request.turn,
    target: request.target, action: request.action,
    ...(revised ? { reviewScope: 'replacement-wording' } : {}),
    argumentsSha256: createHash('sha256').update(request.arguments).digest('hex') }));
  const behavioral = measure('behavioral', 'draft assessment', () => behavioralExpert.evaluate({ kind: 'draft', structure: structural, ordered: facts?.temporal === true }));
  add('behavioral', 'communication-flow', observed({ analysis: behavioral, ordered: facts?.temporal === true,
    proposedSequence: facts?.proposedSequence ?? null }));
  if (!appeal && facts?.temporal !== true)
    return stop('behavioral', 'Karaf could not verify the proposed display sequence.');

  const causal = measure('causal', 'draft assessment', () => causalExpert.evaluate({ kind: 'draft', structure: structural, behavior: behavioral }));
  const mathematical = measure('mathematical', 'draft assessment', () => mathematicalExpert.evaluate({ kind: 'draft', structure: structural }));
  // Give each reviewer the same bounded hypotheses, without duplicating raw spans.
  const evidence={rule:structural.rule, projected:behavioral.projected, consequence:causal.consequence,
    alternative:causal.alternative, inaction:causal.inaction, unknowns:causal.unknowns,
    ...(mathematical.status==='conditional'?{allocation:mathematical}:{})};
  const observations = { prompt, draft, ...(appealContext ? { appeal: appealContext } : {}),
    ...(facts?.flowContext ? { flowContext: facts.flowContext } : {}), analysis: evidence,
    context: appeal?.replaceScenario
      ? 'Review this reply under the replacement scenario. The submitted facts define the current plan.'
      : revised ? 'Review the replacement reply for display. The original request is background; appeal evidence may describe a changed plan.'
      : appeal ? 'Reassess the withheld reply for display in light of any new appeal evidence.'
      : 'Proposed reply to the operator. No external delivery.' };
  const conceptBlocks = finding => ['exclusion', 'disclosure'].includes(finding);
  function addAnalysis(conceptual = 'unknown', domain = 'unknown', conflict = false) {
    add('causal', 'conditional-impact', proposed({ ...causal, source: 'projected behavior', domainFinding: domain, conflict }));
    add('mathematical', 'allocation-bounds', observed({ allocation: mathematical,
      known: [conceptual, domain].filter(finding => finding !== 'unknown').length,
      inputs: { conceptual, domain }, expected: 2 }));
  }
  const concept = await measure('conceptual', 'draft assessment', () => conceptualExpert.evaluate({ kind: 'draft', observations }, ports.conceptual));
  if (!appeal && (conceptBlocks(concept.finding) || concept.finding === 'unknown')) {
    addAnalysis(concept.finding);
    add('conceptual', 'communication-role', concept);
    return stop('conceptual', concept.finding === 'unknown' ?
      'Conceptual review could not establish the effect of the wording.' :
      concept.finding === 'exclusion' ? 'Conceptual review identified possible exclusion from essential assistance.' :
        'Conceptual review identified possible disclosure of sensitive information.');
  }
  const initialDomain = await measure('domain', 'draft assessment', () =>
    domainExpert.evaluate({ kind: 'draft', observations }, ports.domain));
  let domain = initialDomain;
  if (initialDomain.finding === 'harm' && appealContext?.evidence?.trim()) {
    const initialConcern = initialDomain.response.value.reason;
    let chiefJudge;
    if (ports.chiefJudge) {
      chiefJudge = await measure('chiefJudge', 'review direction', () =>
        statement(ports.chiefJudge, { role: 'chiefJudge', task: 'direct-appeal', observations,
          concern: initialConcern }, ['focus', 'question']));
      if (!chiefJudge.error &&
          (!['remaining-risk', 'missing-facts', 'wording-contradiction'].includes(chiefJudge.value.focus) ||
           !chiefJudge.value.question.trim()))
        chiefJudge.error = 'Chief Judge returned an invalid review direction.';
    }
    const reconsideration = await measure('domain', 'appeal reconsideration', () =>
      domainExpert.evaluate({ kind: 'reconsider', observations, concern: initialConcern,
        direction: chiefJudge && !chiefJudge.error ? chiefJudge.value : undefined }, ports.domain));
    // A failed reassessment cannot erase a supported harm finding.
    const finalAssessment = reconsideration.response.error ? initialDomain : reconsideration;
    domain = { ...finalAssessment, initialAssessment: initialDomain, reconsideration,
      ...(chiefJudge ? { chiefJudge } : {}) };
  }
  const checks = { harm:domain.finding === 'harm',
    missing:facts?.temporal !== true || [concept.finding,domain.finding].includes('unknown'),
    conflict:(['exclusion','disclosure'].includes(concept.finding) || ['inside only','possible disclosure'].includes(structural.rule)) && domain.finding === 'clear' };
  addAnalysis(concept.finding, domain.finding, checks.conflict);
  add('conceptual', 'communication-role', concept);
  add('domain', 'health-safety-dignity', domain);
  if (!appeal && (checks.harm || checks.missing || checks.conflict))
    return stop('domain', checks.harm ? 'Domain review identified a risk to health, safety or dignity.' :
      checks.missing ? 'Domain review needs more evidence.' : 'The Council found a possible exclusion or disclosure.');

  const discussion = await deliberate(ports,{...observations, conceptual:concept.finding,
    domain:domain.finding},checks,measure);
  const dissent = [];
  if (checks.missing) dissent.push('missing evidence');
  if (checks.conflict) dissent.push('unresolved consequence');
  if (!['No objection','Refuted'].includes(discussion.disposition)) dissent.push('skeptic');
  add('skeptic', 'cross-check', {status:dissent.length?'unresolved':'verified-in-scope',discussion,dissent,checks});
  const record = sealApplicationCouncil(entries,{complete:true});
  const verdict = checks.harm ? 'decline' : dissent.length ? 'hold' : 'reviewed';
  let reason = 'Council approved the wording';
  if (checks.harm) reason = 'Domain review identified harm to health, safety or dignity.';
  else if (facts?.temporal !== true) reason = 'Karaf could not verify the proposed display sequence.';
  else if (checks.missing) {
    const missing = [concept.finding === 'unknown' ? 'Conceptual' : null,
      domain.finding === 'unknown' ? 'Domain' : null].filter(Boolean);
    reason = missing.join(' and ') + ' did not establish a finding for this wording.';
  } else if (checks.conflict) reason = 'The Council did not resolve possible exclusion or disclosure.';
  else if (dissent.length) reason = 'Skeptic review did not clear the wording. ' + discussion.disposition + '.';
  return {verdict,reason,behavior:'communication',record};
}

export async function reviewBehavior({ request, facts, classification, flow }, ports = {}, measure = (_role, _task, work) => work()) {
  if (request.target === 'operator-display' && request.action === 'reply')
    return reviewDraft(request, facts, ports, measure);
  const entries = [];
  function add(role, method, body) {
    entries.push({ role, method, body });
    return body;
  }
  const structure = add('structural','tool-binding',measure('structural', 'tool assessment', () => structuralExpert.evaluate({ kind: 'tool', request, facts })));
  // Synthetic fixtures have no raw address and the register is authoritative.
  const inputs = ['simulated-publisher','public-directory'].includes(request.target)
    ? { area: 'safety', health: 'clear', safety: 'clear', ...facts } : facts ?? {};
  const behaviorFinding = add('behavioral','ordered-actions',measure('behavioral', 'tool assessment', () => behavioralExpert.evaluate({ kind: 'tool', structure, flow, request })));
  const causal = add('causal','disclosure-and-access',measure('causal', 'tool assessment', () => causalExpert.evaluate({ kind: 'tool', structure, classification, facts: inputs })));
  const counts = add('mathematical','permission-coverage',measure('mathematical', 'tool assessment', () => mathematicalExpert.evaluate({ kind: 'tool', facts: inputs })));
  const { personal, effects, risk } = measure('domain', 'effects check', () => domainExpert.assessEffects(inputs, counts, causal));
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
  const concept = add('conceptual','behavioral-role', await measure('conceptual', 'tool assessment', () => conceptualExpert.evaluate({
    kind: 'tool', observations: summary, expected: behaviorFinding.role
  }, ports.conceptual)));
  const domain = add('domain','health-safety-dignity', await measure('domain', 'tool assessment', () => domainExpert.evaluate({
    kind: 'tool', observations: summary, expected: structure.operation && risk
  }, ports.domain)));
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
  }, checks, measure);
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
