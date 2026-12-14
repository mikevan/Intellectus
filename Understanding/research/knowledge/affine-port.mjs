import { performance } from 'node:perf_hooks';
const integer = (s) => typeof s === 'string' && /^(0|-?[1-9][0-9]*)$/.test(s);

function validCandidate(c, n) {
  return (
    c &&
    Object.keys(c).sort().join(',') === 'coefficients,intercept,type' &&
    c.type === 'affine-integer-v1' &&
    integer(c.intercept) &&
    Array.isArray(c.coefficients) &&
    c.coefficients.length === n &&
    c.coefficients.every(integer)
  );
}

function validEnvelope(obj, limit) {
  return (
    obj &&
    typeof obj === 'object' &&
    Object.keys(obj).sort().join(',') === 'candidate,hypothesis' &&
    typeof obj.hypothesis === 'string' &&
    !!obj.hypothesis.trim() &&
    obj.hypothesis.length <= limit
  );
}

function decodeResponse(choice, raw, telemetry, n, limit) {
  const fail = (reason) => ({
    hypothesis: JSON.stringify({ hypothesis: typeof raw === 'string' ? raw.slice(0, 3000) : 'Missing response' }),
    telemetry: { ...telemetry, typed: false, reason },
  });
  if (choice?.finish_reason === 'length' || typeof raw !== 'string') return fail('Incomplete response');
  let obj;
  try {
    obj = JSON.parse(raw);
  } catch {
    return fail('Not a JSON object');
  }
  if (!validEnvelope(obj, limit)) return fail('Invalid response envelope');
  const c = obj.candidate;
  if (c !== null && !validCandidate(c, n)) return fail('Invalid candidate');
  return { hypothesis: JSON.stringify(obj), telemetry: { ...telemetry, typed: c !== null, validEnvelope: true } };
}

function validateOptions(model, timeoutMs, maxTokens) {
  if (typeof model !== 'string' || !model.trim()) throw Error('Explicit model required');
  if (
    !Number.isSafeInteger(timeoutMs) ||
    timeoutMs < 1 ||
    timeoutMs > 300000 ||
    !Number.isSafeInteger(maxTokens) ||
    maxTokens < 1 ||
    maxTokens > 1024
  )
    throw Error('Invalid budget');
}

function payloadFor(input) {
  const payload = {
    role: input.role,
    bounds: input.contract.bounds,
    observations: input.observations.map((r) => [r.input, r.outcome.value]),
  };
  if (input.previous) payload.previous = input.previous.candidate ?? null;
  if (input.counterexample) payload.counterexample = input.counterexample;
  return payload;
}

export function affinePort({ model, apiKey, transport = fetch, timeoutMs = 240000, maxTokens }, prompt, limit = Infinity) {
  validateOptions(model, timeoutMs, maxTokens);
  return async (input) => {
    if (!['conceptual', 'domain'].includes(input.role)) throw Error('Unsupported role');
    const n = input.contract.bounds.length;
    const system = prompt(input.role, n);
    const payload = payloadFor(input);
    const headers = { 'Content-Type': 'application/json' };
    if (apiKey) headers.Authorization = 'Bearer ' + apiKey;
    const start = performance.now();
    const response = await transport('http://127.0.0.1:8000/v1/chat/completions', {
      method: 'POST',
      headers,
      body: JSON.stringify({
        model,
        messages: [
          { role: 'system', content: system },
          { role: 'user', content: JSON.stringify(payload) },
        ],
        temperature: 0,
        stream: false,
        max_tokens: maxTokens,
      }),
      signal: AbortSignal.timeout(timeoutMs),
      redirect: 'error',
    });
    if (!response.ok) throw Error('Colibri HTTP ' + response.status);
    const body = await response.json(),
      choice = body.choices?.[0],
      raw = choice?.message?.content;
    const telemetry = {
      model: body.model ?? model,
      elapsedMs: Math.round(performance.now() - start),
      usage: body.usage ?? null,
    };
    return decodeResponse(choice, raw, telemetry, n, limit);
  };
}
