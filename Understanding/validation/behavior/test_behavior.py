"""Controls use fresh copies of the public plans on each run."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import predict
import verify

ROOT = Path(__file__).resolve().parent
if not (ROOT / 'inputs.json').exists():
    ROOT = ROOT.parents[2] / 'site/ArchitectureRepository/evidence/wbs-2.3'


class Behavior(unittest.TestCase):
    def setUp(self):
        data = json.loads((ROOT / 'inputs.json').read_bytes())
        self.schema, self.plans = data['schema'], data['plans']
        self.plan = self.plans['F-renamed']

    def run_plan(self):
        return predict.predict(self.schema, self.plan)

    def test_changed_cutoff(self):
        self.schema['operations']['van-delivery']['return'][0]['through'] = 719
        self.plan['contract']['schema'] = predict.fingerprint(self.schema)
        self.assertEqual(self.run_plan()['unmet'], {'mobile': 'served'})

    def test_order_and_opaque_id(self):
        before = self.run_plan()
        self.plan['modules']['branch_only'].reverse()
        data = {'schema': self.schema, 'plans': {'x': self.plan}}
        self.assertEqual(predict.evaluate(data), {'x': before})

    def test_injected_answer(self):
        self.plan['modules']['branch_only'][0]['after'] = 'served'
        with self.assertRaisesRegex(ValueError, 'call fields'):
            self.run_plan()

    def test_stale_handoff(self):
        self.plan['contract']['links'][-1]['producer'] = 'cancel/a'
        with self.assertRaisesRegex(ValueError, 'wrong producer'):
            self.run_plan()

    def test_wrong_outcome(self):
        self.plan['contract']['links'][-1]['outcome'] = 'return'
        with self.assertRaisesRegex(ValueError, 'wrong outcome'):
            self.run_plan()

    def test_courier_overlap(self):
        branch = self.plan['modules']['mobile_only'][0]
        branch['start'] = 720
        self.assertEqual(self.run_plan()['unmet'], {})
        branch['start'] -= 1
        with self.assertRaisesRegex(ValueError, 'capacity'):
            self.run_plan()

    def test_exception(self):
        self.plan['modules']['branch_only'][0]['exception'] = 'other'
        with self.assertRaisesRegex(ValueError, 'unknown exception'):
            self.run_plan()

    def test_missing_plan(self):
        with self.assertRaisesRegex(ValueError, 'case set'):
            verify.score({}, *verify.references(ROOT))

    def test_right_final_wrong_history(self):
        expected, flows = verify.references(ROOT)
        modified = deepcopy(self.run_plan())
        modified['events'][2]['outcome'] = 'return'
        self.assertEqual(verify.compare(modified, expected['F'], flows['F-renamed']),
                         ['answer key', 'execution', 'events'])

    def test_invented_transition(self):
        expected, flows = verify.references(ROOT)
        modified = self.run_plan()
        modified['events'].append(modified['events'][-1])
        self.assertIn('events', verify.compare(modified, expected['F'], flows['F-renamed']))

    def test_modified_prediction(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / 'predict.py').write_bytes((verify.ROOT / 'predict.py').read_bytes())
            (out / 'inputs.json').write_bytes((ROOT / 'inputs.json').read_bytes())
            verify.freeze(out, out)
            (out / 'predictions.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'predictions.json changed'):
                verify.assess(out, out)


if __name__ == '__main__':
    unittest.main()
