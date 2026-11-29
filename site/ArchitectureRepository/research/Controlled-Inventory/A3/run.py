"""A3 mechanical orchestration. No semantic evaluation, no control access."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'Reference' / 'app.py'
EXPECTED_SOURCE_SHA256 = 'c3510f7b92ceecccc1faa51a54fad2c19289fe7c2c1d0e1a411b7e52d761ce79'
RUN = HERE / 'Run-01'
BASE = 'http://127.0.0.1:8000/v1/'
MODEL = 'intellectus-qwen36'
CONTEXT = 16384
STAGES = [
    ('01-Flow', 'Discover the application mission, external interface and every individual flow. Describe entry conditions, successful effects, failure paths, observable response shapes, and termination or reset behavior. Distinguish actual behavior from intent.'),
    ('02-Concept', 'Derive the concepts that participate in the previously acquired flows: identities, attributes, value domains, state, meaning and scope. Identify which concepts share state, distinguish identity from representation, and flag gaps or contradictions in earlier claims.'),
    ('03-Relation', 'Derive relationships and temporal dependencies across flows and concepts. Examine shared state changes and the effect of one flow on another, including composition, independence, ordering and alternative paths. State each relationship with its participating claim IDs and evidence.'),
    ('04-Invariant', 'Systematically derive candidate rules that hold across valid state transitions and operation sequences from the acquired flows, concepts and relationships. For each candidate derive its initial condition and preservation or counterexample for every applicable transition, including boundaries and failure transitions. Investigate relationships among state elements as well as individual elements. Keep unsupported candidates separate.'),
    ('05-Verification', 'Independently challenge the accumulated claims against the reference source. Check coverage across entry points, response shapes, flows, state transitions, error precedence, relationships, invariants and lifecycle. Locate contradictions and omissions; propose evidence-supported revisions or mark unresolved. Explicitly reference affected claim IDs. Do not mistake absence of evidence for proof.'),
    ('06-Consolidation', 'Produce a standalone, implementation-independent semantic knowledge dataset covering mission, complete observable interface, flows, concepts, relationships, temporal constraints, invariants, error behavior and uncertainty. Incorporate the verification findings and retain prior knowledge unless revised with evidence. Retain stable claim IDs or explicit mappings to earlier IDs, provenance, revision records and unresolved contradictions. Do not silently drop valid earlier claims. Do not generate an implementation.'),
]
COMMON = ('You are a specialist in a controlled semantic-acquisition experiment. Use only the supplied reference source and earlier Colibri artifacts. '
          'Never infer author intent without evidence. Assign new claims identifiers unique to your stage; reference earlier identifiers when relevant. '
          'Each assertion must include evidence and epistemic status (established, hypothesis, contradicted, or unknown). '
          'Use compact, nonredundant structured JSON; reference prior claims rather than restating them in intermediate stages. '
          'Keep the acquisition independent of implementation mechanisms, except for short source citations. '
          'Return one JSON object, without prose or fences. Do not generate application code.')
HEADERS = {'Content-Type': 'application/json'}
if os.environ.get('COLI_API_KEY'):
    HEADERS['Authorization'] = 'Bearer ' + os.environ['COLI_API_KEY']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    with path.open('x', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=True, indent=2)
        f.write('\n')


def verify_source():
    if digest(SOURCE) != EXPECTED_SOURCE_SHA256:
        raise RuntimeError('Reference hash mismatch; do not run changed subject.')


def catalog():
    with urlopen(Request(BASE + 'models', headers=HEADERS), timeout=5) as response:
        data = json.load(response)
    model = next(m for m in data['data'] if m['id'] == MODEL)
    if (model.get('context_length'), model.get('max_model_len')) != (CONTEXT, CONTEXT):
        raise RuntimeError('Unexpected context configuration; no restart attempted.')
    return data


def extract(text):
    text = text.strip()
    match = re.fullmatch(r'```(?:json)?[^\S\n]*\n(.*?)\n```', text, re.S | re.I)
    mode = 'single_fenced_json' if match else 'direct_json'
    if match:
        text = match.group(1)
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError('Expected one JSON object')
    return text, mode


def inference(folder, request):
    outcome = {'done': False, 'text': '', 'usage': None, 'finish_reason': None}
    started = time.monotonic()
    with (folder / 'Raw.sse').open('xb') as raw:
        try:
            with urlopen(Request(BASE + 'chat/completions', data=json.dumps(request).encode(), headers=HEADERS), timeout=1800) as response:
                for line in response:
                    raw.write(line)
                    raw.flush()
                    if not line.startswith(b'data:'):
                        continue
                    data = line[5:].strip()
                    if data == b'[DONE]':
                        outcome['done'] = True
                        break
                    event = json.loads(data)
                    if event.get('error'):
                        raise ValueError(str(event['error']))
                    outcome['usage'] = event.get('usage') or outcome['usage']
                    for choice in event.get('choices', []):
                        outcome['text'] += choice.get('delta', {}).get('content') or ''
                        outcome['finish_reason'] = choice.get('finish_reason') or outcome['finish_reason']
        except (OSError, ValueError, TypeError) as exc:
            outcome['error'] = str(exc)
    outcome['seconds'] = time.monotonic() - started
    write(folder / 'Response.json', outcome)
    return outcome


def main():
    verify_source()
    config = catalog()
    RUN.mkdir()
    write(RUN / 'Serving-Configuration.json', config)
    write(RUN / 'Freeze.json', {'source': 'Reference/app.py', 'source_sha256': EXPECTED_SOURCE_SHA256,
                                'runner_sha256': digest(Path(__file__)), 'protocol_sha256': digest(HERE / 'Protocol.md'),
                                'stages': STAGES, 'common_instruction': COMMON, 'context_tokens': CONTEXT,
                                'gpu_cap': 'existing cap retained; not independently measured by runner'})
    source = SOURCE.read_text(encoding='utf-8-sig')
    previous = []
    results = []
    complete = False
    try:
        for name, task in STAGES:
            verify_source()
            folder = RUN / name
            folder.mkdir()
            accumulated = []
            for stage, path, sha in previous:
                if digest(path) != sha:
                    raise RuntimeError('Prior stage artifact changed: ' + stage)
                accumulated.append({'stage': stage, 'knowledge': json.loads(path.read_text(encoding='utf-8'))})
            request = {'model': MODEL, 'temperature': 0, 'max_tokens': CONTEXT, 'stream': True,
                       'stream_options': {'include_usage': True}, 'messages': [
                           {'role': 'system', 'content': COMMON + '\nStage: ' + name + '\nAssignment: ' + task},
                           {'role': 'user', 'content': json.dumps({'reference': 'Reference/app.py', 'source': source,
                                                                   'prior_colibri_artifacts': accumulated})}]}
            write(folder / 'Request.json', request)
            write(folder / 'Input-Hashes.json', {'source': EXPECTED_SOURCE_SHA256, 'request': digest(folder / 'Request.json'),
                                                 'previous': {stage: sha for stage, _, sha in previous}})
            print(f'{name}: inference started', flush=True)
            response = inference(folder, request)
            status = {k: v for k, v in response.items() if k != 'text'}
            status['stage'] = name
            status['knowledge_artifact'] = None
            try:
                if not response['done'] or response['finish_reason'] != 'stop' or response.get('error'):
                    raise ValueError('Incomplete or unsuccessful inference')
                text, mode = extract(response['text'])
                path = folder / 'Acquired-Knowledge.json'
                with path.open('x', encoding='utf-8') as f:
                    f.write(text)
                status['knowledge_artifact'] = path.name
                status['serialization'] = mode
                previous.append((name, path, digest(path)))
            except ValueError as exc:
                status['serialization_error'] = str(exc)
            write(folder / 'Operational-Results.json', status)
            results.append(status)
            write(folder / 'Artifact-Hashes.json', {p.name: digest(p) for p in sorted(folder.iterdir()) if p.is_file()})
            print(json.dumps(status), flush=True)
            if not status['knowledge_artifact']:
                break
        complete = len(previous) == len(STAGES)
    finally:
        source_unchanged = digest(SOURCE) == EXPECTED_SOURCE_SHA256
        write(RUN / 'Operational-Results.json', {'complete': complete and source_unchanged, 'source_unchanged': source_unchanged,
                                                   'stages': results, 'final': '06-Consolidation/Acquired-Knowledge.json' if complete else None})
        write(RUN / 'Artifact-Hashes.json', {str(p.relative_to(RUN)): digest(p) for p in sorted(RUN.rglob('*')) if p.is_file()})
    return 0 if complete and source_unchanged else 1


if __name__ == '__main__':
    sys.exit(main())
