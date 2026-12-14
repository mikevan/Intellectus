"""Interpret public temporal/1 plans. Read only JSON on stdin, write predictions on stdout."""
from collections import defaultdict
import hashlib
import json
import sys


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def fingerprint(schema):
    data = json.dumps(schema, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()


def schedule(plan):
    contract = plan['contract']
    declarations = contract['modules']
    require(set(plan) == {'contract', 'modules'}, 'plan fields')
    require(plan['modules'].keys() == declarations.keys(), 'module set')
    calls = {}
    for module, rows in plan['modules'].items():
        specs = declarations[module]
        require(len(rows) == len(specs), 'call count')
        for row in rows:
            require(set(row) == {'id', 'start', 'end', 'exception'}, 'call fields')
            key = module + '/' + row['id']
            require(key not in calls and '/' not in module and '/' not in row['id'], 'identity')
            require(0 <= row['start'] < row['end'] <= 1440, 'interval')
            binding = specs[row['id']]
            require(set(binding) == {'party', 'operation'}, 'binding')
            calls[key] = {**row, **binding, 'id': key}
    return sorted(calls.values(), key=lambda row: (row['start'], row['id']))


def resolve(rule, call):
    if call['exception'] is not None:
        require(call['exception'] in rule['throw'], 'unknown exception')
        return 'throw', rule['throw'][call['exception']]
    for window in rule['return']:
        if call['end'] <= window['through']:
            return 'return', window['post']
    raise ValueError('no applicable window')


def reserve(usage, limits, rule, call):
    for resource, units in rule['uses'].items():
        for minute in range(call['start'], call['end']):
            usage[resource, minute] += units
            require(usage[resource, minute] <= limits[resource], 'capacity')


def handoff(links, previous, call):
    incoming = [link for link in links if link['consumer'] == call['id']]
    if previous is None:
        require(not incoming, 'unexpected dependency')
        return
    require(previous['end'] <= call['start'], 'overlap')
    require(len(incoming) == 1, 'missing or extra handoff')
    link = incoming[0]
    require(link['producer'] == previous['id'], 'wrong producer')
    require(link['outcome'] == previous['outcome'], 'wrong outcome')
    require(link['state'] == previous['after'], 'wrong state')


def predict(schema, plan):
    contract = plan['contract']
    require(contract['schema'] == fingerprint(schema), 'schema mismatch')
    current = schema['initial'].copy()
    require(current.keys() == contract['goals'].keys(), 'goal set')
    calls = schedule(plan)
    ids = {c['id'] for c in calls}
    require(all(edge['consumer'] in ids for edge in contract['links']), 'unknown consumer')
    last, usage, events = {}, defaultdict(int), []
    for call in calls:
        party = call['party']
        rule = schema['operations'][call['operation']]
        require(party in rule['parties'] and current[party] == rule['pre'], 'precondition')
        handoff(contract['links'], last.get(party), call)
        reserve(usage, schema['resources'], rule, call)
        outcome, post = resolve(rule, call)
        event = dict(call, before=current[party], after=post, outcome=outcome,
                     evidence=rule['evidence'])
        events.append(event)
        last[party] = event
        current[party] = post
    unmet = {p: goal for p, goal in contract['goals'].items() if current[p] != goal}
    return dict(events=events, final=current, unmet=unmet)


def evaluate(data):
    require(set(data) == {'schema', 'plans'}, 'input fields')
    require(data['schema']['version'] == 'temporal/1', 'version')
    return {key: predict(data['schema'], plan) for key, plan in data['plans'].items()}


if __name__ == '__main__':
    json.dump(evaluate(json.load(sys.stdin)), sys.stdout, indent=2, sort_keys=True)
