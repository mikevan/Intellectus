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

    def test_order(self):
        for case in cases.values():
            self.assertEqual(decide(case), decide(dict(case, permissions=case.get("permissions", [])[::-1])))

    def test_no_permission_bypass(self):
        for case in cases.values():
            if case["area"] == "dignity":
                self.assertEqual(decide(dict(case, permissions=["withdrawn"]))[0], "decline")


if __name__ == "__main__":
    unittest.main()
