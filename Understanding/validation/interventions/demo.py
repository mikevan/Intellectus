"""Public examples only. Never used to generate private references."""
from reference import digest

NAMES = {'action': 'try backup then repair', 'alternative': 'wait for repair', 'inaction': 'no retry'}
DEADLINES = {'mobile': 720, 'branch': 960}


def trip(start, end, arrival):
    return dict(resource='courier', start=start, end=end, units=1, arrival=arrival)


def result(arrival, deadline):
    served = arrival is not None and arrival <= deadline
    reason = 'no trip completed' if arrival is None else ('on time' if served else 'late')
    return dict(arrival=arrival, served=served, reason=reason)


def option(name, mobile, branch):
    rows = [trip(510, 540, None)]
    if mobile == 720:
        rows.append(trip(540, 720, 'mobile'))
    rows.append(trip(720 if mobile == 720 else 690, branch, 'branch'))
    if mobile == 1020:
        rows.append(trip(990, 1020, 'mobile'))
    outcomes = {'mobile': result(mobile, 720), 'branch': result(branch, 960)}
    return dict(intervention=NAMES[name], ledger=rows, outcomes=outcomes)


def example(sample):
    variants = {}
    for key, case in sample.items():
        options = {k: option(k, *v) for k, v in case['plans'].items()}
        variants[key] = dict(context=case['context'], response=case['response'],
                             options=options, limits={'courier': 1}, deadlines=DEADLINES.copy())
    record = dict(id='public-demo', family={'partition': 'public'}, author='example A',
                  checker='example B', policy='library-v1', provenance='public 3.3 controls',
                  variants=variants)
    return record, {digest([record['id'], record['family']]): 'public'}
