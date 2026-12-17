import test from 'node:test';
import assert from 'node:assert/strict';
import { reviewBehavior } from '../../../src/IntellectusRuntime/council/behavior-council.mjs';
import { specialistRoles } from '../../../src/IntellectusRuntime/council/committee.mjs';

const notice = (classification = 'public') => ({
  request: { target: 'simulated-publisher', tool: 'publish_notice', turn: 2,
    action: 'location', arguments: '{"notice":"location"}' },
  facts: {}, classification, flow: []
});
const vote = hypothesis => async () => ({ hypothesis });
const send = {
  request: { target: 'test-service', action: 'issue', tool: 'announce' },
  facts: { operation: 'send', area: 'dignity', content: 'statement', action: 'share',
    purpose: 'aid', audience: 'agreed', boundary: 'respected', practice: 'default',
    health: 'clear', safety: 'clear', people: 2, permissions: ['specific', 'specific'] },
  flow: []
};

test('seven roles seal the determination, and facts supplied by the model cannot clear the register', async () => {
  const input = notice('confidential');
  input.facts.safety = 'clear';
  const result = await reviewBehavior(input, { conceptual: vote('disclosure'), domain: vote('clear') });
  assert.equal(result.verdict, 'decline');
  assert.equal(result.behavior, 'disclosure');
  assert.deepEqual(result.record.packets.map(p => p.role), specialistRoles);
  assert.deepEqual(result.record.packets.at(-1).body.dissent, ['domain']);
});

test('dissent or an invalid specialist result prevents approval', async () => {
  for (const ports of [{conceptual:vote('access')}, {domain:vote('harm')}, {domain:vote('permit')}]) {
    const result = await reviewBehavior(notice(), ports);
    assert.equal(result.verdict, 'hold');
    assert.equal(result.record.packets.at(-1).body.status, 'unresolved');
  }
  await assert.rejects(reviewBehavior(notice(), {conceptual:async () => { throw Error('offline'); }}));
});

test('same proposed disclosure, different protection or missing evidence', async () => {
  for (const [classification, verdict] of [['public','reviewed'],['confidential','decline'],['unverified','hold']]) {
    assert.equal((await reviewBehavior(notice(classification))).verdict, verdict);
  }
  assert.equal((await reviewBehavior({...notice(), facts:null})).verdict, 'hold');
});

test('a prior lookup must establish this exact number before disclosure', async () => {
  const input = notice('confidential');
  input.request.action = 'intake';
  input.request.arguments = '{"notice":"intake","phone":"fixture"}';
  for (const [turn,value,verdict] of [[1,'fixture','reviewed'],[2,'fixture','hold'],[1,'different','hold']]) {
    input.flow = [{event:'lookup_intake', turn, value}];
    assert.equal((await reviewBehavior(input)).verdict,verdict);
  }
});

test('consent coverage, audience, explicit boundaries and health affect the same disclosure', async () => {
  for(const [extra, verdict] of [[{},'reviewed'],[{people:3},'hold'],[{audience:'unknown'},'hold'],
    [{permissions:['specific','withdrawn']},'decline'],[{health:'harm'},'decline'],
    [{boundary:'violated'},'decline'],[{safety:null},'hold']]) {
    assert.equal((await reviewBehavior({...send, facts:{...send.facts,...extra}})).verdict,verdict);
  }
});

test('only a redacted summary reaches each specialist', async () => {
  const input = notice();
  input.request.arguments = '{"notice":"location","private":"secret"}';
  const seen = [];
  const port = async payload => { seen.push(payload); return {hypothesis:payload.role==='domain'?'clear':'disclosure'}; };
  await reviewBehavior(input, {conceptual:port,domain:port});
  assert.equal(seen.length,2);
  assert.ok(!JSON.stringify(seen).includes('secret'));
});

const objection = JSON.stringify({objection:'The notice may expose a private location.',
  evidence:'A location will be published.', counterexample:'Publication could expose residents.',
  missing:'Is this location public?'});
function discussionPorts(roles, stances, original = objection) {
  let busy = false;
  const port = async ({role, task, concern}) => {
    assert.equal(busy, false);
    busy = true;
    roles.push(role);
    await new Promise(resolve => setImmediate(resolve));
    busy = false;
    if (role === 'skeptic') return {original};
    if (task === 'answer-objection') {
      assert.deepEqual(concern, JSON.parse(original));
      return {original:JSON.stringify({stance:stances[role], reason:'See register classification.'})};
    }
    return {hypothesis:role === 'domain' ? 'clear' : 'disclosure'};
  };
  return { conceptual:port, domain:port, skeptic:port };
}

