import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { performance } from 'node:perf_hooks';
import { fileURLToPath } from 'node:url';

const here = new URL('./', import.meta.url);
const root = new URL('../../../../', here);
const path = (relative, base = root) => fileURLToPath(new URL(relative, base));
const req = createRequire(new URL('Understanding/package.json', root));
const { Parser, Language } = req('web-tree-sitter');
const complexity = req('../complexity/dist/index.js');
const fixture = path('HelloWorlds/python/helloworld/greet.py');
const source = readFileSync(fixture);
const model = 'intellectus-qwen36';
const base = 'http://127.0.0.1:8000/v1/';
const python = process.env.INTELLECTUS_PYTHON ?? 'python';

await Parser.init();
const parser = new Parser();
parser.setLanguage(await Language.load(readFileSync(req.resolve('tree-sitter-python/tree-sitter-python.wasm'))));
const tree = parser.parse(source.toString('utf8'));
const functions = complexity.findPythonFunctions(tree.rootNode);
const streamWorkflow = process.argv.includes('--workflow');
const compactWorkflow = streamWorkflow || process.argv.includes('--workflow-compact');
const workflow = compactWorkflow || process.argv.includes('--workflow-buffered');
const manyBindings = process.argv.includes('--many-bindings');
const many = manyBindings || process.argv.includes('--many');
const verifier = workflow ? 'verify-workflow.py' : many ? 'verify-many.py' : 'verify-flow.py';
const helloIndex = functions.findIndex(fn => fn.name === (many ? 'hello_many' : 'hello'));
const score = complexity.measurePython(functions)[helloIndex];
if (!score || score.mbcc !== (many ? 2 : 1) || score.cyclomatic !== (many ? 3 : 2)) throw Error('Unexpected MBCC baseline');

const traced = spawnSync(python, ['-B', path(verifier, here), fixture], {encoding: 'utf8', timeout: 10000});
if (traced.error || traced.status !== 0) throw Error(traced.error?.message ?? traced.stderr);
const verified = JSON.parse(traced.stdout);
if (!workflow && verified.paths.map(p => p.decisions_evaluated).join(',') !== (many ? '1,2,2' : '1,1')) {
    throw Error('Unexpected deterministic path count');
}
const measures = {[many ? 'hello_many' : 'hello']: score};
if (workflow) {
    for (const file of [path('workflow.py', here), fixture, path('HelloWorlds/python/helloworld/names.py')]) {
        const parsed = parser.parse(readFileSync(file, 'utf8'));
        const measured = complexity.findPythonFunctions(parsed.rootNode);
        const values = complexity.measurePython(measured);
        measured.forEach((fn, index) => {
            if (['greet_group', 'clean_name', 'hello_many', 'hello', 'shout'].includes(fn.name)) {
                measures[fn.name] = values[index];
            }
        });
    }
    if (Object.keys(measures).length !== 5) throw Error('Missing workflow function metrics');
    verified.paths = verified.observations.map(item => ({
        id: item.id, total_decisions_evaluated: item.total_decisions_evaluated,
        caller_decisions: item.trace.decisions,
    }));
}
console.log('Verified ' + verified.paths.length + ' explicit paths and ' + verified.observations.length + ' Python executions.');
if (process.argv.includes('--verify-only')) {
    console.log(JSON.stringify({score, measures, ...verified}, null, 2));
    process.exit(0);
}

const headers = {'Content-Type': 'application/json'};
if (process.env.COLI_API_KEY) headers.Authorization = 'Bearer ' + process.env.COLI_API_KEY;
const workflowClient = "import json\nimport os\nimport sys\nimport urllib.request\nurl, timeout = sys.argv[1:]\nheaders = {\"Content-Type\": \"application/json\"}\nif os.environ.get(\"COLI_API_KEY\"):\n    headers[\"Authorization\"] = \"Bearer \" + os.environ[\"COLI_API_KEY\"]\nrequest = urllib.request.Request(url, data=sys.stdin.buffer.read(), headers=headers)\nwith urllib.request.urlopen(request, timeout=float(timeout)) as response:\n    print(json.dumps(json.load(response)))";
async function read(endpoint, payload, timeout = 5000) {
    if (compactWorkflow && payload) {
        const call = spawnSync(python, ['-B', '-c', workflowClient, base + endpoint, String(timeout / 1000)], {
            input: JSON.stringify(payload), encoding: 'utf8', timeout: timeout + 5000,
        });
        if (call.error || call.status !== 0) throw Error(call.error?.message ?? call.stderr);
        return JSON.parse(call.stdout);
    }
    const response = await fetch(base + endpoint, {
        headers, signal: AbortSignal.timeout(timeout), redirect: 'error',
        ...(payload ? {method: 'POST', body: JSON.stringify(payload)} : {}),
    });
    if (!response.ok) throw Error('Colibri HTTP ' + response.status);
    return response.json();
}

