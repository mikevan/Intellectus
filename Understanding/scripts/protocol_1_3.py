"""Public WBS 1.3 controls. Never reads blind cases or calls a model."""
from hashlib import sha256
import json
from math import isclose
from statistics import mean


def allocate(families, seed):
    """Allocate pre-grouped family IDs within each stratum in blocks of ten."""
    slots = ['development'] * 6 + ['calibration'] * 2 + ['blind'] * 2
    result = {}
    for stratum, ids in sorted(families.items()):
        if not ids or len(ids) % 10:
            raise ValueError('incomplete block')
        def key(family):
            return sha256(json.dumps([seed, stratum, family],
                                      separators=(',', ':')).encode()).digest()
        for index, family in enumerate(sorted(ids, key=key)):
            if family in result:
                raise ValueError('family reused')
            result[family] = slots[index % 10]
    return result


def check_partition(rows, assigned):
    seen = {}
    for family, variant, signature, split in rows:
        if assigned[family] != split:
            raise ValueError('variant moved across partitions')
        if seen.setdefault(signature, split) != split:
            raise ValueError('shared signature across partitions')


def score(probabilities, outcomes):
    if len(probabilities) != len(outcomes) or not outcomes:
        raise ValueError('incomplete forecast')
    if any(not 0 <= p <= 1 for p in probabilities):
        raise ValueError('invalid probability')
    if any(y not in (0, 1) for y in outcomes):
        raise ValueError('invalid outcome')
    return mean((p - y) ** 2 for p, y in zip(probabilities, outcomes))


def main():
    ids = [f'public-{i}' for i in range(10)]
    assigned = allocate({'demo': ids}, 'public-demo')
    assert assigned == allocate({'demo': ids[::-1]}, 'public-demo')
    counts = {part: list(assigned.values()).count(part) for part in sorted(set(assigned.values()))}
    assert counts == {'development': 6, 'calibration': 2, 'blind': 2}
    rows = [(f, v, f, part) for f, part in assigned.items() for v in ('original', 'renamed')]
    check_partition(rows, assigned)
    dev = next(f for f in assigned if assigned[f] == 'development')
    blind = next(f for f in assigned if assigned[f] == 'blind')
    rejected = []
    for injected in [(dev, 'paraphrase', dev, 'blind'), (blind, 'clone', dev, 'blind')]:
        try:
            check_partition(rows + [injected], assigned)
        except ValueError as error:
            rejected.append(str(error))
        else:
            raise AssertionError('leak accepted')
    outcomes = [0, 1]
    forecasts = {'misassigned': [0.9, 0.1], 'aligned': [0.1, 0.9]}
    losses = {k: score(v, outcomes) for k, v in forecasts.items()}
    assert isclose(losses['misassigned'], .81) and isclose(losses['aligned'], .01)
    print(json.dumps(dict(public_demo_only=True, family_counts=counts, allocation=assigned,
                          rejected=rejected, party_order=['mobile', 'branch'], served=outcomes,
                          forecasts=forecasts, brier=losses), indent=2))


if __name__ == '__main__':
    main()
