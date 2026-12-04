"""A bounded, deterministic synthetic experience, not a Navier–Stokes solver."""
from dataclasses import dataclass, asdict
import argparse
import json

@dataclass
class State:
    raw: int = 0
    finished: int = 0
    delivered: int = 0
    received: int = 0

class Facility:
    def __init__(self, raw_capacity=8, finished_capacity=4):
        self.state = State()
        self.raw_capacity = raw_capacity
        self.finished_capacity = finished_capacity
        self.events = []

    def execute(self, kind, quantity, tick):
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("quantity must be a positive integer")
        s = self.state
        before = asdict(s)
        if kind == 'receive':
            moved = min(quantity, self.raw_capacity - s.raw)
            s.raw += moved
            s.received += moved
        elif kind == 'assemble':
            moved = min(quantity, s.raw, self.finished_capacity - s.finished)
            s.raw -= moved
            s.finished += moved
        elif kind == 'ship':
            moved = min(quantity, s.finished)
            s.finished -= moved
            s.delivered += moved
        else:
            raise ValueError("unknown flow")
        result = {'sequence': len(self.events), 'tick': tick, 'flow': kind,
                  'requested': quantity, 'completed': moved,
                  'outcome': 'complete' if moved == quantity else 'partial' if moved else 'blocked',
                  'before': before, 'after': asdict(s)}
        self.events.append(result)
        return result

def observe():
    facility = Facility()
    for tick in range(12):
        for kind, quantity in [('receive', 3), ('assemble', 2), ('ship', 1 if tick < 6 else 4)]:
            facility.execute(kind, quantity, tick)
    return {'capacities': {'raw': facility.raw_capacity, 'finished': facility.finished_capacity},
            'events': facility.events}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', help='new JSON trace path (never overwritten)')
    args = parser.parse_args()
    with open(args.output, 'x') as output:
        json.dump(observe(), output, indent=2)
