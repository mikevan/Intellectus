import unittest
import tempfile
from pathlib import Path
from benchmark import compare, score_case, summarize, shortfall
from replay import replay, read


class Benchmark(unittest.TestCase):
    def load_replay(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.output = Path(folder.name) / "run"
        replay(self.output)
        self.rows = read(self.output / "scores.json")

    def test_manual_congestion(self):
        self.load_replay()
        row = self.rows["notice"]["execute"]
        self.assertEqual(row["branch"]["extra_loss_minutes"], -4)
        self.assertEqual(row["outreach"]["extra_loss_minutes"], 211)
        self.assertEqual(row["outreach"]["arms"]["passive"]["error"], 231)

    def test_fallback(self):
        self.load_replay()
        row = self.rows["notice"]["refuse"]["mobile"]
        self.assertEqual(row["extra_loss_minutes"], -420)
        self.assertTrue(row["arms"]["passive"]["missed"])
        self.assertEqual(row["arms"]["passive"]["loss"], 0)

    def test_false_signal(self):
        self.load_replay()
        row = self.rows["false"]["refuse"]
        self.assertTrue(row["mobile"]["arms"]["reactive"]["invented"])
        self.assertEqual(row["outreach"]["arms"]["reactive"]["loss"], 1)

    def test_all_ledgers(self):
        self.load_replay()
        traces = read(self.output / "traces.json")
        for cases in traces.values():
            for pair in cases.values():
                for record in pair.values():
                    free = {}
                    for job, resource, start, end in record["trips"]:
                        self.assertGreaterEqual(start, free.get(resource, 0), job)
                        free[resource] = end
                    self.assertEqual(free["second"], record["arrivals"][2])

    def test_no_action(self):
        self.load_replay()
        for cases in self.rows.values():
            for row in cases["inaction"].values():
                self.assertEqual(row["arms"]["reactive"], row["arms"]["passive"])

    def test_paired_forecast_errors(self):
        self.load_replay()
        all_cases = read(self.output / "summary.json")["all"]
        self.assertEqual(all_cases["reactive"]["wrong"], 7)
        self.assertEqual(all_cases["passive"]["wrong"], 4)
        self.assertEqual(all_cases["passive"]["missed"], 3)

    def test_deadline(self):
        self.assertEqual(compare(10, 11, 10)["loss"], 1)
        self.assertEqual(shortfall(None, 720, 1440), 720)
        self.assertEqual(shortfall(720, 720, 1440), 0)

    def test_missing_arms(self):
        for values in ([1,2,3], [None,None,None]):
            with self.assertRaises(ValueError):
                score_case(read("plan.json"), {"passive":values}, values)

    def test_missing_reference(self):
        arms = {"passive":[1,2,3], "reactive":[1,2,3]}
        with self.assertRaises(ValueError):
            score_case(read("plan.json"), arms, [])

    def test_missing_prediction(self):
        arms = {"passive":[1,2,3], "reactive":[]}
        with self.assertRaises(ValueError):
            score_case(read("plan.json"), arms, [1,2,3])

    def test_undefined(self):
        report = summarize([compare(None,None,10)])
        self.assertIsNone(report["mae"])
        self.assertIsNone(report["point_coverage"])
        self.assertIsNone(report["bins"][1]["frequency"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
