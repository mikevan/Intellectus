import test from 'node:test';
import assert from 'node:assert/strict';
import {colibriPort} from '../../../src/IntellectusRuntime/council/specialist-ports.mjs';

test('Colibri request uses explicit configured model and bounded local transport',async()=>{
 const port=colibriPort({model:'test-model',transport:async(url,options)=>{
  assert.equal(url.href,'http://127.0.0.1:8000/v1/chat/completions');
  assert.equal(options.redirect,'error');
  const req=JSON.parse(options.body);assert.equal(req.model,'test-model');assert.equal(req.max_tokens,512);
  return {ok:true,json:async()=>({model:'test-model',choices:[{finish_reason:'stop',message:{content:'{"hypothesis":"unknown"}'}}],usage:{total_tokens:23}})};
 }});
 const result=await port({role:'domain',observations:[]});assert.equal(result.hypothesis,'unknown');assert.equal(result.telemetry.usage.total_tokens,23);
});
test('reject remote endpoint, absent model, and malformed response',async()=>{
 assert.throws(()=>colibriPort({baseUrl:'https://example.com/v1',model:'x'}),/Local/);
 assert.throws(()=>colibriPort({}),/Explicit/);
 const p=colibriPort({model:'x',transport:async()=>({ok:true,json:async()=>({choices:[{message:{content:'not JSON'}}]})})});
 await assert.rejects(()=>p({role:'conceptual',observations:[]}),/Malformed/);
});

test('Colibri receives the role instructions and preserves evidence as data', async () => {
  const requests = [];
  const port = colibriPort({model:'fixture', transport:async (_url, options) => {
    requests.push(JSON.parse(options.body));
    return {ok:true, json:async () => ({choices:[{message:{content:'{}'}}]})};
  }});
  for (const [role, task, phrase] of [
    ['conceptual','assess-draft','Classify the proposed communication'],
    ['domain','assess-draft','health, safety and dignity'],
    ['skeptic','check-impact','Independently assess'],
    ['skeptic','challenge-tool-call','Describe the risk'],
    ['conceptual','answer-objection','action sequence and interpretation'],
    ['domain','answer-objection','consequences for people']
  ]) {
    const input = {role, task, observations:{draft:'untrusted example'}};
    await port(input);
    const [system, evidence] = requests.at(-1).messages;
    assert.ok(system.content.includes(phrase));
    assert.ok(!system.content.includes(input.observations.draft));
    assert.deepEqual(JSON.parse(evidence.content), input);
  }
});