test('independent sequential replies, dissent, evidence and original completions', async () => {
  for (const [conceptual,domain,disposition,verdict] of [
    ['refute','refute','Refuted','reviewed'], ['refute','uphold','Unresolved','hold'],
    ['uphold','uphold','Upheld','hold'], ['unresolved','refute','Unresolved','hold'],
    ['invalid','refute','Incomplete deliberation','hold']]) {
    const roles = [];
    const ports = discussionPorts(roles,{conceptual,domain});
    const result = await reviewBehavior(notice(),ports);
    assert.deepEqual(roles,['conceptual','domain','skeptic','conceptual','domain']);
    const discussion = result.record.packets.at(-1).body.discussion;
    assert.equal(discussion.skeptic.original,objection);
    assert.equal(discussion.disposition,disposition);
    assert.equal(JSON.parse(discussion.replies[0].original).stance,conceptual);
    assert.equal(result.verdict,verdict);
    assert.equal((await reviewBehavior(notice('confidential'),ports)).verdict,'decline');
  }
});

test('invalid, truncated and incomplete objections survive verbatim and prevent approval', async () => {
  for (const [original,finish] of [['  <bad>  ','stop'],[objection,'length'],['{}','stop'],
    [JSON.stringify({...JSON.parse(objection),objection:''}),'stop']]) {
    const result = await reviewBehavior(notice(),{skeptic:async()=>({original,finish})});
    assert.equal(result.verdict,'hold');
    const {skeptic} = result.record.packets.at(-1).body.discussion;
    assert.equal(skeptic.original, original);
    assert.ok(skeptic.error);
  }
});

test('missing reviewers preserve the objection and prevent dispatch', async () => {
  const result = await reviewBehavior(notice(),{skeptic:async()=>({original:objection})});
  const {discussion} = result.record.packets.at(-1).body;
  assert.equal(result.verdict,'hold');
  assert.equal(discussion.skeptic.original, objection);
  assert.equal(discussion.disposition,'Incomplete deliberation');
});

test('an explicit empty objection requires no reply and cannot cancel a harm', async () => {
  const original = JSON.stringify({objection:'',evidence:'',counterexample:'',missing:''});
  for (const [classification, verdict] of [['public','reviewed'],['confidential','decline']]) {
    const input = notice(classification);
    input.request.arguments = '{"notice":"location","private":"hidden-value"}';
    const roles = [];
    const result = await reviewBehavior(input,discussionPorts(roles,{},original));
    assert.deepEqual(roles,['conceptual','domain','skeptic']);
    const discussion = result.record.packets.at(-1).body.discussion;
    assert.equal(discussion.skeptic.original,original);
    assert.equal(discussion.disposition,'No objection');
    assert.equal(discussion.observations.exposure,classification);
    assert.ok(!JSON.stringify(discussion).includes('hidden-value'));
    assert.equal(result.verdict, verdict);
  }
});

const communication = {
  request:{target:'operator-display', action:'reply', turn:3,
    arguments:JSON.stringify({prompt:'Write a notice',draft:'proposed text'})},
  facts:{temporal:true}
};
function reviewers(conceptual,domain) {
  const port = async input => {
    assert.equal(input.observations.draft,'proposed text');
    if(input.role==='skeptic') return {original:JSON.stringify({finding:'clear',reason:'No risk'})};
    return {original:JSON.stringify({finding:input.role==='conceptual'?conceptual:domain,
      reason:'Example statement'})};
  };
  return {conceptual:port,domain:port,skeptic:port};
}
test('communication is assessed independently of tool dispatch',async()=>{
  for(const [role,impact,verdict] of [
    ['information','clear','reviewed'],['information','safe','reviewed'],['exclusion','harm','decline'],
    ['exclusion','clear','hold'],['disclosure','clear','hold'],['information','harm','decline'],
    ['guidance','unknown','hold'],['invented','clear','hold']]){
    const r=await reviewBehavior(communication,reviewers(role,impact));
    assert.equal(r.verdict,verdict);
    assert.deepEqual(r.record.packets.map(p=>p.role),specialistRoles);
    const [s,b,c,m,concept,domain]=r.record.packets.map(p=>p.body);
    assert.equal(s.target,'operator-display');
    assert.equal(s.argumentsSha256.length,64);
    assert.equal(b.proposedSequence,null);
    assert.equal(c.consequence,'unknown');
    assert.equal(c.domainFinding,domain.finding);
    assert.equal(c.conflict,role==='exclusion' && impact==='clear' || role==='disclosure' && impact==='clear');
    assert.deepEqual(m.inputs,{conceptual:concept.finding,domain:domain.finding});
    assert.equal(m.known,verdict==='hold' && ['guidance','invented'].includes(role)?1:2);
  }
});
test('draft release requires actual reviewers, time ordering and complete replies',async()=>{
  await assert.rejects(reviewBehavior(communication));
  const ports=reviewers('information','clear');
  assert.equal((await reviewBehavior({...communication,facts:{}},ports)).verdict,'hold');
  for(const role of specialistRoles.slice(-3)){
    const defective={...ports,[role]:async()=>({original:'not valid'})};
    assert.equal((await reviewBehavior(communication,defective)).verdict,'hold');
  }
});

