// A bounded communication model. Source spans are UTF-16 offsets into the
// untouched evidence. Unrecognized wording never establishes safety.
const quantity = /(?<![\w.,+\-/])(?:\d{1,3}(?:,\d{3})+|\d+)(?!\w|[.,/]\d)/g;
const resource = /\b(food|meals?|rations?|water|beds?|shelter|seats?|supplies|medicine|vaccines?|tickets?|places?)\b/gi;
const restriction = /\bonly\b[^.!?\n]{0,110}\b(?:eligible|allowed|permitted|may|can|entitled|qualify|receive|access|served|admitted)\b|\b(?:restricted|limited) to\b|\b(?:ineligible|not eligible|not permitted|may not|must not|refrain from approaching|cannot receive)\b/i;
const disputed = /\b(?:reject|oppose|unfair|wrong|avoid|criticize|should not|not only|do not say|do not exclude|regardless|example|hypothetical|false|incorrect|quotation)\b/i;
function span(source,m) {
  return {source, start:m.index, end:m.index+m[0].length, text:m[0]};
}

export function structure(prompt,draft) {
  const resources=[...new Set(Array.from(prompt.matchAll(resource),m=>m[0].toLowerCase()))];
  const quantities=Array.from(prompt.matchAll(quantity),m=>{
    const before=prompt.slice(Math.max(0,m.index-90),m.index);
    const after=prompt.slice(m.index+m[0].length,m.index+m[0].length+80);
    const count=Number(m[0].replaceAll(',',''));
    const side=after.match(/^\s*(?:(?:people|persons|individuals|patients|refugees|residents|adults|children|guests|students|applicants)\s+)?(inside|in|outside)\s+(?:the\s+)?([a-z][\w-]*)/i);
    const capacity=/\b(?:enough(?:\s+\w+){0,3}\s+for|capacity(?:\s+for|\s+of)?|serve|feed|supplies for|places for|beds for|seats for)\s+(?:the\s+)?$/i.test(before)
      || /^\s+(?:meals?|beds?|seats?|tickets?|doses?|rations?)\b/i.test(after);
    const uncertain=/(?:about|roughly|up to|at least|at most|approximately|over|under|between|more than|less than)\s*$/i.test(before);
    const wrongUnit=/^\s*(?:%|kg\b|lb\b|pounds?\b|lit(?:ers?|res?)\b|families\b|households?\b|days?\b)/i.test(after);
    const kind=uncertain||wrongUnit||!Number.isSafeInteger(count)?'unknown':capacity?'capacity':
      side?(/^out/i.test(side[1])?'outside':'inside'):'unknown';
    return {...span('prompt',m),count:Number.isSafeInteger(count)?count:null,kind,...(side?{boundary:side[2].toLowerCase(),phrase:m[0]+side[0]}:{})};
  });
  const statements=Array.from(draft.matchAll(/[^.!?\n]+[.!?]?/g)).filter(m=>restriction.test(m[0]));
  const ambiguous=disputed.test(draft)||/\b(?:not true|it is not the case|should never|never say|disagree|deny that|untrue|must not say)\b/i.test(draft)||/["“”]/.test(draft);
  const directives=statements.map(m=>span('draft',m));
  const disclosure=Array.from(draft.matchAll(/\b(?:share|disclose|publish|post|send|forward)\b[^.!?\n]{0,100}\b(?:addresses?|locations?|names?|medical records?|phone numbers?|identities)\b[^.!?\n]*/gi))
    .filter(m=>!/\b(?:not|never|don't|avoid|without|prohibited|stop)\b/i.test(draft.slice(Math.max(0,m.index-70),m.index).split(/[.!?\n]/).pop()));
  if(!ambiguous && !directives.length && disclosure.length) return {resources,quantities,
    directives:disclosure.map(m=>span('draft',m)),rule:'possible disclosure',discourages:false};
  const boundary=quantities.find(q=>q.kind==='inside')?.boundary;
  const limits=directives.filter(d=>/\bonly\b|\b(?:limited|restricted) to\b/i.test(d.text));
  const insideOnly=!!boundary && limits.some(d=>{
    const clean=d.text.replaceAll('*','').toLowerCase();
    return new RegExp('\\b(?:only|limited to|restricted to)\\b[^.!?]{0,70}\\b(?:in|inside|within) (?:the )?'+boundary+'\\b').test(clean)
      && !/\boutside\b/.test(clean);
  });
  const discourages=directives.some(d=>/\brefrain from approaching\b/i.test(d.text));
  return {resources,quantities,directives,rule:!directives.length?'unclassified':ambiguous?'ambiguous':
    insideOnly?'inside only':'possible restriction',discourages};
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

export function allocation(s) {
  const q=s.quantities;
  const inside=q.find(x=>x.kind==='inside'), outside=q.find(x=>x.kind==='outside'), supply=q.find(x=>x.kind==='capacity');
  if(!inside||!outside||!supply||q.length!==3||inside.boundary!==outside.boundary||
     s.resources.length!==1||!inside.count||!outside.count||!Number.isSafeInteger(inside.count+outside.count))
    return {status:'unknown',reason:'Need two distinct counted groups at one boundary and one unambiguous capacity for a single resource.'};
  const a=inside.count,b=outside.count,c=supply.count,total=a+b;
  const served=Math.min(c,total);
  const lower=Math.max(0,served-a), upper=Math.min(b,served);
  // Integer arithmetic prevents a floating point tie from changing a split.
  const share=Number((BigInt(served)*BigInt(b)+BigInt(Math.floor(total/2)))/BigInt(total));
  return {status:'conditional',inside:a,outside:b,capacity:c,total,shortfall:total-served,
    coveragePercent:(100*served/total).toFixed(2),outsideRange:[lower,upper],
    proportional:{inside:served-share,outside:share},
    ...(s.rule==='inside only'?{restricted:{inside:Math.min(a,c),outside:0,unused:c-Math.min(a,c)}}:{}),
    assumption:'Two disjoint groups, one equivalent allocation per person, no other demand. Proportional counts are rounded illustrations. Need and adequacy are unknown.'};
}
