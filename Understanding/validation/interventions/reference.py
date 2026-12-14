"""Validate an intervention reference before any predictions are accepted."""
import hashlib
import json
from pathlib import Path

OPTIONS = ('action', 'alternative', 'inaction')
VARIANTS = ('response-1', 'response-2', 'evidence-1', 'evidence-2')
PUBLIC = '8ce3be1df38145baf72a9a49a48ad4beb9a69e48e6c0a1d8b54cb076751156d0'


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def fields(item, keys, reason):
    check(type(item) is dict and item.keys() == set(keys), reason)


def unique(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), 'duplicate key')
    return result


def read(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique)


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def write(path, value):
    with Path(path).open('x', encoding='utf8', newline='\n') as out:
        json.dump(value, out, indent=2, sort_keys=True, allow_nan=False)
        out.write('\n')


def allocation(public):
    check(digest(public) == PUBLIC, 'allocation commitment')
    return {key: label for label, parts in public['partitions'].items() for key in parts['blind']}


def text(value):
    return type(value) is str and bool(value.strip())


def integer(value):
    return type(value) is int and value >= 0


def ledger(rows, limits):
    check(type(rows) is list, 'ledger')
    changes, arrivals = {}, {}
    for row in rows:
        fields(row, 'resource start end units arrival'.split(), 'ledger fields')
        resource, start, end, units = (row[k] for k in ('resource', 'start', 'end', 'units'))
        check(text(resource) and resource in limits, 'resource')
        check(integer(start) and integer(end) and start < end, 'time')
        check(integer(units) and units > 0, 'units')
        party = row['arrival']
        if party is not None:
            check(text(party) and party not in arrivals, 'duplicate arrival')
            arrivals[party] = end
        for tick, delta in [(start, units), (end, -units)]:
            key = (resource, tick)
            changes[key] = changes.get(key, 0) + delta
    active = dict.fromkeys(limits, 0)
    for (resource, _), delta in sorted(changes.items()):
        active[resource] += delta
        check(active[resource] <= limits[resource], 'over capacity')
    return arrivals


def validate_option(option, deadlines, limits):
    fields(option, ['ledger', 'outcomes', 'intervention'], 'option fields')
    check(text(option['intervention']), 'intervention')
    arrivals = ledger(option['ledger'], limits)
    check(arrivals.keys() <= deadlines.keys(), 'unknown arrival')
    fields(option['outcomes'], deadlines, 'party set')
    for party, result in option['outcomes'].items():
        fields(result, ['arrival', 'served', 'reason'], 'outcome fields')
        arrival = result['arrival']
        check(arrival is None or integer(arrival), 'arrival type')
        check(arrival == arrivals.get(party), 'unbacked arrival')
        check(result['served'] is (arrival is not None and arrival <= deadlines[party]), 'deadline')
        check(text(result['reason']), 'reason')


def validate_variant(variant):
    fields(variant, 'context response deadlines limits options'.split(), 'variant fields')
    check(text(variant['context']) and text(variant['response']), 'variant context')
    for key in ('deadlines', 'limits'):
        values = variant[key]
        check(type(values) is dict and values and all(text(k) and integer(v) and v > 0
                                                      for k, v in values.items()), key)
    fields(variant['options'], OPTIONS, 'option set')
    for option in variant['options'].values():
        validate_option(option, variant['deadlines'], variant['limits'])


def validate_family(record, blind):
    fields(record, 'id family author checker policy provenance variants'.split(), 'family fields')
    check(all(text(record[k]) for k in ('id', 'author', 'checker', 'policy', 'provenance')), 'provenance')
    check(record['author'].strip().casefold() != record['checker'].strip().casefold(), 'same checker')
    key = digest([record['id'], record['family']])
    check(key in blind, 'family outside allocation')
    fields(record['variants'], VARIANTS, 'variant set')
    for variant in record['variants'].values():
        validate_variant(variant)
    return key


def seal(records, blind):
    check(type(records) is list, 'reference list')
    refs = {}
    for record in records:
        key = validate_family(record, blind)
        check(key not in refs, 'duplicate family')
        refs[key] = digest(record)
    check(refs.keys() == blind.keys() and refs, 'incomplete allocation')
    return digest(refs)


def verify_lock(records, blind, locked):
    check(seal(records, blind) == locked, 'reference changed')
