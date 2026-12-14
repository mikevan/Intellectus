"""Offline verification of public fixtures and the recorded composition traces."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_bytes())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def build(case, names):
    end, error, finish, retry = case
    plan = read('composition-plan.json')
    contract, calls = plan['contract'], plan['modules']
    calls['van'][0].update(end=end, exception=error)
    calls['branch'][0]['end'] = finish
    if retry is not None:
        calls['van'].append(dict(id='b', start=end, end=retry, exception=None))
        contract['modules']['van']['b'] = contract['modules']['van']['a'].copy()
        contract['links'].append(dict(producer='van/a', consumer='van/b',
                                      state='ready', outcome='throw'))
    rename = dict(zip(('desk', 'van', 'branch'), names, strict=True))
    for link in contract['links']:
        for key in ('producer', 'consumer'):
            module, local = link[key].split('/')
            link[key] = rename[module] + '/' + local
    contract['modules'] = {rename[k]: v for k, v in contract['modules'].items()}
    plan['modules'] = {rename[k]: v for k, v in calls.items()}
    return plan


def summarize(output):
    result = dict(mobile=[], branch=[], unmet=sorted(output['unmet']))
    for event in output['trace']['events']:
        result[event['party']].append(event['outcome'] + ':' + event['after'])
    for party, state in output['trace']['final'].items():
        check(result[party][-1].endswith(':' + state), 'final ' + party)
    return result


def run():
    from variants import VARIANTS, execute
    from composition import compose
    cases, expected = read('cases.json'), read('expected.json')
    schema, packet = read('temporal-library.json'), read('packet.json')
    inputs, records, actual = {}, {}, {}
    check(cases.keys() == expected.keys() and len(cases) == 8, 'case set')
    for label, case in cases.items():
        for variant, handlers in VARIANTS.items():
            key = label + '-' + variant
            plan = build(case, handlers)
            observed = execute(handlers, plan['modules'], plan['contract']['modules'])
            output = compose(schema, packet, **plan)
            check(observed == expected[label], key + ' execution')
            check(summarize(output) == expected[label], key + ' composition')
            inputs[key] = plan
            records[key] = dict(execution=observed, composition=output)
            actual[label] = observed
    return {'inputs.json': dict(schema=schema, plans=inputs),
            'recorded/flows.json': records, 'recorded/actual.json': actual}


def verify():
    manifest = read('manifest.json')
    for name, digest in manifest['files'].items():
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    results = run()
    for name, observed in results.items():
        check(read(name) == observed, name + ' replay')
    if len(sys.argv) == 2:
        name = sys.argv[1]
        check(name in results['recorded/flows.json'], 'use a plan ID such as F-renamed')
        print(json.dumps(results['recorded/flows.json'][name], indent=2))
    print('PASS WBS 2.3 | 8 scenarios x 3 implementations | 24 matching histories')


if __name__ == '__main__':
    verify()
