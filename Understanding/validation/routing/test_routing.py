import unittest
import verify
from routing import worlds, run_plan, validate


class Routing(unittest.TestCase):
    def setUp(self):
        self.data = verify.inputs()
        self.cases = verify.load('cases.json')

    def plan(self, option='fallback', name='harmful', **changes):
        case = dict(self.cases[name], **changes)
        world = next(worlds(case))[1]
        return run_plan(world, option, *self.data)

    def test_exact_boundary(self):
        plan = self.plan(name='benign')
        self.assertEqual(plan['outcomes']['mobile']['recovery_minutes'], 180)
        self.assertEqual(plan['outcomes']['branch']['late_minutes'], 0)

    def test_displaced_loss(self):
        first, second = self.plan()['outcomes'], self.plan('repair')['outcomes']
        self.assertEqual(first['branch']['late_minutes'], 1)
        self.assertEqual(second['branch']['late_minutes'], 0)
        self.assertEqual(second['mobile']['late_minutes'], 300)
        self.assertEqual(second['mobile']['recovery_minutes'], 480)

    def test_no_recovery(self):
        mobile = self.plan(name='no recovery')['outcomes']['mobile']
        for key in ('arrival', 'late_minutes', 'recovery_minutes'):
            self.assertIsNone(mobile[key])

    def test_no_unnecessary_retry(self):
        for option in ('fallback', 'repair', 'none'):
            self.assertEqual(self.plan(option, 'normal')['decisions'], {})

    def test_denied_backup(self):
        decisions = self.plan(authorized=False)['decisions']
        self.assertFalse(decisions['fallback']['dispatch'])
        self.assertTrue(decisions['repair']['dispatch'])

    def test_wait_for_return(self):
        record = self.plan('repair', repair=900)
        self.assertEqual(record['trace']['events'][-1]['start'], 931)

    def test_overlap(self):
        trace = self.plan()['trace']
        trace['events'][-1]['start'] -= 1
        with self.assertRaisesRegex(ValueError, 'over capacity'):
            validate(self.data[2], trace, self.data[1])

    def test_false_success(self):
        trace = self.plan()['trace']
        trace['events'][-1]['after'] = 'served'
        with self.assertRaisesRegex(ValueError, 'postcondition'):
            validate(self.data[2], trace, self.data[1])

    def test_bad_permission(self):
        with self.assertRaisesRegex(ValueError, 'permission'):
            self.plan(authorized=1)

    def test_bad_option(self):
        with self.assertRaisesRegex(ValueError, 'option'):
            self.plan('other')

    def test_bad_duration(self):
        with self.assertRaisesRegex(ValueError, 'duration'):
            self.plan(branch_minutes=0)

    def test_day_limit(self):
        self.assertEqual(self.plan('repair', repair=1410)['outcomes']['mobile']['arrival'], 1440)
        with self.assertRaisesRegex(ValueError, 'repair minute'):
            self.plan('repair', repair=1411)

    def test_combined_unknowns(self):
        case = dict(self.cases['uncertain travel'], authorized=None)
        self.assertEqual(len(dict(worlds(case))), 4)

    def test_all_ledgers(self):
        actual, traces = verify.run()
        self.assertEqual(len(actual), 6)
        for case in traces.values():
            for options in case.values():
                for plan in options.values():
                    events = plan['trace']['events']
                    rows = plan['ledger']
                    self.assertEqual(len(rows), len(events))
                    occupied = {}
                    for event, row in zip(events, rows):
                        resource = 'desk' if event['operation'] == 'prepare' else 'courier'
                        self.assertEqual(row, dict(resource=resource, units=1, call=event['id'],
                                                   start=event['start'], end=event['end']))
                        for minute in range(row['start'], row['end']):
                            key = resource, minute
                            occupied[key] = occupied.get(key, 0) + row['units']
                            self.assertLessEqual(occupied[key], 2 if resource == 'desk' else 1)


if __name__ == '__main__':
    unittest.main()
