"""causal/1: typed, acyclic dependencies for a single synthetic decision."""
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
import sys

if not (Path(__file__).parent / 'architecture.py').exists():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from architecture import digest, fields, require, validate

# relation -> source kinds, target kind, edge unit
FLAGS = ('fact', 'gate', 'switch')
TYPES = {
    'requires': (FLAGS, 'gate', 'boolean'),
    'enables': (FLAGS, 'gate', 'boolean'),
    'inhibits': (FLAGS, 'gate', 'boolean'),
    'controls': (FLAGS, 'switch', 'boolean'),
    'informs': (FLAGS, 'observation', 'boolean'),
    'delays': (('duration',), 'clock', 'minutes'),
    'consumes': (FLAGS, 'balance', 'slots'),
}
UNITS = dict(fact='boolean', gate='boolean', switch='boolean', observation='boolean',
             duration='minutes', clock='minutes-after-midnight', balance='slots')


def typed(unit, value):
    if unit == 'boolean':
        return type(value) is bool
    if type(value) is not int or value < 0:
        return False
    return unit == 'slots' or value <= 1440


def check_node(key, node, packet):
    require(type(key) is str and key.strip() == key and key, 'node id')
    fields(node, ['kind', 'unit', 'party', 'base'], 'node fields')
    kind = node['kind']
    require(type(kind) is str and kind in UNITS, 'kind')
    require(node['unit'] == UNITS[kind], 'node unit')
    require(node['party'] in packet['scope'], 'party')
    if kind in ('gate', 'switch', 'observation'):
        require(node['base'] is None, 'derived base')
    else:
        require(typed(node['unit'], node['base']), 'base value')


def check_edge(edge, nodes, packet):
    fields(edge, 'source target relation unit amount evidence'.split(), 'edge fields')
    relation = edge['relation']
    require(type(relation) is str and relation in TYPES, 'relation')
    source, target = edge['source'], edge['target']
    require(all(type(k) is str and k in nodes for k in (source, target)), 'endpoint')
    origins, destination, unit = TYPES[relation]
    require(nodes[source]['kind'] in origins and nodes[target]['kind'] == destination, 'direction')
    require(edge['unit'] == unit, 'edge unit')
    require(type(edge['evidence']) is str and edge['evidence'] in packet['evidence'], 'evidence')
    if relation == 'consumes':
        require(type(edge['amount']) is int and edge['amount'] > 0, 'slot amount')
    else:
        require(edge['amount'] is None, 'unexpected amount')


def compile_graph(model, packet):
    validate(packet)
    fields(model, ['version', 'packet', 'nodes', 'edges'], 'model fields')
    require(model['version'] == 'causal/1', 'version')
    require(model['packet'] == digest(packet), 'packet digest')
    nodes = model['nodes']
    require(type(nodes) is dict and nodes and type(model['edges']) is list, 'structure')
    for key, node in nodes.items():
        check_node(key, node, packet)
    require({n['party'] for n in nodes.values()} == set(packet['scope']), 'scope coverage')
    incoming = {k: {} for k in nodes}
    for edge in model['edges']:
        check_edge(edge, nodes, packet)
        links = incoming[edge['target']]
        require(edge['source'] not in links, 'duplicate dependency')
        links[edge['source']] = edge
    for key, node in nodes.items():
        if node['kind'] in ('switch', 'observation'):
            require(len(incoming[key]) == 1, 'single source')
        if node['kind'] == 'gate':
            require(any(e['relation'] != 'inhibits' for e in incoming[key].values()), 'positive input')
    try:
        order = list(TopologicalSorter(incoming).static_order())
    except CycleError:
        raise ValueError('cycle') from None
    return order, incoming


def gate(edges, values):
    groups = {'requires': [], 'enables': [], 'inhibits': []}
    for source, edge in edges.items():
        groups[edge['relation']].append(values[source])
    allowed = not groups['enables'] or any(groups['enables'])
    return all(groups['requires']) and allowed and not any(groups['inhibits'])


def calculate(node, edges, values):
    kind = node['kind']
    if kind == 'gate':
        return gate(edges, values)
    if kind in ('switch', 'observation'):
        return values[next(iter(edges))]
    if kind == 'clock':
        return node['base'] + sum(values[k] for k in edges)
    if kind == 'balance':
        return node['base'] - sum(e['amount'] for k, e in edges.items() if values[k])
    return node['base']


def evaluate(model, packet, intervention):
    order, incoming = compile_graph(model, packet)
    require(type(intervention) is dict and intervention.keys() <= model['nodes'].keys(), 'unknown target')
    values = {}
    for key in order:
        node = model['nodes'][key]
        if key in intervention:
            change = intervention[key]
            fields(change, ['unit', 'value'], 'intervention fields')
            require(change['unit'] == node['unit'], 'intervention unit')
            value = change['value']
        else:
            value = calculate(node, incoming[key], values)
        require(typed(node['unit'], value), 'invalid result: ' + key)
        values[key] = value
    return values
