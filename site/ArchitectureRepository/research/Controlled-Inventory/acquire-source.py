"""Run the source-only acquisition condition without leaking control material."""
import hashlib
import json
import os
from pathlib import Path
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
freeze = json.loads((ROOT / 'Freeze.json').read_text(encoding='utf-8-sig'))
for name, expected in freeze['sha256'].items():
    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
        raise RuntimeError(f'Frozen reference changed: {name}')
headers = {'Content-Type': 'application/json'}
if os.environ.get('COLI_API_KEY'):
    headers['Authorization'] = 'Bearer ' + os.environ['COLI_API_KEY']
with urlopen(Request('http://127.0.0.1:8000/v1/models', headers=headers), timeout=5) as r:
    config = json.load(r)
model = next(m for m in config['data'] if m['id'] == 'intellectus-qwen36')
if model.get('context_length') != 16384:
    raise RuntimeError('Expected 16384-token context')
run = ROOT / 'A1-Source-Only'
run.mkdir()
source = (ROOT / 'Reference/app.py').read_text(encoding='utf-8-sig')
packet = {'source': source, 'task': 'Acquire the semantics of this application. Describe its observed mission, external interface, distinct flows, preconditions, state transitions, inter-flow relationships, temporal constraints, invariants, failure responses, and uncertainties. Distinguish source-supported claims from hypotheses. Give each claim a stable ID and cite source evidence. Describe observable behavior independently of implementation choices. Do not generate another implementation. Return structured JSON where possible.'}
request = {'model': model['id'], 'messages': [{'role': 'system', 'content': 'You are a semantic acquisition specialist. Derive claims from the supplied evidence only.'}, {'role': 'user', 'content': json.dumps(packet)}], 'max_tokens': 8192, 'temperature': 0, 'stream': True, 'stream_options': {'include_usage': True}}
def save(name, value):
    (run / name).write_text(json.dumps(value, indent=2), encoding='utf-8')
save('Serving-Configuration.json', config)
save('Request.json', request)
started = time.monotonic()
outcome = dict(done=False, text='', usage=None, finish_reason=None)
with (run / 'Raw.sse').open('xb') as raw:
    try:
        with urlopen(Request('http://127.0.0.1:8000/v1/chat/completions', data=json.dumps(request).encode(), headers=headers), timeout=600) as response:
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
                    raise ValueError(event['error'])
                outcome['usage'] = event.get('usage') or outcome['usage']
                for choice in event.get('choices', []):
                    outcome['text'] += choice.get('delta', {}).get('content') or ''
                    outcome['finish_reason'] = choice.get('finish_reason') or outcome['finish_reason']
    except (OSError, ValueError) as exc:
        outcome['error'] = str(exc)
outcome['seconds'] = time.monotonic() - started
save('Response.json', outcome)
save('Freeze.json', {'sha256': {name: hashlib.sha256((run / name).read_bytes()).hexdigest() for name in ['Request.json', 'Raw.sse', 'Response.json', 'Serving-Configuration.json']}, 'reference_freeze_sha256': hashlib.sha256((ROOT / 'Freeze.json').read_bytes()).hexdigest()})
print(json.dumps({k: v for k, v in outcome.items() if k != 'text'}, indent=2))
