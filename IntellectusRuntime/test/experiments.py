"""Bind the same immutable public examples to direct and registered Java services."""
from copy import deepcopy
from hashlib import sha256
import json
import zipfile

PINS = {
    '4.2': '6b4643072c8158e54cb644e8eeb230408a76a91cbc25067d057af8c2f24d21b7',
    '3.1': '87974e3840a6ca283b43318c5d4b962aabc04945df289e07c28a260a1c08f8f3',
    '3.2': 'a20a735e72d57a0bed5369804772d97a7680ee6b114978d37abd73fc2ea64bdb',
    '2.3': '6f1f2510353dd9df46f3dc6f3d89382a2fb5a256c50f5659fdf22cca46d5a6d9',
    '2.4': 'c5cd73f6ae9b31ccab1f52051cff7c7369433bb5d1c18b76ac9345873de939e0',
    '3.3': '857fae150afec121de31db823c9d529225564819efcdbf41b11b0ce63cafefb0'
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def archive(base, item):
    path = base / ('wbs-' + item) / ('wbs-' + item + '-v1.zip')
    require(sha256(path.read_bytes()).hexdigest() == PINS[item], item + ' checksum')
    return zipfile.ZipFile(path)


def put(pair, name, request, result):
    inputs, expected = pair
    require(name not in inputs and name not in expected, name)
    inputs[name], expected[name] = request, result


def composition(base, pair):
    with archive(base, '2.3') as z:
        data = json.loads(z.read('inputs.json'))
        flows = json.loads(z.read('recorded/flows.json'))
        packet = json.loads(z.read('packet.json'))
    with archive(base, '2.4') as z:
        predictions = json.loads(z.read('recorded/predictions.json'))
    canonical = json.dumps(packet, sort_keys=True, separators=(',', ':')).encode()
    require(sha256(canonical).hexdigest() == data['schema']['packet'], 'packet')
    require(len(flows) == 24 and flows.keys() == predictions.keys() == data['plans'].keys(), 'plan set')
    for key, plan in data['plans'].items():
        expected = flows[key]['composition']
        trace = expected['trace']
        require(predictions[key] == dict(events=trace['events'], final=trace['final'],
                                         unmet=expected['unmet']), key + ' predictions')
        put(pair, '2.3+2.4/' + key, dict(plan, schema=data['schema'], packet=packet), expected)


def temporal(base, pair):
    with archive(base, '3.3') as z:
        plans = json.loads(z.read('recorded/traces.json'))
        answers = json.loads(z.read('expected.json'))
        schema = json.loads(z.read('temporal-library.json'))
        packet = json.loads(z.read('packet.json'))
    count = 0
    for case, worlds in plans.items():
        for world, options in worlds.items():
            for name, record in options.items():
                key = '/'.join(('3.3', case, world, name))
                _, mobile, _, branch = answers[case][world][name]
                put(pair, key, dict(schema=schema, packet=packet, trace=record['trace']),
                    dict(mobile=mobile, branch=branch))
                count += 1
    require(count == 24, 'routing count')
    for name, event, field, value, reason in [
        ('overlap', -1, 'start', 719, 'over capacity'),
        ('late', -1, 'after', 'served', 'postcondition'),
        ('retry', -2, 'before', 'reserved', 'precondition')
    ]:
        request = deepcopy(pair[0]['3.3/harmful/allowed-241/fallback'])
        request['trace']['events'][event][field] = value
        put(pair, '3.3/control/' + name, request, reason)


def extend(base, cases):
    composition(base, cases['composition'])
    temporal(base, cases['temporal'])
    require(sum(len(pair[0]) for pair in cases.values()) == 126, 'service inventory')
    cases["causal"] = causal(base)
    from scheduling import fixtures
    cases["simulation"] = fixtures(base)
    import alternatives
    cases["alternatives"] = alternatives.fixtures(base, cases["simulation"])
    import outcomes
    cases["outcomes"] = outcomes.fixtures(base, cases["alternatives"][0])
    import tree_cases
    tree_cases.extend(cases["simulation"])
    return cases

def canonical(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def causal(base):
    pair = {}, {}
    with archive(base, '3.1') as z:
        model, packet, records = [json.loads(z.read(name)) for name in
                                  ('model.json','packet.json','recorded/traces.json')]
    common = dict(units={k:v['unit'] for k,v in model['nodes'].items()},
                  model=canonical(model), packet=canonical(packet))
    active = [':'.join(e[k] for k in ('source','relation','target')) for e in model['edges']]
    for key, record in records.items():
        change = record['intervention']
        request = dict(operation='evaluate', model=model, packet=packet, intervention=change)
        expected = record.get('error') or dict(common, values=record['values'], active=active,
                                                intervention=change)
        put(pair, '3.1/'+key, request, expected)
    with archive(base, '3.2') as z:
        evidence, scenarios, results = [json.loads(z.read(name)) for name in
                                        ('evidence.json','cases.json','recorded/traces.json')]
    require(len(records)==17 and len(scenarios)==11 and sum(len(v['traces']) for v in results.values())==42,
            'causal inventory')
    for key, case in scenarios.items():
        request = dict(operation='explore', model=model, packet=packet, evidence=evidence, case=case)
        put(pair,'3.2/'+key,request,dict(results[key], **common))
    routing_gates(base, pair, common, active, model, packet)
    controls(pair)
    require(len(pair[0]) == 65, 'causal inventory')
    return pair


def routing_gates(base, pair, common, active, model, packet):
    """Compare all recorded retry decisions using three unique gate inputs."""
    with archive(base, '3.3') as z:
        plans = json.loads(z.read('recorded/traces.json'))
    count = 0
    for worlds in plans.values():
        for options in worlds.values():
            for plan in options.values():
                for step, gate in plan['decisions'].items():
                    count += 1
                    use_van = step == 'repair'
                    backup = not use_van and plan['world']['authorized']
                    change = {k:dict(unit='boolean',value=v) for k,v in [('van',use_van),('backup',backup)]}
                    require(gate['van'] == use_van and gate['backup'] == backup, 'routing gate inputs')
                    values = dict(gate, wait=0, pickup=720, notice=gate['dispatch'],
                                  remaining=0 if gate['dispatch'] else 1)
                    key = '3.3/gate/' + step + ('-authorized' if backup else '')
                    result = dict(common,values=values,active=active,intervention=change)
                    if key in pair[1]:
                        require(pair[1][key] == result, 'inconsistent routing gate')
                    else:
                        request = dict(operation='evaluate', model=model, packet=packet, intervention=change)
                        put(pair,key,request,result)
    require(count == 14, 'retry decisions')


def controls(pair):
    def reject(name, path, value, reason, source='3.1/baseline'):
        request = deepcopy(pair[0][source])
        target = request
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        put(pair,'control/'+name,request,reason)

    for i, (path, value, error) in enumerate([
        (['packet','evidence','booking'],'changed','packet digest'),
        (['packet','scope'],['branch','mobile'],'parties'),
        (['model','edges',0,'evidence'],'invented','evidence'),
        (['model','edges',7,'unit'],'slots','edge unit'),
        (['model','edges',0,'relation'],'suggests','relation'),
        (['model','edges',4,'source'],'notice','direction'),
        (['model','edges',0,'source'],'dispatch','cycle'),
        (['model','edges',1,'source'],'booked','duplicate dependency'),
        (['model','edges',6,'amount'],2,'invalid result: remaining'),
        (['model','edges',6,'amount'],True,'slot amount'),
        (['operation'],'run','operation'),
        (['model','version'],'causal/2','version'),
        (['model','nodes','booked','base'],1,'base value'),
        (['model','edges',1,'source'],'ghost','endpoint')
    ]):
        reject(str(i)+'-'+error,path,value,error)
    req = deepcopy(pair[0]['3.1/baseline'])
    edges = req['model']['edges']
    edges.append(dict(edges[4],source='van'))
    put(pair,'control/extra controller',req,'single source')
    req = deepcopy(pair[0]['3.1/baseline'])
    req['model']['edges'].reverse()
    req['model']['nodes'] = dict(reversed(req['model']['nodes'].items()))
    original = pair[1]['3.1/baseline']
    put(pair,'control/reordered',req,dict(original, model=canonical(req['model']),
                                           active=list(reversed(original['active']))))
    backup = 'backup:enables:release'
    for i, (path, value, error) in enumerate([
        (['edges',backup,'source'],'booking','wrong source'),
        (['sources','van'],'modified','source text'),
        (['edges',backup,'status'],'observed','unsupported evidence status'),
        (['edges','release:consumes:remaining','when'],{},'condition'),
        (['edges',backup,'when','authorized'],1,'condition'),
        (['alternatives'],['release','release'],'models'),
        (['ranges','wait','unit'],'slots','range unit'),
        (['ranges','remaining','min'],3,'invalid bounds'),
        (['ranges','wait','min'],False,'integer bounds'),
        (['ranges','wait','max'],721,'day overflow'),
        (['ranges','remaining','max'],10001,'public replay limit'),
        (['missing','hold','edge'],backup,'gap link'),
        (['ranges','remaining','source'],'van','range provenance')
    ]):
        reject('explore-'+str(i)+'-'+error,['evidence',*path],value,error,'3.2/combined')
    reject('out of range',['case','wait'],3,'invalid wait','3.2/combined')
    for field, key, reason in [('edges',backup,'edge inventory'),('missing','hold','fields'),
                                ('case','authorized','fields')]:
        req = deepcopy(pair[0]['3.2/combined'])
        del (req['case'] if field=='case' else req['evidence'][field])[key]
        put(pair,'control/missing '+field,req,reason)
    req = deepcopy(pair[0]['3.2/combined'])
    req['evidence']['alternatives'].reverse()
    expected = deepcopy(pair[1]['3.2/combined'])
    expected['traces'].sort(key=lambda row: row['setting']['hold'],reverse=True)
    put(pair,'control/model order',req,expected)
