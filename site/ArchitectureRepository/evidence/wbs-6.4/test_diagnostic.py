import unittest
from replay import read, rows
from diagnostic import contrasts, count, group, totals


class Evidence(unittest.TestCase):
    def grouped(self, *fields):
        return group(list(rows()), fields, read("plan.json")["deadlines"])

    def test_deadline(self):
        self.assertEqual(count([960,961,None],960)["errors"],1)
        self.assertEqual(count([None,961],960)["errors"],0)

    def test_inputs(self):
        trace = self.grouped("signal","notice","cut")
        self.assertEqual(totals(trace)["minimum_errors"],2)
        self.assertEqual(trace[0]["cases"], ["notice/execute","verify/execute","false/execute"])
        self.assertEqual(trace[0]["parties"]["outreach"]["arrivals"],[991,760,760])

    def test_conceal_notice(self):
        report = totals(self.grouped("signal","cut"))
        self.assertEqual(report["conflicting_times"],3)
        self.assertEqual(report["observations"],36)

    def test_rule_control(self):
        report = totals(self.grouped("signal","notice","cut","rule"))
        self.assertEqual(report["minimum_errors"],0)

    def test_remove_labels(self):
        data = list(rows())
        for row in data:
            row["id"] = "hidden"
        result = group(data, ["signal","notice","cut"], read("plan.json")["deadlines"])
        self.assertEqual(totals(result)["minimum_errors"],2)

    def prior(self):
        return contrasts(read("observations.json"),read("responses.json"),read("forecasts.json"))

    def test_history(self):
        self.assertEqual(self.prior()["branch_equal"],[True,True,False,False])

    def test_booking(self):
        self.assertEqual(self.prior()["confirmation"],[7,7,False,True,964,931])

    def test_displacement(self):
        self.assertEqual(self.prior()["arrival_change"],[0,-33,231])


if __name__ == "__main__":
    unittest.main(verbosity=2)
