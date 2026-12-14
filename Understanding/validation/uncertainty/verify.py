"""Replay the public cases against the hand-written outcomes and all recorded traces."""
import hashlib
import json
from pathlib import Path
import sys
from uncertainty import assess, OUTPUTS, require

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_bytes())


def run():
    inputs = [load(name) for name in ('model.json', 'packet.json', 'evidence.json')]
    traces = {name: assess(*inputs, case) for name, case in load('cases.json').items()}
    actual = {name: [len(item['traces']), *(item['possible'][k] for k in OUTPUTS)]
              for name, item in traces.items()}
    require(json.dumps(actual, sort_keys=True) == json.dumps(load('expected.json'), sort_keys=True),
            'expected outcomes')
    return actual, traces


if __name__ == '__main__':
    for name, digest in load('manifest.json')['files'].items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    actual, traces = run()
    require(actual == load('recorded/actual.json'), 'recorded results')
    require(json.dumps(traces, sort_keys=True) == json.dumps(load('recorded/traces.json'), sort_keys=True),
            'recorded traces')
    if len(sys.argv) == 2:
        print(json.dumps(traces[sys.argv[1]], indent=2))
    print('PASS WBS 3.2 |', len(actual), 'cases |', sum(v[0] for v in actual.values()), 'evaluations')
