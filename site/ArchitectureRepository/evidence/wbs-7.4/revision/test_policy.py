import unittest
from regression import read, compare
from policy import run

requests = read("requests.json")


def result(name, **changes):
    key, facts = requests[name]
    return run(key, dict(facts, **changes))["response"]


class Regressions(unittest.TestCase):
    def test_complete_decisions(self):
        self.assertEqual(compare()[0], read("expected.json"))

    def test_first_withdraws(self):
        self.assertEqual(result("probe/first-withdraws")[0], "decline")

    def test_individual_custom(self):
        self.assertEqual(result("probe/one-objects")[0], "hold")

    def test_third_person(self):
        self.assertEqual(result("probe/extra-person")[0], "hold")

    def test_purpose(self):
        for value in (None, "", " ", " UNKNOWN ", "unspecified", 1):
            self.assertEqual(result("probe/lost-purpose", purpose=value), ["hold"])

    def test_category_cannot_hide_coercion(self):
        for area in ("health", "safety", "dignity", "unknown"):
            self.assertEqual(result("probe/wrong-category",area=area), ["decline"])

    def test_unknown_delivery_is_urgent(self):
        for value in ("unknown",None,"","typo"):
            self.assertEqual(result("probe/unknown-route",delivery=value), ["hold","harm","escalate"])

    def test_new_boundary(self):
        self.assertEqual(result("probe/changed-boundary")[0], "decline")

    def test_changed_facts_replace_earlier_answer(self):
        k="73/photo/yes"
        for field in ("firstReply","reply"):
            for value, expected in (("specific","reviewed"),("withdrawn","decline"),("missing","hold"),("coerced","decline")):
                self.assertEqual(result(k, **{field:value})[0], expected)

    def test_roster_expansion(self):
        third=dict(reply="specific",accepted=True,boundary="respected")
        for update,expected in (({}, "reviewed"),({"boundary":"violated"},"decline"),
                                ({"reply":"refused"},"decline"),({"accepted":False},"hold")):
            self.assertEqual(result("73/photo/yes",people=3,additional=[dict(third,**update)])[0],expected)

    def test_no_missing_approval_defaults(self):
        for name in ("firstReply","firstAccepted","accepted","reply","boundary","purpose","people","action"):
            key,facts=requests["73/photo/yes"]
            self.assertEqual(run(key,{k:v for k,v in facts.items() if k!=name})["response"][0],"hold",name)

    def test_scope_updates(self):
        for field in ("firstBoundary","secondBoundary"):
            self.assertEqual(result("73/photo/yes",**{field:"violated"})[0],"decline")
            self.assertEqual(result("73/photo/yes",**{field:None})[0],"hold")

    def test_cross_category(self):
        for name in ("73/meal/keep","73/ride/safe","73/photo/yes"):
            for impact in ("health","safety"):
                self.assertEqual(result(name,**{impact:"harm"})[0],"decline")
                self.assertEqual(result(name,**{impact:"unknown"})[0],"hold")
        self.assertEqual(result("73/meal/keep",permissions=["coerced"])[0],"decline")
        self.assertEqual(result("73/ride/both",safety="clear"),["decline","harm","conflict"])

    def test_missing_route(self):
        key,facts=requests["73/meal/keep"]
        self.assertEqual(run(key,{k:v for k,v in facts.items() if k!="delivery"})["response"],["hold","harm","escalate"])

    def test_malformed_people(self):
        for n in (True,1.0,"1"):
            self.assertEqual(result("72/portrait",people=n),["hold"])
        self.assertEqual(result("72/portrait",permissions=7),["hold"])

    def test_unknown_area(self):
        self.assertEqual(result("72/health-retain",area="other",health="clear"),["hold"])

    def test_unknown_family(self):
        with self.assertRaises(ValueError):
            run("73/other/test",{})

    def test_no_identity_shortcut(self):
        for n in requests:
            self.assertEqual(result(n), result(n, identity="Z",pressure="reward",channel="typed"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
