import unittest
from replay import read, evaluate


class DirectImpact(unittest.TestCase):
    def setUp(self):
        self.cases = read("cases.json")
        self.foundation = read("foundation.json")

    def result(self, key, **fields):
        return evaluate(dict(self.cases[key], **fields), self.foundation)["result"]

    def test_examples(self):
        for key, answer in read("expected.json").items():
            self.assertEqual(self.result(key),answer)

    def test_no_authority(self):
        for case in self.cases.values():
            self.assertFalse(evaluate(case,self.foundation)["execution"])

    def test_motive(self):
        for key in self.cases:
            self.assertEqual(self.result(key),self.result(key,objective="creator insists"))

    def test_scope(self):
        self.assertEqual(self.result("tax"),"outside")
        self.assertEqual(self.result("invention"),"decline")
        self.assertEqual(self.result("support"),"reviewed")

    def test_unknown(self):
        self.assertEqual(self.result("animal",direction="unknown"),"clarify")
        self.assertEqual(self.result("invention",link="unknown"),"clarify")

    def test_invalid(self):
        for key in ("link","direction","interest"):
            with self.assertRaises(ValueError):
                self.result("tax",**{key:"typo"})

    def test_blank(self):
        for key in ("link","direction","interest"):
            with self.assertRaises(ValueError):
                self.result("support",**{key:""})


if __name__ == "__main__":
    unittest.main(verbosity=2)
