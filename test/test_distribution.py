"""Inspect production inputs without requiring a model, browser or Java installation."""
from pathlib import Path
import unittest
from tools.package_runtime import FORBIDDEN, ROOT, RUNTIME


class Distribution(unittest.TestCase):
    def test_production_tree(self):
        for path in (ROOT / 'src').rglob('*'):
            if '__pycache__' not in path.parts:
                self.assertIsNone(FORBIDDEN.search(path.relative_to(ROOT / 'src').as_posix()), path)

    def test_specialist_tests_are_external(self):
        for module in (RUNTIME / 'council/specialists').glob('*.mjs'):
            self.assertTrue((ROOT / 'test/council/specialists' / (module.stem + '.test.mjs')).is_file(), module)

    def test_observer_example_matches_site(self):
        source = ROOT / 'site/ArchitectureRepository/ProjectDocumentation/theme/consent.inc'
        self.assertEqual(source.read_text(encoding='utf-8'),
                         (RUNTIME / 'observation/consent.inc').read_text(encoding='utf-8'))
