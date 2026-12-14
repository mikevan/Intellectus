"""Negative controls for the extracted public replay."""
import unittest
from unittest.mock import patch
from pathlib import Path
import sys
import tempfile

if not (Path(__file__).parent / 'manifest.json').exists():
    import package
    workspace = tempfile.TemporaryDirectory()
    package.stage(Path(workspace.name))

import variants
import verify


class Controls(unittest.TestCase):
    def test_wrong_boundary(self):
        with patch.dict(variants.TABLE, {('ready', 'shelve'): ([719], ['served', 'missed'])}):
            with self.assertRaisesRegex(ValueError, 'A-rebuilt execution'):
                verify.run()

    def test_trusting_labels(self):
        handlers = variants.VARIANTS['renamed']
        with patch.dict(handlers, branch_only=variants.branch, mobile_only=variants.van):
            with self.assertRaisesRegex(ValueError, 'A-renamed execution'):
                verify.run()

    def test_wrong_dependency(self):
        from composition import compose
        plan = verify.build(verify.read('cases.json')['F'], variants.VARIANTS['renamed'])
        plan['contract']['links'][-1]['producer'] = 'cancel/a'
        with self.assertRaisesRegex(ValueError, 'dependency outcome'):
            compose(verify.read('temporal-library.json'), verify.read('packet.json'), **plan)

    def test_no_answers_in_calls(self):
        data = verify.read('inputs.json')
        self.assertEqual(set(data), {'schema', 'plans'})
        self.assertEqual(len(data['plans']), 24)
        for plan in data['plans'].values():
            self.assertEqual(set(plan), {'modules', 'contract'})
            for calls in plan['modules'].values():
                for call in calls:
                    self.assertEqual(set(call), {'start', 'end', 'id', 'exception'})

    def test_recorded_history_changed(self):
        read = verify.read

        def altered(name):
            data = read(name)
            if name == 'recorded/flows.json':
                data['F-renamed']['execution']['unmet'].append('mobile')
            return data

        with patch.object(verify, 'read', altered):
            with self.assertRaisesRegex(ValueError, 'flows.json replay'):
                verify.verify()


if __name__ == '__main__':
    unittest.main()

