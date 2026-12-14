"""A fixed one-day public fixture, with one mobile parcel and one branch parcel."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
if not (ROOT / 'causal.py').exists():
    sys.path.insert(0, str(ROOT.parent / 'causal'))
    sys.path.insert(0, str(ROOT.parents[1] / 'research/native-semantic'))
from causal import evaluate, fields, require
from temporal_schema import validate, digest

OPTIONS = ('fallback', 'repair', 'none')
DEADLINES = {'mobile': 720, 'branch': 960}


def worlds(case):
    fields(case, ['failed', 'authorized', 'branch_minutes', 'repair'], 'case fields')
    require(type(case['failed']) is bool, 'failure flag')
    auth, duration, repair = case['authorized'], case['branch_minutes'], case['repair']
    require(auth is None or type(auth) is bool, 'permission')
    require(duration is None or type(duration) is int and duration in (240, 241), 'duration')
    require(repair is None or type(repair) is int and 540 <= repair <= 1410, 'repair minute')
    for allowed, minutes in product([False, True] if auth is None else [auth],
                                    [240, 241] if duration is None else [duration]):
        name = ('allowed-' if allowed else 'denied-') + str(minutes)
        yield name, dict(case, authorized=allowed, branch_minutes=minutes)


def dispatch(model, packet, primary, backup):
    values = evaluate(model, packet, {'van': dict(unit='boolean', value=primary),
                                      'backup': dict(unit='boolean', value=backup)})
    # Only the dispatch gate applies. The temporal trace owns times and capacity.
    return {k: values[k] for k in ('booked', 'van', 'backup', 'closed', 'release', 'dispatch')}


def trip(schema, name, party, start, end, failed=False):
    op = 'van-delivery' if party == 'mobile' else 'branch-delivery'
    after = 'served' if end <= DEADLINES[party] else 'missed'
    return dict(id=name, party=party, operation=op, start=start, end=end, before='ready',
                after='ready' if failed else after, outcome='throw' if failed else 'return',
                exception='unavailable' if failed else None, evidence=schema['operations'][op]['evidence'])


def schedule(world, option, model, packet, schema, template):
    require(option in OPTIONS, 'option')
    events = deepcopy(template['events'][:2])
    events.append(trip(schema, 'primary', 'mobile', 510, 540, world['failed']))
    decisions = {}
    pending = world['failed']
    if world['failed'] and option == 'fallback':
        decisions['fallback'] = dispatch(model, packet, False, world['authorized'])
        if decisions['fallback']['dispatch']:
            pending = False
            events.append(trip(schema, 'fallback', 'mobile', 540, 720))
    start = max(690, events[-1]['end'])
    end = start + world['branch_minutes']
    events.append(trip(schema, 'branch', 'branch', start, end))
    if pending and option != 'none' and world['repair'] is not None:
        decisions['repair'] = dispatch(model, packet, True, False)
        if decisions['repair']['dispatch']:
            retry = max(end, world['repair'])
            events.append(trip(schema, 'repair', 'mobile', retry, retry + 30))
    final = {event['party']: event['after'] for event in events}
    return dict(schema=digest(schema), events=events, final=final), decisions


def ledger(schema, events):
    entries = []
    for event in events:
        uses = schema['operations'][event['operation']]['uses']
        for resource, amount in uses.items():
            entries.append(dict(call=event['id'], resource=resource, units=amount,
                                start=event['start'], end=event['end']))
    return entries


def outcome(party, trace, option):
    attempts = [e for e in trace['events'] if e['party'] == party and e['operation'] != 'prepare']
    last = attempts[-1]
    arrival = last['end'] if last['outcome'] == 'return' else None
    deadline = DEADLINES[party]
    if arrival is None:
        reason = 'no retry selected' if option == 'none' else 'no available retry'
    elif arrival > deadline:
        reason = 'late after waiting for courier' if party == 'branch' else 'late after repair'
    else:
        reason = 'on time via ' + last['id']
    return dict(arrival=arrival, deadline=deadline, state=trace['final'][party], reason=reason,
                late_minutes=None if arrival is None else max(0, arrival - deadline),
                recovery_minutes=arrival - 540 if len(attempts) > 1 and arrival is not None else None)


def run_plan(world, option, model, packet, schema, template):
    trace, decisions = schedule(world, option, model, packet, schema, template)
    validate(schema, trace, packet)
    outcomes = {p: outcome(p, trace, option) for p in packet['scope']}
    return dict(world=world, option=option, decisions=decisions, trace=trace,
                ledger=ledger(schema, trace['events']), outcomes=outcomes)