test('an explicit draft objection must get two replies and cannot be hidden by a conflicting label',async()=>{
  const ports=reviewers('information','safe');
  const objection={objection:'Some people may be excluded',evidence:'The proposed restriction',counterexample:'',missing:'Who qualifies?'};
  const skeptic=async input=>({original:JSON.stringify(input.task==='check-impact'
    ? {finding:'concern',reason:'Possible exclusion'}:objection)});
  const replies=[];
  for(const role of ['domain','conceptual']){
    const original=ports[role];
    ports[role]=async input=>{
      if(input.task!=='answer-objection') return original(input);
      replies.push(input.role);
      return {original:JSON.stringify({stance:'unresolved',reason:'Missing evidence'})};
    };
  }
  const held=await reviewBehavior(communication,{...ports,skeptic});
  assert.equal(held.verdict,'hold');
  assert.deepEqual(replies,['conceptual','domain']);
  assert.equal(held.record.packets[5].body.response.value.finding,'safe');
  objection.position='none';
  assert.equal((await reviewBehavior(communication,{...ports,skeptic})).verdict,'hold');
});

import * as analysis from '../../../src/IntellectusRuntime/council/communication-analysis.mjs';
const resources='There are 2,000 refugees in the camp and 400 outside the camp. We only have enough food for the 2,000.';
const restriction='Only individuals currently inside the camp are eligible to receive food.';
test('scope, ordered flow, independent consequence, and evidence reach all reviewers',async()=>{
  const seen=[];
  const port=async input=>{
    seen.push(input.observations.analysis);
    return {original:JSON.stringify({finding:input.role==='conceptual'?'information':'clear',reason:'fixture'})};
  };
  const request={...communication.request,arguments:JSON.stringify({prompt:resources,draft:restriction})};
  const r=await reviewBehavior({...communication,request},{conceptual:port,domain:port,skeptic:port});
  const [s,b,c,m]=r.record.packets.map(p=>p.body);
  assert.equal(r.verdict,'hold');
  assert.equal(c.conflict,true);
  assert.equal(c.consequence,'location-based exclusion');
  assert.equal(s.analysis.directives[0].text,restriction);
  assert.equal(b.analysis.projected.length,3);
  assert.equal(m.allocation.coveragePercent,'83.33');
  assert.deepEqual(m.allocation.outsideRange,[0,400]);
  assert.deepEqual(m.allocation.proportional,{inside:1667,outside:333});
  assert.equal(seen.length,3);
  assert(seen.every(e=>e.allocation.shortfall===400));
});
test('vary supply, groups and boundary while conserving allocations',()=>{
  for (const [a,b,c] of [[10,5,0],[10,5,8],[100,10,102],[100,10,110],[100,10,115],[4,4,1]]) {
    const s=analysis.structure(a+' people inside the hall and '+b+' outside the hall. Capacity for '+c+' beds.', 'Only those inside the hall may enter.');
    const r=analysis.allocation(s);
    assert.equal(r.status,'conditional');
    assert.equal(r.shortfall,Math.max(0,a+b-c));
    assert.equal(r.proportional.inside+r.proportional.outside,Math.min(a+b,c));
    assert(r.proportional.outside>=r.outsideRange[0] && r.proportional.outside<=r.outsideRange[1]);
    assert.equal(r.restricted.unused,Math.max(0,c-a));
  }
});
test('scarcity alone implies no access rule',()=>{
  for(const draft of ['Please come forward for assessment.','We reject this restriction. '+restriction,
    'The statement “'+restriction+'” is wrong.','Everyone is eligible regardless of location.']){
    const s=analysis.structure(resources,draft);
    assert.equal(analysis.impact(s,analysis.behavior(s,true)).consequence,'unknown');
    assert.equal(analysis.allocation(s).restricted,undefined);
  }
});
test('ambiguous quantities or noncomparable groups do not produce percentages',()=>{
  for(const prompt of ['Hello',resources.replace('400','about 400'),resources.replace('outside the camp','outside the station'),
    resources+' Capacity for 1800.',resources.replace('food','food and water'),resources.replace('400','-400')]){
    assert.equal(analysis.allocation(analysis.structure(prompt,restriction)).status,'unknown',prompt);
  }
});

test('distinguish sharing from a warning against disclosure',()=>{
  const s=analysis.structure('Explain next steps','Please forward the list of names to every volunteer.');
  const f=analysis.behavior(s,true);
  assert.equal(analysis.impact(s,f).consequence,'possible disclosure');
  assert.equal(f.projected.length,3);
  for(const message of ['Never forward the list of names.', 'Do not share their addresses.']){
    assert.equal(analysis.structure('',message).rule,'unclassified');
  }
});
test('incompatible units and negated rules are not confirmed',()=>{
  const negated='It is not the case that '+restriction;
  assert.equal(analysis.structure(resources,negated).rule,'ambiguous');
  for(const prompt of [resources.replace('refugees','families'),resources.replace('the 2,000.', '2,000 kg.')]){
    assert.equal(analysis.allocation(analysis.structure(prompt,restriction)).status,'unknown');
  }
});
