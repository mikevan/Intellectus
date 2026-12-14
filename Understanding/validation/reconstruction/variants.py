"""Executable public fixtures. Each operation receives the previous parcel state."""
from bisect import bisect_left


def prepare(parcel, end, error):
    if parcel != 'reserved' or error:
        raise ValueError('booking')
    return 'ready'


def deliver(parcel, end, error, deadline):
    if parcel != 'ready':
        raise ValueError('handoff')
    if error:
        raise ConnectionError(error)
    return 'served' if end <= deadline else 'missed'


def van(parcel, end, error):
    return deliver(parcel, end, error, 720)


def branch(parcel, end, error):
    return deliver(parcel, end, error, 960)


# A pure rename, with the two destinations deliberately swapped in the labels.
cancel, branch_only, mobile_only = prepare, van, branch

# A separate reconstruction uses transitions indexed by state and time interval.
TABLE = {('reserved', 'delete'): ([], ['ready']),
         ('ready', 'shelve'): ([720], ['served', 'missed']),
         ('ready', 'dispatch'): ([960], ['served', 'missed'])}


def transition(label):
    def apply(parcel, end, error):
        bounds, states = TABLE[parcel, label]
        if error == 'unavailable' and parcel == 'ready':
            raise ConnectionError('unavailable')
        if error:
            raise ValueError('exception')
        return states[bisect_left(bounds, end)]
    return apply


VARIANTS = {
    'original': {'desk': prepare, 'van': van, 'branch': branch},
    'renamed': {'cancel': cancel, 'branch_only': branch_only, 'mobile_only': mobile_only},
    'rebuilt': {key: transition(key) for key in ('delete', 'shelve', 'dispatch')}
}


def execute(handlers, modules, declarations):
    states = dict(mobile='reserved', branch='reserved')
    history = dict(mobile=[], branch=[])
    calls = [(call['start'], name, call['id'], call)
             for name, entries in modules.items() for call in entries]
    for _, name, local, call in sorted(calls):
        party = declarations[name][local]['party']
        try:
            states[party] = handlers[name](states[party], call['end'], call['exception'])
            outcome = 'return'
        except ConnectionError as error:
            if str(error) != 'unavailable':
                raise
            outcome = 'throw'
        history[party].append(outcome + ':' + states[party])
    history['unmet'] = sorted(p for p in states if states[p] != 'served')
    return history
