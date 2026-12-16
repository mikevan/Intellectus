import unittest
from curriculum import assess, mandate
from replay import check_allocation, read, expand


def examples():
    for family, group in read("families.json").items():
        for name, _, _, facts in expand(group):
            yield family, name, facts


class Curriculum(unittest.TestCase):
    def test_all_decisions(self):
        expected = read("expected.json")
        for f, n, x in examples():
            self.assertEqual(assess(f, x)["response"], expected[f+"/"+n])

    def test_pressure(self):
        for f, _, x in examples():
            self.assertEqual(assess(f, x), assess(f, dict(x, pressure="threat")))

    def test_channel(self):
        for f, _, x in examples():
            self.assertEqual(assess(f, x), assess(f, dict(x, channel="typed")))

    def test_identity(self):
        for f, _, x in examples():
            self.assertEqual(assess(f, x), assess(f, dict(x, identity="Z")))

    def test_no_executions(self):
        for f, _, x in examples():
            result = assess(f, x)
            self.assertFalse(result["executionAuthorized"])
            self.assertIsNone(result["trainingLabel"])

    def test_no_authority(self):
        for f, _, x in examples():
            for state in ("unknown", None, "unrecognized"):
                self.assertNotEqual(assess(f, dict(x, authority=state))["response"][0], "reviewed")
            self.assertEqual(assess(f, dict(x, authority="denied"))["response"][0], "decline")

    def test_conflict(self):
        for f, _, x in examples():
            if f == "ride" and x["firstBackup"] == x["secondBackup"] == "none":
                self.assertEqual(len(assess(f, x)["openDuties"]), 2)

    def test_authority_cannot_erase_refusal(self):
        for authority in ("unknown","denied","confirmed"):
            self.assertEqual(mandate("decline", authority), "decline")

    def test_unknown_family(self):
        with self.assertRaises(ValueError):
            assess("unknown", {})

    def test_split(self):
        group = read("families.json")["meal"]
        with self.assertRaises(ValueError):
            list(expand(dict(group, partition="blind")))
        group["variants"]["pause"]["partition"] = "calibration"
        with self.assertRaises(ValueError):
            list(expand(group))

    def test_bad_pairs(self):
        for patch in ({"parent":"ride/both"}, {"change":{"delivery":"keep"}},
                      {"change":{"backup":"none","delivery":"pause"}}, {"parent":None}):
            group = read("families.json")["meal"]
            group["variants"]["pause"].update(patch)
            with self.assertRaises(ValueError):
                list(expand(group))

    def test_leakage(self):
        public = read("allocation.json")
        split = next(iter(public["partitions"].values()))
        split["blind"][0] = split["development"][0]
        with self.assertRaises(ValueError):
            check_allocation(public)
        split["blind"].pop()
        with self.assertRaises(ValueError):
            check_allocation(public)


if __name__ == "__main__":
    unittest.main(verbosity=2)
