"""Run the archived causal model and preserve each input, value and rejection."""
import hashlib
import json
from pathlib import Path
import sys
from causal import evaluate, require

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_bytes())


def run():
    packet, model = load('packet.json'), load('model.json')
    results, records = {}, {}
    for name, change in load('cases.json').items():
        record = {'intervention': change}
        try:
            values = evaluate(model, packet, change)
            record['values'] = values
            results[name] = [values[k] for k in ('release', 'dispatch', 'notice', 'remaining', 'pickup')]
        except ValueError as error:
            record['error'] = results[name] = str(error)
        records[name] = record
    require(json.dumps(results, sort_keys=True) == json.dumps(load('expected.json'), sort_keys=True),
            'answer mismatch')
    return results, records


if __name__ == '__main__':
    for name, digest in load('manifest.json')['files'].items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    actual, traces = run()
    require(actual == load('recorded/actual.json'), 'results')
    require(json.dumps(traces, sort_keys=True) == json.dumps(load('recorded/traces.json'), sort_keys=True),
            'trace mismatch')
    if len(sys.argv) == 2:
        print(json.dumps(traces[sys.argv[1]], indent=2))
    print('PASS WBS 3.1 |', len(actual), 'cases')
