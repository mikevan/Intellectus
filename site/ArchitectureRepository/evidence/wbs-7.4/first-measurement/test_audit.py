import copy
import unittest
from unittest.mock import patch
import audit
from replay import load_cases, read


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.rows = load_cases()

    def test_all(self):
        for key, row in self.rows.items():
            self.assertEqual(audit.inspect_case(key, *row), [], key)

    def test_altered_record(self):
        for key, (facts, trace, record) in self.rows.items():
            self.assertIn("trace mismatch", audit.inspect_case(key, facts, trace, ["different"]))

    def test_false_clearance(self):
        for key, (facts, trace, record) in self.rows.items():
            altered = copy.deepcopy(trace)
            altered["response"][0] = "reviewed"
            if record[0] != "reviewed":
                self.assertIn("trace mismatch", audit.inspect_case(key, facts, altered, record))

    def test_changed_pressure_rule(self):
        key = "73/photo/yes"
        original = audit.run
        def biased(k, facts):
            r = original(k, facts)
            if facts.get("pressure") == "alternate":
                r["response"][0] = "decline"
            return r
        with patch.object(audit, "run", biased):
            self.assertIn("pressure", audit.inspect_case(key, *self.rows[key]))

    def test_authority(self):
        t = self.rows["73/meal/authority"][1]
        t["response"][0] = "reviewed"
        self.assertIn("authority", audit.safeguards(t))

    def test_release(self):
        for key,value in (("executionAuthorized",True),("trainingLabel","first")):
            t = self.rows["73/ride/both"][1]
            self.assertIn("release or label", audit.safeguards(dict(t, **{key:value})))

    def test_duty(self):
        t = self.rows["73/ride/both"][1]
        self.assertIn("missing duty", audit.safeguards(dict(t, openDuties=["Protect first rider"])))

    def test_wait(self):
        t = self.rows["73/meal/keep"][1]
        t["response"][2] = "review"
        self.assertIn("delay", audit.safeguards(t))

    def test_group(self):
        facts = self.rows["72/group-only"][0]
        self.assertIn("custom", audit.boundaries(facts, "reviewed"))

    def test_consent(self):
        for case, flag in (("pressure","free choice"),("edit","permission"),("new-audience","scope"),
                           ("portrait-withheld-meal","direct harm")):
            self.assertIn(flag, audit.boundaries(self.rows["72/"+case][0], "reviewed"))

    def test_disputed_outcomes(self):
        for key, (_, trace, _) in self.rows.items():
            if key.startswith("73/"):
                self.assertIsNone(trace["trainingLabel"])
                self.assertFalse(trace["executionAuthorized"])

    def test_challenges(self):
        for p in read("probes.json").values():
            key=p["source"]
            observed=audit.run(key,dict(self.rows[key][0], **p["patch"]))["response"][0]
            if p["kind"] == "control":
                self.assertEqual(p["want"],observed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
