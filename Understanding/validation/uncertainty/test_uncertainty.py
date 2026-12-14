from copy import deepcopy
import json
from pathlib import Path
import unittest
from uncertainty import assess, BACKUP, CURRENT, ALTERNATIVE

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


class Controls(unittest.TestCase):
    def setUp(self):
        local = (ROOT / 'model.json').exists()
        self.model = read((ROOT if local else ROOT.parent / 'causal') / 'model.json')
        self.packet = read((ROOT if local else ROOT.parent) / 'packet.json')
        self.data = read(ROOT / 'evidence.json')
        self.cases = read(ROOT / 'cases.json')

    def check(self, name='combined'):
        return assess(self.model, self.packet, self.data, self.cases[name])

    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message):
            self.check()

    def test_unrecorded_edge(self):
        del self.data['edges'][CURRENT]
        self.reject('edge inventory')

    def test_wrong_evidence(self):
        self.data['edges'][BACKUP]['source'] = 'booking'
        self.reject('wrong source')

    def test_altered_source(self):
        self.data['sources']['van'] = 'Backup approved'
        self.reject('source text')

    def test_unsupported_claim(self):
        self.data['edges'][BACKUP]['status'] = 'observed'
        self.reject('unsupported evidence status')

    def test_unconditional_alternative(self):
        self.data['edges'][ALTERNATIVE]['when'] = {}
        self.reject('condition')

    def test_boolean_condition(self):
        self.data['edges'][BACKUP]['when']['authorized'] = 1
        self.reject('condition type')

    def test_untracked_gap(self):
        del self.data['missing']['hold']
        self.reject('missing dependency inventory')

    def test_duplicate_model(self):
        self.data['alternatives'] = ['release', 'release']
        self.reject('models')

    def test_units(self):
        self.data['ranges']['wait']['unit'] = 'slots'
        self.reject('range unit')

    def test_bounds(self):
        self.data['ranges']['remaining']['min'] = 3
        self.reject('invalid bounds')

    def test_boolean_bounds(self):
        self.data['ranges']['wait']['min'] = False
        self.reject('integer bounds')

    def test_midnight(self):
        self.data['ranges']['wait']['max'] = 721
        self.reject('day overflow')

    def test_outside_range(self):
        self.cases['combined']['wait'] = 3
        self.reject('invalid wait')

    def test_unknown_is_explicit(self):
        del self.cases['combined']['authorized']
        self.reject('case fields')

    def test_single_model(self):
        for row in self.check()['traces']:
            self.assertEqual(len(set(row['active']) & {CURRENT, ALTERNATIVE}), 1)
            self.assertEqual(BACKUP in row['active'], row['setting']['authorized'])

    def test_joint_outcomes(self):
        rows = self.check()['traces']
        self.assertEqual(len({tuple(sorted(r['setting'].items())) for r in rows}), 24)
        for row in rows:
            s = row['setting']
            held = int(s['authorized'] and s['hold'] == 'release')
            self.assertEqual(row['values']['remaining'], s['remaining'] - held)
            self.assertEqual(row['values']['pickup'], 720 + s['wait'])
            self.assertEqual(row['values']['release'], s['authorized'])

    def test_original_unchanged(self):
        before = deepcopy(self.model)
        self.check()
        self.assertEqual(before, self.model)

    def test_model_order(self):
        prior = self.check()['possible']
        self.data['alternatives'].reverse()
        self.assertEqual(prior, self.check()['possible'])


if __name__ == '__main__':
    unittest.main()
