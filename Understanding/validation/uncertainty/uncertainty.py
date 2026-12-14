"""Finite uncertainty over the public library causal/1 graph."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys

if not (Path(__file__).parent / 'causal.py').exists():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'causal'))
from causal import compile_graph, evaluate, fields, require

OUTPUTS = ('release', 'dispatch', 'notice', 'remaining', 'pickup')
BACKUP = 'backup:enables:release'
CURRENT = 'dispatch:consumes:remaining'
ALTERNATIVE = 'release:consumes:remaining'
CONDITIONS = {BACKUP: {'authorized': True}, CURRENT: {'hold': 'dispatch'},
              ALTERNATIVE: {'hold': 'release'}}


def edge_id(edge):
    return ':'.join(edge[k] for k in ('source', 'relation', 'target'))


def check_record(key, record, edge):
    fields(record, ['source', 'status', 'when', 'claim'], 'record fields')
    require(record['source'] == edge['evidence'], 'wrong source')
    status = 'alternative' if key == ALTERNATIVE else 'assumed'
    require(record['status'] == status, 'unsupported evidence status')
    require(type(record['claim']) is str and record['claim'].strip(), 'missing claim')
    condition = record['when']
    require(condition == CONDITIONS.get(key, {}), 'condition')
    if key == BACKUP:
        require(condition['authorized'] is True, 'condition type')


def check_missing(missing):
    fields(missing, ['authorized', 'hold'], 'missing dependency inventory')
    for name, edge in [('authorized', BACKUP), ('hold', CURRENT)]:
        item = missing[name]
        fields(item, ['edge', 'question'], 'gap fields')
        require(item['edge'] == edge, 'gap link')
        require(type(item['question']) is str and item['question'].strip(), 'gap question')


def domain(name, spec, node):
    fields(spec, ['unit', 'min', 'max', 'status', 'source'], 'range fields')
    require(spec['unit'] == node['unit'], 'range unit')
    source = 'van' if name == 'wait' else 'booking'
    require(spec['source'] == source and spec['status'] == 'assumed', 'range provenance')
    low, high = spec['min'], spec['max']
    require(type(low) is int and type(high) is int, 'integer bounds')
    require((0 if name == 'wait' else 1) <= low <= high, 'invalid bounds')
    require(low <= node['base'] <= high, 'baseline outside range')
    return range(low, high + 1)


def prepare(model, packet, evidence):
    compile_graph(model, packet)
    fields(evidence, 'version basis sources edges missing alternatives ranges'.split(), 'evidence fields')
    require(evidence['version'] == 'uncertainty/1' and evidence['basis'] == model['version'], 'version')
    require(evidence['sources'] == packet['evidence'], 'source text')
    edges = {edge_id(e): e for e in model['edges']}
    require(CURRENT in edges and BACKUP in edges and ALTERNATIVE not in edges, 'basis')
    edges[ALTERNATIVE] = dict(edges[CURRENT], source='release')
    fields(evidence['edges'], edges, 'edge inventory')
    for key, edge in edges.items():
        check_record(key, evidence['edges'][key], edge)
    check_missing(evidence['missing'])
    require(evidence['alternatives'] in (['dispatch', 'release'], ['release', 'dispatch']), 'models')
    fields(evidence['ranges'], ['wait', 'remaining'], 'parameters')
    domains = dict(hold=evidence['alternatives'], authorized=[False, True])
    for name, spec in evidence['ranges'].items():
        domains[name] = domain(name, spec, model['nodes'][name])
    require(domains['wait'].stop - 1 + model['nodes']['pickup']['base'] <= 1440, 'day overflow')
    return edges, domains


def choices(case, domains):
    fields(case, [*domains, 'set'], 'case fields')
    require(type(case['set']) is dict and case['set'].keys() <=
            {'dispatch', 'van', 'backup', 'booked', 'closed'}, 'intervention')
    selected = []
    count = 1
    for name, options in domains.items():
        value = case[name]
        if value is not None:
            require(type(value) is type(options[0]) and value in options, 'invalid ' + name)
            options = [value]
        count *= len(options)
        require(count <= 10000, 'public replay limit')
        selected.append(options)
    for row in product(*selected):
        yield dict(zip(domains, row))


def resolve(model, packet, evidence, edges, case, setting):
    graph = deepcopy(model)
    active = [key for key, record in evidence['edges'].items()
              if record['when'].items() <= setting.items()]
    graph['edges'] = [edges[key] for key in active]
    for name in ('wait', 'remaining'):
        graph['nodes'][name]['base'] = setting[name]
    change = {k: dict(unit='boolean', value=v) for k, v in case['set'].items()}
    values = evaluate(graph, packet, change)
    return dict(setting=setting, active=active, values=values)


def assess(model, packet, evidence, case):
    edges, domains = prepare(model, packet, evidence)
    rows = [resolve(model, packet, evidence, edges, case, s) for s in choices(case, domains)]
    outcomes = {key: sorted({row['values'][key] for row in rows}) for key in OUTPUTS}
    gaps = {key: item for key, item in evidence['missing'].items() if case[key] is None}
    return dict(inputs=case, unresolved=gaps, possible=outcomes, traces=rows)
