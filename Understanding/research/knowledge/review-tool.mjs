// One bounded local request on stdin. stdout is reserved for the Council response.
import { readFileSync } from 'node:fs';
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
    apiKey: process.env.COLI_API_KEY, timeoutMs: 90000, maxTokens: 128 });
  ports.conceptual = ports.domain = ports.skeptic = async payload => {
    const role = payload.role[0].toUpperCase() + payload.role.slice(1);
    console.error(role + (payload.task === 'answer-objection' ? ' reply' : ''));
    return port(payload);
  };
}
const result = await reviewBehavior(input, ports);
result.record.exchanges = exchanges;
process.stdout.write(JSON.stringify({ binding: createHash('sha256').update(raw).digest('hex'), ...result }));