async function readStream(payload, timeout) {
    const start = performance.now();
    const response = await fetch(base + 'chat/completions', {
        method: 'POST', headers, signal: AbortSignal.timeout(timeout), redirect: 'error',
        body: JSON.stringify({...payload, stream: true}),
    });
    if (!response.ok || !response.body) throw Error('Colibri stream HTTP ' + response.status);
    if (!response.headers.get('content-type')?.includes('text/event-stream')) {
        throw Error('Expected Colibri SSE response');
    }
    const telemetry = {headers_ms: Math.round(performance.now() - start),
        events: 0, keepalives: 0, content_chunks: 0, first_event_ms: null};
    let pending = '', reply = '', finish, reportedModel, usage, done = false;
    const decoder = new TextDecoder();

    function consume(line) {
        if (line.startsWith(':')) {
            telemetry.keepalives++;
            return;
        }
        if (!line.startsWith('data:')) return;
        const data = line.slice(5).trimStart();
        if (data === '[DONE]') {
            done = true;
            return;
        }
        if (telemetry.first_event_ms === null) {
            telemetry.first_event_ms = Math.round(performance.now() - start);
        }
        telemetry.events++;
        const event = JSON.parse(data);
        if (event.error) throw Error(event.error.message ?? 'Colibri stream error');
        reportedModel = event.model ?? reportedModel;
        usage = event.usage ?? usage;
        const choice = event.choices?.[0];
        finish = choice?.finish_reason ?? finish;
        if (typeof choice?.delta?.content === 'string') {
            reply += choice.delta.content;
            telemetry.content_chunks++;
        }
    }

    for await (const chunk of response.body) {
        pending += decoder.decode(chunk, {stream: true});
        let newline;
        while ((newline = pending.indexOf('\n')) >= 0) {
            consume(pending.slice(0, newline).replace(/\r$/, ''));
            pending = pending.slice(newline + 1);
        }
    }
    pending += decoder.decode();
    if (pending) consume(pending.replace(/\r$/, ''));
    if (!done || !finish) throw Error('Colibri stream closed before completion');
    return {model: reportedModel, usage, telemetry, choices: [
        {message: {content: reply}, finish_reason: finish},
    ]};
}
const models = await read('models');
if (!models.data.some(entry => entry.id === model)) throw Error('Expected model unavailable');
const joined = process.argv.includes('--joined');
const retry = workflow || many || joined || process.argv.includes('--extended-retry');
const extended = retry || process.argv.includes('--extended');
const timeoutSeconds = retry ? 600 : 240;
const followUp = extended || process.argv.includes('--follow-up');
const runName = streamWorkflow ? 'workflow-03' : compactWorkflow ? 'workflow-02' : workflow ? 'workflow-01' : manyBindings ? 'hello-many-02' : many ? 'hello-many-01' : joined ? 'run-05' : retry ? 'run-04' : extended ? 'run-03' : followUp ? 'run-02' : 'run-01';
const maxTokens = extended ? 1024 : 512;
const out = path(runName + '.jsonl', here);
const files = [fixture, path(workflow ? 'Workflow-Protocol.md' : many ? 'Hello-Many-Protocol.md' : 'Protocol.md', here), path(verifier, here), fileURLToPath(import.meta.url)];
if (workflow) files.push(path('workflow.py', here), path('HelloWorlds/python/helloworld/names.py'));
const fingerprints = Object.fromEntries(files.map(file => [file.split(/[\\/]/).at(-1),
    createHash('sha256').update(readFileSync(file)).digest('hex')]));
let system = 'I will send numbered evidence packets in order. For packets 1 and 2 reply only ACK. '
    + 'Do not explain before the final marker. After the final marker explain the observed behavior using only supplied evidence. '
    + 'Do not invent calls, attributes, or flow edges.';
