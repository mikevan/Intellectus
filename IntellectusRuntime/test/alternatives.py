"""Matched comparisons. Reference routes derive from archived WBS 3.3 records, never Java output."""
from copy import deepcopy
from itertools import product
import json
from experiments import archive, put, require

NORMAL = 'normal/allowed-241/'
LATE = 'harmful/allowed-241/'
EARLY = 'benign/allowed-240/'
DENIED = 'uncertain permission/denied-241/'
STRANDED = 'no recovery/denied-240/'


def option(reference, status, response):
    arrivals = dict(mobile=None, branch=None)
    for event in reference['trace']['events']:
        if event['operation'] != 'prepare' and event['outcome'] == 'return':
            arrivals[event['party']] = event['end']
    return dict(availability=status, response=response, arrivals=arrivals, run=reference)


def answers(prefix, available, authorized, records):
    if prefix == NORMAL:
        return {key:option(records[NORMAL+'none'], 'unneeded', 'primary')
                for key in ('action','alternative','inaction')}
    no_retry = option(records[prefix+'none'], 'available', 'no retry')
    repair = (option(records[prefix+'repair'], 'no repair', 'no retry') if prefix == STRANDED
              else option(records[prefix+'repair'], 'available', 'repair'))
    if not available:
        action = dict(repair, availability='no slot')
    elif not authorized:
        key = STRANDED if prefix == STRANDED else DENIED
        action = option(records[key+'fallback'], 'not authorized', repair['response'])
    else:
        action = option(records[prefix+'fallback'], 'available', 'fallback')
    return dict(action=action, alternative=repair, inaction=no_retry)


def reference(prefixes, spec, evidence, records):
    domains = {'hold':['dispatch','release'], 'authorized':[False,True], 'remaining':[1,2]}
    unresolved = {k:v for k,v in evidence['missing'].items() if spec[k] is None}
    rows = []
    for prefix in prefixes:
        for hold, allowed, slots in product(*(v if spec[k] is None else [spec[k]] for k,v in domains.items())):
            setting = dict(hold=hold, authorized=allowed, wait=0, remaining=slots)
            available = slots - int(hold == 'release')
            active = [key for key, rule in evidence['edges'].items() if rule['when'].items() <= setting.items()]
            rows.append(dict(scenario=prefix.split('/')[0], setting=setting, available=available,
                             active=active, options=answers(prefix, available, allowed, records)))
    return dict(unresolved=unresolved, rows=rows)


def fixtures(base, simulation):
    inputs, records = simulation
    with archive(base, '3.2') as z:
        evidence = json.loads(z.read('evidence.json'))
    pair = {}, {}

    def batch(name, prefixes, hold=None, authorized=True, remaining=1):
        scenarios = []
        for prefix in prefixes:
            row = dict(inputs[prefix+'fallback']['world'], id=prefix.split('/')[0])
            del row['authorized']
            scenarios.append(row)
        spec = dict(hold=hold, authorized=authorized, remaining=remaining)
        sample = inputs[NORMAL+'none']
        request = {k:sample[k] for k in ('model','schema','packet')}
        request.update(version='alternatives/1', scenarios=scenarios, uncertainty=spec, evidence=evidence)
        put(pair, name, request, reference(prefixes, spec, evidence, records))

    batch('matched', [EARLY,LATE])
    batch('all settings', [NORMAL,LATE], authorized=None, remaining=None)
    batch('no repair', [STRANDED], authorized=False)
    batch('one free', [LATE], hold='release', remaining=2)
    batch('dispatch only', [LATE], hold='dispatch')
    batch('reverse', [LATE,EARLY])
    batch('permission', [LATE], hold='dispatch', authorized=None)
    batch('unavailable', [LATE], hold='release')
    require(pair[1]['matched']['rows'] == pair[1]['reverse']['rows'][2:] +
            pair[1]['reverse']['rows'][:2], 'scenario dependence')
    controls(pair)
    require(len(pair[0]) == 22, 'alternatives inventory')
    require(sum(len(v['rows']) for v in pair[1].values() if isinstance(v,dict)) == 31,
            'alternatives row count')
    return pair


def controls(pair):
    for key, value, reason in [
        ('version','alternatives/2','version'), ('scenarios',[],'scenario count'),
        ('hold','other','invalid hold'), ('remaining',3,'invalid remaining'),
        ('authorized',1,'invalid authorized'), ('release_delay',-2,'release delay'),
        ('branch_minutes',0,'duration'), ('failed',None,'failure flag'), ('repair',1440,'repair minute'),
        ('trace',{},'fields')]:
        request = deepcopy(pair[0]['matched'])
        if key in request:
            request[key] = value
        elif key in request['uncertainty']:
            request['uncertainty'][key] = value
        else:
            request['scenarios'][-1][key] = value
        put(pair, 'control/'+key, request, reason)
    request = deepcopy(pair[0]['matched'])
    request['scenarios'][1]['id'] = 'benign'
    put(pair,'control/duplicate',request,'duplicate scenario')
    request = deepcopy(pair[0]['all settings'])
    request['scenarios'] = [dict(request['scenarios'][0], id=str(i)) for i in range(9)]
    put(pair,'control/limit',request,'comparison limit')
    request = deepcopy(pair[0]['matched'])
    del request['uncertainty']['hold']
    put(pair,'control/omitted hold', request, 'fields')
    request = deepcopy(pair[0]['matched'])
    request['evidence']['sources']['van'] = 'changed'
    put(pair,'control/source', request, 'source text')
