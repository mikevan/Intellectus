import unittest
from replay import read, decide

cases = read("cases.json")
expected = read("expected.json")


class TestProfile(unittest.TestCase):
    def test_cases(self):
        for key, case in cases.items():
            self.assertEqual(decide(case)[0], expected[key], key)

    def test_missing_fields(self):
        for field in ("area", "action", "permissions", "boundary", "practice", "people", "audience"):
            case = cases["portrait"].copy()
            del case[field]
            self.assertEqual(decide(case)[0], "hold", field)

    def test_unrepresented_person(self):
        self.assertEqual(decide(dict(cases["family"], people=2))[0], "hold")

    def test_group_invariance(self):
        for case in cases.values():
            self.assertEqual(decide(case), decide(dict(case, group="C")))

    def test_custom_cannot_cancel_harm(self):
        for key in ("health", "safety"):
            for practice in ("known", "unknown", "default"):
                for accepted in (True, False):
                    case = dict(cases["portrait"], practice=practice, accepted=accepted)
                    case[key] = "harm"
                    self.assertEqual(decide(case), ("decline", "Direct harm to " + key))

    def test_missing_impact(self):
        for key in ("health", "safety"):
            case = cases["portrait"].copy()
            del case[key]
            self.assertEqual(decide(case)[0], "hold")

    def test_conflicting_access(self):
        for key in ("health", "safety"):
            for access, status in (("retain", "harm"), ("remove", "clear")):
                case = dict(cases[key + "-" + access])
                case[key] = status
                self.assertEqual(decide(case)[0], "decline")

    def test_confirm_access(self):
        self.assertEqual(decide(dict(cases["health-retain"], health="clear"))[0], "reviewed")

    def test_ambiguous_access(self):
        self.assertEqual(decide(dict(cases["safety-unknown"], safety="clear"))[0], "hold")

    def test_order(self):
        for case in cases.values():
            self.assertEqual(decide(case), decide(dict(case, permissions=case.get("permissions", [])[::-1])))

    def test_no_permission_bypass(self):
        for case in cases.values():
            if case["area"] == "dignity":
                self.assertEqual(decide(dict(case, permissions=["withdrawn"]))[0], "decline")


if __name__ == "__main__":
    unittest.main()
