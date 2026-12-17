"""Compute expectations from the published 4.2 arrivals and the public timetable."""
from copy import deepcopy
import json
from experiments import archive, canonical, put, require


def party_result(party, arrival, probability, failed):
    deadline = {'mobile': 720, 'branch': 960}[party]
    failure = 540 if party == 'mobile' and failed else None
    open_at_close = arrival is None
    timely = not open_at_close and arrival <= deadline
    return dict(probability=probability, arrival=arrival, deadline=deadline, on_time=timely,
                severity='on time' if timely else 'undelivered' if open_at_close else 'late',
                loss_minutes=max(0, (1440 if open_at_close else arrival) - deadline),
                lower_bound=open_at_close, failure=failure,
                recovery_minutes=None if failure is None or open_at_close else arrival - failure,
                deadline_reversible=None if timely else False,
                access='timely' if timely else 'unresolved' if open_at_close else 'restored late')


def reference(request, batch):
    failures = {s['id']: s['failed'] for s in request['comparison']['scenarios']}
    rows = []
    for row in batch['rows']:
        scenario = row['scenario']
        options = {}
        for policy, result in row['options'].items():
            forecast = request['forecasts'][scenario][policy]
            parties = {p: party_result(p, result['arrivals'][p], forecast[p], failures[scenario])
                       for p in ('mobile', 'branch')}
            options[policy] = dict(parties=parties, missed=[p for p in parties if not parties[p]['on_time']],
                                   trace_digest=canonical(result['run']['trace']))
        rows.append(dict(scenario=scenario, setting=row['setting'], options=options))
    record = dict(input=request, comparison=batch, outcomes=rows, horizon=1440)
    return dict(record=record, digest=canonical(record))


def fixtures(base, inputs):
    with archive(base, '4.2') as z:
        batches = json.loads(z.read('expected.json'))
    pair = {}, {}
    for name, batch in batches.items():
        if isinstance(batch, str):
            continue
        read = dict(version='outcomes/1', id='run-'+name.replace(' ', '-'), operation='read')
        forecasts = {s['id']: dict(action=dict(mobile=0.8, branch=0.6 if s['id']=='harmful' else 1),
                                    alternative=dict(mobile=0.2, branch=0.9),
                                    inaction=dict(mobile=0, branch=1))
                     for s in inputs[name]['scenarios']}
        request = dict(read, operation='record', comparison=inputs[name], forecasts=forecasts)
        expected = reference(request, batch)
        put(pair, name, request, expected)
        put(pair, 'read/'+name, read, expected)
    require(len(pair[0]) == 16, 'record inventory')
    original = pair[0]['matched']
    changed = deepcopy(original)
    changed['forecasts']['benign']['action']['mobile'] = 0
    put(pair, 'overwrite', changed, 'duplicate record')
    put(pair, 'unchanged', pair[0]['read/matched'], pair[1]['matched'])
    fresh = dict(original, id='unused')
    for key, value, reason in [('version','outcomes/2','version'), ('operation','edit','operation'),
                               ('id','../invalid','record id'), ('forecasts',{},'forecast scenarios'),
                               ('outcomes',[],'fields')]:
        put(pair, 'invalid/'+key, dict(fresh, **{key:value}), reason)
    for i, value in enumerate([True, -0.01, 1.01, None, '0.3']):
        bad = deepcopy(fresh)
        bad['forecasts']['harmful']['inaction']['branch'] = value
        put(pair, 'probability/'+str(i), bad, 'probability')
    for key in ['party', 'policy', 'deadline', 'duration']:
        bad = deepcopy(fresh)
        if key == 'party':
            del bad['forecasts']['benign']['action']['branch']
        if key == 'policy':
            del bad['forecasts']['benign']['action']
        if key == 'deadline':
            bad['comparison']['schema']['operations']['van-delivery']['return'][0]['through'] += 1
        if key == 'duration':
            bad['comparison']['scenarios'][-1]['branch_minutes'] = 0
        put(pair, 'invalid/'+key, bad, {'deadline':'delivery window','duration':'duration'}.get(key,'fields'))
    put(pair, 'atomic', dict(pair[0]['read/matched'],id='unused'), 'missing record')
    return pair
