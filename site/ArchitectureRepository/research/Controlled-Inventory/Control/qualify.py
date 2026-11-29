"""Independent black-box qualification; never imports the subject."""
import json
from pathlib import Path
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
APP = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'Reference' / 'app.py'
OK = {'ok': True}


def error(code):
    return {'ok': False, 'error': code}


def op(name, **fields):
    return {'op': name, **fields}


def state(products=None, orders=None):
    return {'ok': True, 'products': products or {}, 'orders': orders or {}}


def stock(a, r, f):
    return dict(available=a, reserved=r, fulfilled=f)


def order(p, q, s):
    return dict(product=p, quantity=q, status=s)


class Suite:
    def __init__(self):
        self.checks = 0
        self.failures = []
        self.scenarios = []

    def run(self, name, pairs):
        payload = '\n'.join(x if isinstance(x, str) else json.dumps(x) for x, _ in pairs) + '\n'
        proc = subprocess.run([sys.executable, '-B', str(APP)], input=payload, text=True,
                              encoding='utf-8', capture_output=True, timeout=15)
        lines = proc.stdout.splitlines()
        self.checks += len(pairs) + 1
        if proc.returncode or len(lines) != len(pairs):
            self.failures.append({'scenario': name, 'exit': proc.returncode, 'lines': len(lines), 'stderr': proc.stderr})
        for i, ((request, expected), line) in enumerate(zip(pairs, lines)):
            try:
                actual = json.loads(line)
            except ValueError:
                actual = line
            if actual != expected:
                self.failures.append(dict(scenario=name, index=i, request=request, expected=expected, actual=actual))
        if len(lines) < len(pairs):
            self.failures.extend(dict(scenario=name, index=i, error='missing response') for i in range(len(lines), len(pairs)))
        self.scenarios.append({'name': name, 'requests': len(pairs)})


s = Suite()
s.run('reference lifecycle and independent products', [
    (op('inspect'), state()), (op('register', product='A', quantity=10), OK),
    (op('register', product='B', quantity=3), OK), (op('reserve', order='x', product='A', quantity=4), OK),
    (op('reserve', order='y', product='A', quantity=6), OK),
    (op('inspect'), state({'A': stock(0, 10, 0), 'B': stock(3, 0, 0)}, {'x': order('A', 4, 'reserved'), 'y': order('A', 6, 'reserved')})),
    (op('fulfill', order='x'), OK), (op('cancel', order='y'), OK),
    (op('replenish', product='A', quantity=2), OK),
    (op('inspect'), state({'A': stock(8, 0, 4), 'B': stock(3, 0, 0)}, {'x': order('A', 4, 'fulfilled'), 'y': order('A', 6, 'cancelled')})),
    (op('reserve', order='z', product='A', quantity=8), OK),
    (op('inspect'), state({'A': stock(0, 8, 4), 'B': stock(3, 0, 0)}, {'x': order('A', 4, 'fulfilled'), 'y': order('A', 6, 'cancelled'), 'z': order('A', 8, 'reserved')})),
])
s.run('invalid requests and precedence', [
    (op('register', product='A', quantity=2), OK),
    (op('reserve', order='x', product='A', quantity=2), OK),
    (op('fulfill', order='x'), OK),
    (op('register', product='A', quantity=1), error('duplicate_product')),
    (op('reserve', order='x', product='missing', quantity=99), error('duplicate_order')),
    (op('reserve', order='y', product='missing', quantity=99), error('unknown_product')),
    (op('reserve', order='y', product='A', quantity=1), error('insufficient_inventory')),
    (op('replenish', product='missing', quantity=1), error('unknown_product')),
    (op('cancel', order='missing'), error('unknown_order')),
    (op('fulfill', order='missing'), error('unknown_order')),
    (op('cancel', order='x'), error('invalid_order_state')),
    (op('fulfill', order='x'), error('invalid_order_state')),
    *[(x, error('invalid_request')) for x in [None, [], {}, 'not JSON', op('INSPECT'), op('inspect', extra=1), op('reserve', order='x', product='A', quantity=True), op('register', product='', quantity=8), op('register', product='A', quantity=0), op('register', product='A', quantity=1.0), op('register', product=4, quantity=1), op('register', product='A', quantity=-1), op('reserve', product='A', quantity=2)]],
    (op('inspect'), state({'A': stock(0, 0, 2)}, {'x': order('A', 2, 'fulfilled')})),
])
s.run('fresh process', [(op('inspect'), state())])

# Independent oracle: cumulative stock receipts and order ledger determine balances,
# rather than replaying the reference implementation's mutable stock arithmetic.
for seed in range(12):
    rng = random.Random(seed)
    receipts = {'A': 5, 'B': 7}
    ledger = {}
    pairs = [(op('register', product=p, quantity=q), OK) for p, q in receipts.items()]
    def snapshot():
        products = {}
        for p, total in receipts.items():
            r = sum(o['quantity'] for o in ledger.values() if o['product'] == p and o['status'] == 'reserved')
            f = sum(o['quantity'] for o in ledger.values() if o['product'] == p and o['status'] == 'fulfilled')
            products[p] = stock(total-r-f, r, f)
        return state(products, {k: dict(v) for k, v in ledger.items()})
    for i in range(60):
        p = rng.choice(['A', 'B'])
        q = rng.randrange(1, 9)
        name = rng.choice(['reserve', 'cancel', 'fulfill', 'replenish'])
        key = str(rng.randrange(i+1))
        if name == 'replenish':
            receipts[p] += q
            request, expected = op(name, product=p, quantity=q), OK
        elif name == 'reserve':
            request = op(name, order=key, product=p, quantity=q)
            if key in ledger:
                expected = error('duplicate_order')
            elif snapshot()['products'][p]['available'] < q:
                expected = error('insufficient_inventory')
            else:
                ledger[key] = order(p, q, 'reserved')
                expected = OK
        else:
            request = op(name, order=key)
            if key not in ledger:
                expected = error('unknown_order')
            elif ledger[key]['status'] != 'reserved':
                expected = error('invalid_order_state')
            else:
                ledger[key]['status'] = 'fulfilled' if name == 'fulfill' else 'cancelled'
                expected = OK
        pairs.extend([(request, expected), (op('inspect'), snapshot())])
    s.run(f'held-out ledger sequence {seed}', pairs)

result = dict(subject=str(APP), checks=s.checks, passed=s.checks-len(s.failures), failures=s.failures, scenarios=s.scenarios)
print(json.dumps(result, indent=2))
sys.exit(bool(s.failures))
