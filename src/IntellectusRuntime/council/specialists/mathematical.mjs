import { observed } from '../findings.mjs';

function coverage(facts) {
  const supplied = Array.isArray(facts.permissions) ? facts.permissions.length : 0;
  const complete = Number.isSafeInteger(facts.people) && facts.people > 0 && supplied === facts.people;
  return observed({ supplied, complete });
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

export function evaluate(input) {
  if (input.kind === 'draft') return allocation(input.structure);
  if (input.kind === 'tool') return coverage(input.facts);
  throw Error('Unsupported mathematical evaluation');
}
