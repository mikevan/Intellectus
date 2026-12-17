"""WBS 4.1. Inputs contain no calls, resource ledgers, deadlines met or reference decisions."""
from copy import deepcopy
from itertools import product
import json
from experiments import archive, canonical, put, require


def reference(record, schema):
    trace = deepcopy(record['trace'])
    trace['schema'] = canonical(schema)
    for event in trace['events']:
        event['id'] = 'route/' + event['id']
    trace['events'].sort(key=lambda event: (event['start'], event['id']))
    ledger = sorted(record['ledger'], key=lambda row: (row['start'], row['call']))
    waits = {entry['call']: 0 for entry in ledger}
    waits['branch'] = next(e['start'] for e in ledger if e['call'] == 'branch') - 690
    unmet = {party:'served' for party, state in trace['final'].items() if state != 'served'}
    return dict(trace=trace, ledger=ledger, waits=waits, unmet=unmet, decisions=record['decisions'])


def fixtures(base):
    with archive(base, '3.3') as z:
        schema, model, packet, plans, answers = [json.loads(z.read(name)) for name in
            ('temporal-library.json','model.json','packet.json','recorded/traces.json','expected.json')]
        cases = json.loads(z.read('cases.json'))
    pair = {}, {}
    policies = dict(fallback='action', repair='alternative', none='inaction')
    require(cases.keys() == plans.keys() == answers.keys(), 'case set')
    for case, source in cases.items():
        auth = source['authorized']
        minutes = source['branch_minutes']
        for allowed, duration in product([False,True] if auth is None else [auth],
                                         [240,241] if minutes is None else [minutes]):
            label = ('allowed-' if allowed else 'denied-') + str(duration)
            world = dict(source, authorized=allowed, branch_minutes=duration)
            for name in policies:
                record = plans[case][label][name]
                require(record['world'] == world, 'case mismatch')
                key = '/'.join((case, label, name))
                outcomes = [record['outcomes'][p][k] for p in ('mobile','branch') for k in ('arrival','state')]
                require(outcomes == answers[case][label][name], 'archived answers')
                request = dict(version='simulation/1', schema=schema, model=model, packet=packet,
                               world=dict(world,release_delay=0), option=policies[name])
                put(pair, key, request, reference(record, schema))
    require(len(pair[0]) == 24, 'simulation inventory')
    controls(pair)
    require(len(pair[0]) == 39, "simulation controls")
    return pair


def controls(pair):
    base = 'harmful/allowed-241/'
    request = pair[0][base+'fallback']
    # A second courier can leave at 11:30 while the mobile trip is still under way.
    parallel = deepcopy(request)
    parallel['schema']['resources']['courier'] = 2
    expected = deepcopy(pair[1][base+'fallback'])
    expected['trace']['schema'] = canonical(parallel['schema'])
    expected['trace']['events'][-1].update(start=690, end=931, after='served')
    expected['trace']['final']['branch'] = 'served'
    expected['ledger'][-1].update(start=690, end=931)
    expected['waits']['branch'] = 0
    expected['unmet'] = {}
    put(pair, 'control/second courier', parallel, expected)

    # With one desk, b1 wins the tie and m1 must wait for the release at 510.
    serial = deepcopy(pair[0]['normal/allowed-241/none'])
    serial['schema']['resources']['desk'] = 1
    expected = deepcopy(pair[1]['normal/allowed-241/none'])
    expected['trace']['schema'] = canonical(serial['schema'])
    for index, start in [(1,510), (2,540)]:
        expected['trace']['events'][index].update(start=start, end=start+30)
        expected['ledger'][index].update(start=start, end=start+30)
    expected['waits']['m1'] = 30
    put(pair, 'control/single desk', serial, expected)

    early = deepcopy(pair[0][base+'repair'])
    early['world']['repair'] = 900
    expected = deepcopy(pair[1][base+'repair'])
    expected['trace']['events'][-1].update(start=931, end=961)
    expected['ledger'][-1].update(start=931, end=961)
    put(pair, 'control/early repair', early, expected)
    for delay, start, wait in [(15,720,15), (30,720,0), (31,721,0)]:
        delayed = deepcopy(request)
        delayed['world']['release_delay'] = delay
        expected = deepcopy(pair[1][base+'fallback'])
        expected['waits']['branch'] = wait
        expected['trace']['events'][-1].update(start=start, end=start+241)
        expected['ledger'][-1].update(start=start, end=start+241)
        put(pair, 'control/release delay '+str(delay), delayed, expected)
    for field, value, reason in [('release_delay',-1,'release delay'),('failed',1,'failure flag'),('authorized',None,'permission'),
                                 ('repair',1411,'repair minute'),('branch_minutes',0,'duration'),
                                 ('branch_minutes',721,'day overflow')]:
        changed = deepcopy(request)
        changed['world'][field] = value
        put(pair,'control/'+reason,changed,reason)
    put(pair,'control/unknown option',dict(request,option='auto'),'option')
    put(pair,'control/injected result',dict(request,trace={}),'fields')
    put(pair,'control/unknown version',dict(request,version='simulation/2'),'version')