if (followUp && !many && !workflow) {
    const amendment = path('Run-02-Amendment.md', here);
    const instruction = readFileSync(amendment, 'utf8').split(/\r?\n/).filter(line => line.startsWith('> '));
    if (instruction.length !== 1) throw Error('Expected one follow-up instruction');
    system += '\n' + instruction[0].slice(2);
    fingerprints['Run-02-Amendment.md'] = createHash('sha256').update(readFileSync(amendment)).digest('hex');
}
if (joined) {
    system += '\nTreat the final packet’s verified invocation records as authoritative. For each invocation, copy the path ID and describe the recorded predicate result and whether the path contains an assign operation. Do not recalculate or reinterpret the predicate. Write one sentence per invocation, then one sentence comparing the two World outputs.';
}
const observations = joined ? verified.observations.map(observation => {
    const flow = verified.paths.find(candidate => candidate.id === observation.path);
    if (!flow) throw Error('Observation has no verified flow');
    return {...observation, verified_decision: flow.decision, verified_operations: flow.operations};
}) : verified.observations;
if (many) {
    system += '\nUse the verified invocation records as authoritative. Give one short entry per caller path. State whether hello was called, the arguments supplied to it, its bound name, and how the returned string reached the caller. Use only the recorded decisions and call facts.';
}
if (manyBindings) {
    system += '\nFor each recorded call, state the supplied argument count in words and distinguish default binding from an explicitly passed argument. An arguments_supplied array describes the argument list, not a single list argument. Keep caller input separate from callee arguments.';
}
const finalObservations = manyBindings ? observations.map(observation => ({
    ...observation,
    calls: observation.calls.map(call => ({
        ...call,
        supplied_argument_count: call.arguments_supplied.length,
        name_binding_source: call.arguments_supplied.length === 0 ? 'default' : 'explicit argument',
    })),
})) : observations;
if (workflow) {
    system += '\nAfter the complete marker, write one coherent explanation from greet_group inputs to the returned greeting. Cover all three supplied cases in that same response. Explain name cleaning and dropping blanks, why hello_many calls hello or returns directly, zero-argument default versus explicit binding, and how the optional shout changes the result. State the total evaluated guard count for each case. Use the trace as authoritative and do not invent steps.';
}
function compactTrace(trace) {
    if (compactWorkflow) {
        return {
            method: trace.method, arguments: trace.bound_arguments, result: trace.returned,
            guards: trace.decisions.map(({predicate, outcome}) => [predicate, outcome]),
            ...(trace.name_binding_source ? {
                hello_arguments: trace.arguments_supplied,
                hello_argument_count: trace.supplied_argument_count,
                name_binding: trace.name_binding_source,
            } : {}),
            ...(trace.calls.length ? {calls: trace.calls.map(compactTrace)} : {}),
        };
    }
    const {line_trace, ...facts} = trace;
    return {...facts, calls: facts.calls.map(compactTrace)};
}
const workflowObservations = workflow ? verified.observations.map(item => ({
    ...item, trace: compactTrace(item.trace),
})) : null;
if (compactWorkflow) system += '\nKeep the final response to a brief overview followed by one concise paragraph per case. Include each supplied guard total.';
const messages = [{role: 'system', content: system}];
const packets = [
    {packet: 1, paths: verified.paths, function_metrics: workflow ? measures : score},
    {packet: 2, function: verified.function},
    {packet: 3, observations: workflow ? workflowObservations : finalObservations, marker: 'EVIDENCE COMPLETE',
     request: workflow ? 'Explain the full workflow from entry to final outcome across the three verified executions, in one response.' : many ? 'Explain zero names, one name, and multiple names. Distinguish calls to hello from the direct return.' : 'Explain what happens when the argument is omitted, explicitly empty, or nonempty, and what the function returns.'},
];
const manifest = {model, endpoint: base, system, sha256: fingerprints, temperature: 0, max_tokens: maxTokens,
    timeout_seconds: timeoutSeconds, transport: streamWorkflow ? 'sse' : 'buffered', checkpoint_reference: '../P3/run-01-provenance.json',
    checkpoint_note: 'Prior recorded fingerprints for the configured model. Checkpoint bytes were not rehashed for this pilot.'};
const record = value => writeFileSync(out, JSON.stringify(value) + '\n', {flag: 'a'});
writeFileSync(out, JSON.stringify({manifest, verified, measures}) + '\n', {flag: 'wx'});
for (const packet of packets) {
    messages.push({role: 'user', content: JSON.stringify(packet)});
    const started = performance.now();
    let raw;
    try {
        const payload = {model, messages, temperature: 0, max_tokens: maxTokens};
        raw = streamWorkflow
            ? await readStream(payload, timeoutSeconds * 1000)
            : await read('chat/completions', {...payload, stream: false}, timeoutSeconds * 1000);
    } catch (error) {
        record({packet, error: error.message, elapsed_seconds: (performance.now() - started) / 1000});
        throw error;
    }
    const choice = raw.choices?.[0];
    const reply = choice?.message?.content;
    record({packet, reply, response_model: raw.model, finish_reason: choice?.finish_reason,
        usage: raw.usage, stream: raw.telemetry, elapsed_seconds: (performance.now() - started) / 1000});
    if (typeof reply !== 'string') throw Error('Missing model response');
    messages.push({role: 'assistant', content: reply});
    console.log('Saved packet ' + packet.packet);
}
