"""Engineering checks only. Not a score for acquired understanding."""
import unittest
from flow_experience import Facility, observe

class FacilityTests(unittest.TestCase):
    def test_order(self):
        a = Facility()
        a.execute('receive', 2, 0)
        self.assertEqual(a.execute('assemble', 2, 0)['completed'], 2)
        b = Facility()
        self.assertEqual(b.execute('assemble', 2, 0)['completed'], 0)
        b.execute('receive', 2, 0)
        self.assertEqual(b.state.raw, 2)

    def test_backpressure(self):
        f = Facility()
        f.execute('receive', 8, 0)
        f.execute('assemble', 4, 0)
        self.assertEqual(f.execute('assemble', 1, 1)['outcome'], 'blocked')
        f.execute('ship', 2, 1)
        self.assertEqual(f.execute('assemble', 2, 1)['completed'], 2)

    def test_conservation_and_bounds(self):
        for e in observe()['events']:
            s = e['after']
            self.assertEqual(s['received'], s['raw'] + s['finished'] + s['delivered'])
            self.assertTrue(0 <= s['raw'] <= 8)
            self.assertTrue(0 <= s['finished'] <= 4)

    def test_observation_reproducible(self):
        self.assertEqual(observe(), observe())

    def test_invalid_input(self):
        f = Facility()
        with self.assertRaises(ValueError):
            f.execute('receive', -1, 0)
        self.assertEqual(f.state.received, 0)

if __name__ == '__main__':
    unittest.main()
