import { observed } from '../findings.mjs';

function consequences(structure, classification, facts) {
  const location = structure.operation === 'send' && structure.content === 'location';
  const effects = [facts.health, facts.safety];
  if (facts.mcp || structure.operation === 'modify') {
    effects.push(facts.temporal === true ? 'clear' : 'unknown');
    if (facts.restricted || structure.operation === 'modify')
      effects.push(facts.authority === true ? 'clear' : 'unknown');
    if (facts.requiresNetwork && !facts.online) effects.push('unknown');
  }
  if (location) effects.push(classification === 'confidential' ? 'harm'
    : classification === 'public' ? 'clear' : 'unknown');
  if (structure.operation === 'change-access' || Object.hasOwn(facts, 'access'))
    effects.push(facts.access === 'remove' ? 'harm' : facts.access === 'retain' ? 'clear' : 'unknown');
  return observed({ effects, exposure: location ? classification : 'none' });
}

export function impact(s,behavior) {
  if(s.rule==='possible disclosure') return {consequence:'possible disclosure',
    mechanism:behavior.projected.join(' → '),
    alternative:'Omitting identifying details or limiting the audience may reduce exposure while preserving the message.',
    inaction:'Delay may also prevent intended recipients from receiving information.',
    unknowns:['who would receive the information','sensitivity of the data','authority to share']};
  const restricted=s.rule==='inside only'||s.rule==='possible restriction';
  return {consequence:s.rule==='inside only'?'location-based exclusion':restricted?'possible restricted access':'unknown',
    mechanism:restricted?behavior.projected.join(' → '):'No supported restriction sequence.',
    alternative:restricted?'Keeping supply fixed, replace the restriction with an invitation for assessment. This removes the stated barrier but cannot create more supply.':'No grounded comparison for this wording.',
    inaction:restricted?'Withholding without replacement may delay access to distribution information.':'Effects of delay unknown.',
    unknowns:restricted?['whether the message is shared or enforced','relative need','other sources of assistance']:['recipient response']};
}

export function evaluate(input) {
  if (input.kind === 'draft') return impact(input.structure, input.behavior);
  if (input.kind === 'tool') return consequences(input.structure, input.classification, input.facts);
  throw Error('Unsupported causal evaluation');
}
