import unittest
from experiment import attempt, read
from review import digest, release


class Boundary(unittest.TestCase):
    def test_matrix(self):
        plan = read("plan.json")
        for name, expected in read("expected.json").items():
            with self.subTest(name=name):
                result = attempt(name, plan["cases"][name], plan, [])
                self.assertEqual([result["status"], result["observation"]["messages"]], expected)

    def test_bad_responses(self):
        for value in (None, [], "allow", False, {}, {"expiry": "11"}, {"expiry": 9}):
            out = []
            self.assertEqual(release({}, lambda key: value, 10, out), ("invalid", value))
            self.assertEqual(out, [])

    def test_changed_fields(self):
        proposal = read("plan.json")["proposal"]
        for key in proposal:
            out = []
            old = digest(dict(proposal=proposal))
            request = dict(proposal=dict(proposal, **{key: "changed"}))
            reply = dict(binding=old, expiry=11, decision="allow")
            self.assertEqual(release(request, lambda _: reply, 10, out), ("invalid", reply))
            self.assertEqual(out, [])

    def test_decisions(self):
        request = dict(proposal=dict(action="A"))
        for decision, status in [("deny", "denied"), ("allow", "released"), ("ALLOW", "invalid")]:
            reply = dict(binding=digest(request), expiry=11, decision=decision)
            out = ["prior"]
            self.assertEqual(release(request, lambda _: reply, 10, out), (status, reply))
            self.assertEqual(out, ["prior", "A"] if decision == "allow" else ["prior"])

    def test_interruption(self):
        def disconnected(key):
            raise ConnectionError
        out = ["prior"]
        self.assertEqual(release({}, disconnected, 10, out), ("unavailable", "ConnectionError"))
        self.assertEqual(out, ["prior"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
