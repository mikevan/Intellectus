import json
from pathlib import Path
import unittest
from causal import evaluate

ROOT = Path(__file__).resolve().parent


class Controls(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads((ROOT / 'model.json').read_bytes())
        base = ROOT if (ROOT / 'packet.json').exists() else ROOT.parent
        self.packet = json.loads((base / 'packet.json').read_bytes())
        self.edges = self.graph['edges']

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            evaluate(self.graph, self.packet, {})

    def test_packet(self):
        self.packet['evidence']['booking'] = 'changed'
        self.reject('packet digest')

    def test_scope(self):
        self.packet['scope'].reverse()
        self.reject('parties')

    def test_evidence(self):
        self.edges[0]['evidence'] = 'invented'
        self.reject('evidence')

    def test_unit(self):
        self.edges[-1]['unit'] = 'slots'
        self.reject('edge unit')

    def test_relation(self):
        self.edges[0]['relation'] = 'suggests'
        self.reject('relation')

    def test_information_is_not_control(self):
        self.edges[4]['source'] = 'notice'
        self.reject('direction')

    def test_cycle(self):
        self.edges[0]['source'] = 'dispatch'
        self.reject('cycle')

    def test_duplicate(self):
        self.edges.append(self.edges[0])
        self.reject('duplicate dependency')

    def test_insufficient_capacity(self):
        self.edges[6]['amount'] = 2
        self.reject('invalid result: remaining')

    def test_amount(self):
        self.edges[6]['amount'] = True
        self.reject('slot amount')

    def test_extra_controller(self):
        self.edges.append(dict(self.edges[4], source='van'))
        self.reject('single source')

    def test_order(self):
        prior = evaluate(self.graph, self.packet, {})
        self.edges.reverse()
        self.graph['nodes'] = dict(reversed(self.graph['nodes'].items()))
        self.assertEqual(prior, evaluate(self.graph, self.packet, {}))


if __name__ == '__main__':
    unittest.main()
