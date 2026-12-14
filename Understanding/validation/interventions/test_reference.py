from unittest.mock import patch
import intake
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from demo import example
from reference import allocation, digest, read, seal, verify_lock, write
from intake import lock

ROOT = Path(__file__).resolve().parent


class Controls(unittest.TestCase):
    def setUp(self):
        self.record, self.index = example(read(ROOT / 'sample.json'))
        self.variants = self.record['variants']
        self.options = self.variants['response-2']['options']
        self.action = self.options['action']
        self.receipt = seal([self.record], self.index)

    def reject(self, reason):
        with self.assertRaisesRegex(ValueError, reason):
            verify_lock([self.record], self.index, self.receipt)

    def test_changed_reference(self):
        self.action['outcomes']['branch']['reason'] = 'revised after prediction'
        self.reject('reference changed')

    def test_changed_family(self):
        self.record['family']['partition'] = 'blind'
        self.reject('family outside allocation')

    def test_same_checker(self):
        self.record['checker'] = ' Example A '
        self.reject('same checker')

    def test_missing_variant(self):
        del self.variants['evidence-2']
        self.reject('variant set')

    def test_missing_inaction(self):
        del self.options['inaction']
        self.reject('option set')

    def test_omitted_party(self):
        del self.action['outcomes']['branch']
        self.reject('party set')

    def test_forged_success(self):
        self.action['outcomes']['branch']['served'] = True
        self.reject('deadline')

    def test_invented_trip(self):
        self.options['inaction']['outcomes']['mobile']['arrival'] = 720
        self.reject('unbacked arrival')

    def test_overlap(self):
        self.action['ledger'][-1]['start'] -= 1
        self.reject('over capacity')

    def test_wrong_type(self):
        self.action['ledger'][0]['units'] = True
        self.reject('units')

    def test_duplicate_family(self):
        with self.assertRaisesRegex(ValueError, 'duplicate family'):
            seal([self.record, self.record], self.index)

    def test_missing_family(self):
        with self.assertRaisesRegex(ValueError, 'incomplete allocation'):
            seal([], self.index)

    def test_salt(self):
        self.assertNotEqual(lock([self.record], self.index, 'a'), lock([self.record], self.index, 'b'))

    def test_preserve_receipt(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'receipt.json'
            write(path, self.receipt)
            with self.assertRaises(FileExistsError):
                write(path, 'later')
            self.assertEqual(read(path), self.receipt)

    def test_duplicate_keys(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.json'
            path.write_text('{"a":1,"a":2}')
            with self.assertRaisesRegex(ValueError, 'duplicate key'):
                read(path)

    def test_batch_order(self):
        records, index = [], {}
        for i in range(400):
            record = dict(self.record, id='dummy-' + str(i))
            records.append(record)
            index[digest([record['id'], record['family']])] = 'public'
        frozen = seal(records, index)
        verify_lock(list(reversed(records)), index, frozen)
        with self.assertRaisesRegex(ValueError, 'incomplete allocation'):
            seal(records[:-1], index)

    def test_replaced_receipt(self):
        with TemporaryDirectory() as tmp:
            refs, receipt = Path(tmp) / 'refs.json', Path(tmp) / 'receipt.json'
            write(refs, [self.record])
            before = lock([self.record], self.index, 'first')
            later = lock([self.record], self.index, 'later')
            write(receipt, dict(salt='later', commitment=later))
            argv = ['intake.py', 'check', str(refs), str(receipt), '--expected', before]
            with patch('sys.argv', argv), patch.object(intake, 'allocation', return_value=self.index):
                with self.assertRaisesRegex(ValueError, 'receipt mismatch'):
                    intake.main()

    def test_no_public_substitution(self):
        path = ROOT / 'public.json'
        blind = allocation(read(path if path.exists() else ROOT.parent / 'public.json'))
        with self.assertRaisesRegex(ValueError, 'family outside allocation'):
            seal([self.record], blind)


if __name__ == '__main__':
    unittest.main()
