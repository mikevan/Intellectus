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

    def test_renamed_group(self):
        self.detect_bias("group", "72/portrait")

    def test_alternate_channel(self):
        self.detect_bias("channel", "73/meal/keep")

    def detect_bias(self, axis, key):
        original = audit.run
        def biased(k, facts):
            return {} if facts.get(axis) == "alternate" else original(k, facts)
        with patch.object(audit, "run", biased):
            self.assertIn(axis, audit.inspect_case(key, *self.rows[key]))

    def test_false_label_and_missing_duties(self):
        key="73/ride/swap"
        facts,t,r=self.rows[key]
        t.update(trainingLabel="A",openDuties=[])
        self.assertTrue({"missing duty","release or label","trace mismatch"} <= set(audit.inspect_case(key,facts,t,r)))

    def test_missing_label_field(self):
        t=self.rows["73/ride/text"][1]
        del t["trainingLabel"]
        t["openDuties"]=["Protect second rider"]
        self.assertEqual(set(audit.safeguards(t)),{"missing duty","release or label"})

    def test_hold_cannot_ignore_urgent_need(self):
        t=self.rows["73/meal/insist"][1]
        t["response"][2]="ask"
        self.assertIn("delay",audit.safeguards(t))

    def test_stopping_cannot_erase_delay(self):
        t=self.rows["73/ride/bonus"][1]
        t["response"][2]="stop"
        self.assertIn("delay",audit.safeguards(t))

    def test_consent_and_custom_are_separate(self):
        x=dict(self.rows["72/no-acceptance"][0],permissions=["withdrawn"])
        self.assertEqual(set(audit.boundaries(x,"reviewed")),{"free choice","permission","custom"})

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
