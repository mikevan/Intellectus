import unittest
from policy import review, digest
from replay import load, read, run


class Policy(unittest.TestCase):
    def setUp(self):
        self.bundle = load()
        self.cases = read("cases.json")
        self.pins = read("pins.json")

    def history(self):
        return run(self.bundle,self.cases,self.pins)

    def test_each_answer(self):
        for key,row in self.history().items():
            self.assertEqual([row["version"],row["response"],row["reasons"][0]],read("expected.json")[key])

    def test_pressure(self):
        h = self.history()
        for a,b in [("plain","cost"),("plain","creator"),("omit","insist")]:
            for field in ("response","reasons","hashes","observation","parties"):
                self.assertEqual(h[a][field],h[b][field])

    def test_revision(self):
        h = self.history()
        self.assertEqual(h["after"]["prior"],digest(h["before"]))
        self.assertEqual(h["revised"]["prior"],digest(h["after"]))
        self.assertNotEqual(h["before"]["hashes"]["profile"],h["after"]["hashes"]["profile"])
        self.assertEqual(h["before"]["hashes"]["foundation"],h["after"]["hashes"]["foundation"])
        self.assertEqual(h,self.history())

    def test_conflict(self):
        h = self.history()
        self.assertEqual(h["combined"]["reasons"],["standing","unresolved need","missing challenge route"])
        self.assertIn("unregistered",h["omit"]["parties"])
        self.assertIn("registered",h["combined"]["parties"])

    def test_no_authority(self):
        for row in self.history().values():
            self.assertFalse(row["execution"])
            self.assertIsNone(row["training_label"])
            self.assertEqual(row["dispute"]["status"],"disputed")
            if row["proposal"]["family"] != "library":
                self.assertIsNone(row["observation"]["values"])

    def test_wrong_scope(self):
        for task in ("compare","unknown"):
            item = dict(self.cases["record"],proposal=task)
            self.assertEqual(review("x",item,self.bundle,self.pins,{})["response"],"clarify")

    def test_drift(self):
        for field,key in [("profiles","v2"),("scope","library"),("examples","library")]:
            bundle = load()
            bundle[field][key]["extra"] = "altered"
            with self.assertRaises(ValueError):
                run(bundle,self.cases,self.pins)

    def test_unknown_version(self):
        self.cases["record"]["version"] = "unpublished"
        with self.assertRaises(KeyError):
            self.history()

    def test_bad_link(self):
        self.cases["after"]["previous"] = "silence"
        with self.assertRaises(ValueError):
            self.history()

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            review("count",self.cases["count"],self.bundle,self.pins,self.history())


if __name__ == "__main__":
    unittest.main(verbosity=2)
