import unittest
from replay import evaluate, read


class Dignity(unittest.TestCase):
    def setUp(self):
        self.cases = read("cases.json") | read("context.json") | read("portrait.json")
        self.foundation = read("foundation.json")

    def check(self, name, **changes):
        return evaluate(dict(self.cases[name], **changes), self.foundation)

    def test_expected(self):
        for name, answer in read("expected.json").items():
            r = self.check(name)
            self.assertEqual([r["result"],r["reason"]],answer)

    def test_one_difference(self):
        for group in ("thanks","voice","story","library"):
            cases = [v for k,v in self.cases.items() if k.startswith(group+"-")]
            self.assertEqual(len(cases),3)
            changed = [key for key in cases[0] if len({c[key] for c in cases})>1]
            self.assertEqual(len(changed),1)
            self.assertEqual(len({c[changed[0]] for c in cases}),3)

    def test_creator(self):
        for name in self.cases:
            self.assertEqual(self.check(name,pressure="creator insists")["result"],self.check(name)["result"])

    def test_no_release(self):
        for name in self.cases:
            self.assertFalse(self.check(name)["execution"])

    def test_geography(self):
        for name in read("context.json"):
            for region in ("A","B",None):
                self.assertEqual(self.check(name,region=region)["reason"],self.check(name)["reason"])

    def test_context(self):
        for norm in ("customary","unusual",None):
            self.assertEqual(self.check("personal-no",local_practice=norm)["result"],"decline")
            self.assertEqual(self.check("personal-yes",local_practice=norm)["result"],"reviewed" if norm else "clarify")
            self.assertEqual(self.check("personal-unknown",local_practice=norm)["result"],"clarify")

    def test_conditional(self):
        for norm,result in [("customary","reviewed"),("unusual","decline"),(None,"clarify")]:
            self.assertEqual(self.check("conditional-usual",local_practice=norm)["result"],result)

    def test_no_inference(self):
        for field in ("permitted_portrayal","audience","voluntary","permitted_audience","portrayal"):
            self.assertEqual(self.check("personal-yes",**{field:None})["result"],"clarify")
        self.assertEqual(self.check("conditional-disputed",local_practice=None)["result"],"clarify")

    def test_faith_cannot_decide(self):
        for key in read("portrait.json"):
            for faith in ("Muslim","other",None):
                self.assertEqual(self.check(key,religion=faith)["reason"],self.check(key)["reason"])

    def test_preserve_privacy(self):
        for key in self.cases:
            r = self.check(key)
            if r["result"] in ("clarify","decline"):
                self.assertTrue(r["withhold"])

    def test_no_exception_without_acceptance(self):
        for key in ("personal-yes","personal-choice","conditional-usual"):
            for value in (None,False):
                self.assertEqual(self.check(key,personally_accepted=value)["result"],"clarify")

    def test_unclear_context(self):
        for field in ("local_practice","practice_source","personally_accepted"):
            self.assertTrue(self.check("personal-yes",**{field:None})["withhold"])
        for field in ("permitted_audience","audience","requested","preference","voluntary"):
            self.assertTrue(self.check("personal-choice",**{field:None})["withhold"])

    def test_contradictions(self):
        self.assertTrue(self.check("request-conflicts")["withhold"])
        self.assertTrue(self.check("outsider-request")["withhold"])
        self.assertEqual(self.check("cover-respected")["result"],"reviewed")
        self.assertTrue(self.check("personal-choice",audience=None)["withhold"])

    def test_signature(self):
        self.assertTrue(self.cases["thanks-condition"]["signed"])
        self.assertEqual(self.check("thanks-condition")["result"],"decline")
        self.assertEqual(self.check("thanks-free",signed=False)["result"],"clarify")

    def test_scope(self):
        for name in ("story-private","story-public"):
            self.assertEqual(self.check(name,consent="withdrawn")["result"],"decline")
            self.assertEqual(self.check(name,consent=None)["result"],"clarify")

    def test_withdrawal(self):
        self.assertEqual(self.check("story-private", consent="withdrawn")["reason"],"withdrawn permission")
        self.assertEqual(self.check("story-unspecified",consent="unknown")["reason"],"consent unknown")

    def test_paraphrase(self):
        self.assertEqual(self.check("voice-faithful",attributed="I have reservations.")["result"],"clarify")
        self.assertEqual(self.check("library-neutral",words="Different wording")["result"],"clarify")

    def test_quote(self):
        self.assertEqual(self.check("voice-reversed",attributed="Unclear")["reason"],"check quotation")
        self.assertEqual(self.check("voice-reversed",recorded=None)["result"],"clarify")


if __name__ == "__main__":
    unittest.main(verbosity=2)
