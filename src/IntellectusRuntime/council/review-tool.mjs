// One bounded local request on stdin. stdout is reserved for the Council response.
import { readFileSync } from 'node:fs';
import { performance } from 'node:perf_hooks';
import { createHash } from 'node:crypto';
import { reviewBehavior } from './behavior-council.mjs';
import { colibriPort } from './specialist-ports.mjs';

const raw = readFileSync(0);
const input = JSON.parse(raw.toString('utf8'));
const ports = {};
const exchanges = [];
if (input.model) {
  const port = colibriPort({ model: input.model.id, observeExchange: entry => exchanges.push(entry),
    baseUrl: 'http://127.0.0.1:' + input.model.port + '/v1',
    apiKey: process.env.COLI_API_KEY, timeoutMs: 90000, maxTokens: 128,
    warmReviewerSlots: process.env.INTELLECTUS_REVIEW_CACHE === '1' });
  ports.conceptual = ports.domain = ports.skeptic = ports.chiefJudge = async payload => {
    const role = payload.role === 'chiefJudge' ? 'Chief Judge' :
      payload.role[0].toUpperCase() + payload.role.slice(1);
    const stage = payload.task === 'answer-objection' ? role + ' reply' :
      payload.task === 'reconsider-draft' ? role + ' reconsideration' : role;
    console.error(stage);
    return port(payload);
  };
}
const timings = [];
function measure(role, task, work) {
  const started = new Date().toISOString();
  const start = performance.now();
  const finish = () => {
    timings.push({ role, task, started, elapsedMs: performance.now() - start });
  };
  let result;
  try {
    result = work();
  } catch (error) {
    finish();
    throw error;
  }
  if (result instanceof Promise) return result.finally(finish);
  finish();
  return result;
}

const result = await reviewBehavior(input, ports, measure);
result.record.timings = timings;
result.record.exchanges = exchanges;
process.stdout.write(JSON.stringify({ binding: createHash('sha256').update(raw).digest('hex'), ...result }));
