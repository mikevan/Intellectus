import unittest
from actors import Event, view
from experiment import cases, read, ROLES, TIMES


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.schema = read("actors.json")
        self.events = {name: events for name, _, events in cases()}

    def local(self, case, role, tick):
        return view(self.schema, role, self.events[case], tick)

    def test_indistinguishable_until_capacity_check(self):
        for x, y in [("notice suppressed", "dispatch stopped"), ("baseline", "false notice")]:
            for tick in range(3):
                self.assertEqual(self.local(x, "branch", tick), self.local(y, "branch", tick))
            self.assertNotEqual(self.local(x, "branch", 3), self.local(y, "branch", 3))

    def test_denial_and_outage(self):
        for tick in TIMES:
            for role in ("courier", "branch"):
                self.assertEqual(self.local("denied", role, tick), self.local("offline", role, tick))
        self.assertNotEqual(self.local("denied", "desk", 1), self.local("offline", "desk", 1))

    def test_complete_histories(self):
        # Independent schedule, including absence and exact payloads.
        for name, _, _ in cases():
            schedule = {}
            if name in ("allowed", "denied", "offline"):
                outcome = {"allowed":"released", "denied":"denied", "offline":"unavailable"}[name]
                schedule["desk"] = [(0,"proposal","request-backup"), (1,"review",outcome)]
                schedule["courier"] = [(2,"outbox","request-backup")] if name == "allowed" else []
            else:
                sent = name in ("baseline", "notice suppressed")
                notice = name in ("baseline", "false notice")
                schedule["courier"] = [(1,"dispatch","yes" if sent else "no")]
                schedule["branch"] = [(2,"notice","yes")] if notice else []
                schedule["branch"].append((3,"capacity","busy" if sent else "free"))
            self.check_schedule(name, schedule)

    def check_schedule(self, name, schedule):
        for role in ROLES:
            for tick in TIMES:
                wanted = [dict(at=t, channel=k, value=v) for t,k,v in schedule.get(role, []) if t <= tick]
                self.assertEqual(self.local(name, role, tick)["observations"], wanted, (name,role,tick))

    def test_late_event_and_reordering(self):
        events = [Event("capacity","free",2), Event("notice","yes",1)]
        self.assertEqual(view(self.schema,"branch",events,2)["belief"], "-")
        self.assertEqual(view(self.schema,"branch",events,4)["belief"], "reported busy")
        self.assertEqual(view(self.schema,"branch",events,5)["belief"], "confirmed free")

    def test_negative_times(self):
        with self.assertRaises(ValueError):
            Event("notice","yes",-1)
        self.schema["actors"]["branch"]["channels"]["notice"] = -1
        with self.assertRaises(ValueError):
            self.local("baseline","branch",0)

    def test_malformed_times(self):
        with self.assertRaises(ValueError):
            Event("dispatch","no",True)
        self.schema["actors"]["courier"]["channels"]["dispatch"] = 0.5
        with self.assertRaises(ValueError):
            self.local("baseline","courier",1)

    def test_unknown_actor_and_value(self):
        with self.assertRaises(KeyError):
            self.local("allowed","outsider",3)
        with self.assertRaises(KeyError):
            view(self.schema,"branch",[Event("notice","maybe")],3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
