"""Check each option against per-party expectations and the archived full ledgers."""
import hashlib
import json
from pathlib import Path
import sys
from routing import OPTIONS, worlds, run_plan, require

ROOT = Path(__file__).resolve().parent


def load(name):
    path = ROOT / name
    if not path.exists() and not (ROOT / 'manifest.json').exists():
        path = {'packet.json': ROOT.parent, 'model.json': ROOT.parent / 'causal',
                'temporal-library.json': ROOT.parents[1] / 'research/native-semantic',
                'temporal-trace.json': ROOT.parents[1] / 'research/native-semantic'}.get(name, ROOT) / name
    return json.loads(path.read_bytes())


def inputs():
    return [load(name) for name in ('model.json', 'packet.json', 'temporal-library.json', 'temporal-trace.json')]


def run():
    data = inputs()
    actual, traces = {}, {}
    for name, case in load('cases.json').items():
        actual[name], traces[name] = {}, {}
        for key, world in worlds(case):
            actual[name][key], traces[name][key] = {}, {}
            for option in OPTIONS:
                record = run_plan(world, option, *data)
                traces[name][key][option] = record
                actual[name][key][option] = [record['outcomes'][p][field]
                                             for p in ('mobile', 'branch') for field in ('arrival', 'state')]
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
    if len(sys.argv) > 1:
        item = traces
        for key in sys.argv[1:]:
            item = item[key]
        print(json.dumps(item, indent=2))
    count = sum(len(options) for case in actual.values() for options in case.values())
    print('PASS WBS 3.3 |', len(actual), 'cases |', count, 'plans')
