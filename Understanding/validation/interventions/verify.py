"""Offline public checks. Neither a blind evaluation nor a generator of withheld answers."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import sys
from reference import allocation, check, read, seal, verify_lock
from demo import example

ROOT = Path(__file__).resolve().parent
CASES = {'response-1': ('benign','allowed-240'), 'response-2': ('harmful','allowed-241'),
         'evidence-1': ('uncertain permission','denied-241'), 'evidence-2': ('no recovery','denied-240')}
NAMES = {'action':'fallback', 'alternative':'repair', 'inaction':'none'}


def rejected(function, reason):
    try:
        function()
    except ValueError as exc:
        check(str(exc) == reason, 'unexpected rejection')
        return str(exc)
    raise ValueError('accepted ' + reason)


def run():
    blind = allocation(read(ROOT / 'public.json'))
    record, index = example(read(ROOT / 'sample.json'))
    receipt = seal([record], index)
    verify_lock([record], index, receipt)
    altered = deepcopy(record)
    altered['variants']['response-2']['options']['action']['outcomes']['branch']['reason'] = 'edited'
    changes = rejected(lambda: verify_lock([altered], index, receipt), 'reference changed')
    outside = rejected(lambda: seal([record], blind), 'family outside allocation')
    archived = read(ROOT / 'routing-traces.json')
    checks = []
    for variant, (case, setting) in CASES.items():
        for action, route in NAMES.items():
            source = archived[case][setting][route]
            option = record['variants'][variant]['options'][action]
            courier = [r for r in source['ledger'] if r['resource'] == 'courier']
            rows = [{k:v for k,v in r.items() if k != 'arrival'} for r in option['ledger']]
            check(rows == [{k:v for k,v in r.items() if k != 'call'} for r in courier], 'ledger mismatch')
            for party, result in option['outcomes'].items():
                actual = source['outcomes'][party]
                check(result['arrival'] == actual['arrival'] and
                      result['served'] == (actual['state'] == 'served'), 'outcome mismatch')
                checks.append(dict(case=case, setting=setting, route=route, party=party,
                                   expected=result, recorded=actual))
    summary = dict(blind_slots=dict(Counter(blind.values())), public_options=len(checks)//2,
                   public_party_outcomes=len(checks), public_accepted_as_blind=False,
                   altered_reference_accepted=False)
    check(summary == read(ROOT / 'expected.json'), 'expected results')
    return summary, dict(reference=record, commitment=receipt, checks=checks,
                         rejections=[changes, outside])


if __name__ == '__main__':
    for name, value in read(ROOT / 'manifest.json')['files'].items():
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == value, name)
    actual, traces = run()
    check(actual == read(ROOT / 'recorded/actual.json'), 'results')
    check(traces == read(ROOT / 'recorded/traces.json'), 'traces')
    if len(sys.argv) == 2:
        print(json.dumps(traces['reference']['variants'][sys.argv[1]], indent=2))
    print('PASS WBS 3.4 public checks | 12 options | 24 party outcomes | no blind answers scored')
