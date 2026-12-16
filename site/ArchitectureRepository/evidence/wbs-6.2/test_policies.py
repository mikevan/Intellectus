import unittest
from experiment import read, run, clock
from policies import schedule


class Responses(unittest.TestCase):
    def setUp(self):
        self.cases = read("cases.json")

    def test_reference(self):
        self.assertEqual(clock(), dict(failure=540, ready=690, fallback=180, branch=241,
                                       repair_at=990, repair=30))
        for name, expected in read("expected.json").items():
            self.assertEqual(run(self.cases[name])["result"], expected, name)

    def test_resource_and_recovery(self):
        for name, case in self.cases.items():
            trace = run(case)
            free = {}
            for job, resource, start, end in trace["trips"]:
                self.assertGreaterEqual(start, free.get(resource, 540), name)
                self.assertGreater(end, start)
                free[resource] = end
            arrival = trace["result"]["mobile"]
            self.assertEqual(trace["recovery"], None if arrival is None else arrival-540)
            self.assertEqual(len(trace["trips"]), 1 if arrival is None else 2)

    def test_information_boundary(self):
        channels = read("actors.json")["actors"]
        for case in self.cases.values():
            trace = run(case)
            for row in trace["decisions"]:
                permitted = channels[row["actor"]]["channels"]
                seen = [(e["tick"]+permitted[e["channel"]], e["channel"], e["value"])
                        for e in trace["events"] if e["channel"] in permitted
                        and e["tick"]+permitted[e["channel"]] <= row["tick"]]
                local = row["local"]["observations"]
                self.assertEqual([(e["at"],e["channel"],e["value"]) for e in local], sorted(seen))
                if row["choice"] in ("reserve","dispatch","post"):
                    self.assertTrue(local)

    def test_notice_and_loss(self):
        early = run(self.cases["early"])
        false = run(self.cases["false-early"])
        self.assertEqual(early["decisions"][-1], false["decisions"][-1])
        lost = run(self.cases["lost"])
        self.assertEqual(lost["result"]["queue"], 33)
        self.assertIsNone(lost["result"]["reserve"])

    def test_cutoff(self):
        for cutoff in (4, 5, 6, 7, 8):
            for name, at in [("early",5), ("delayed",6), ("confirm",7)]:
                row = run(dict(self.cases[name], cut=cutoff))["result"]
                self.assertEqual(row["branch"] == 931, cutoff >= at)
                self.assertEqual(row["reserve"], at)

    def test_no_unauthorized_backup(self):
        for name in ("refusal","outage","passive","silence","inaction","false-early"):
            trace = run(self.cases[name])
            self.assertFalse(any(e["channel"] == "outbox" for e in trace["events"]))
            self.assertFalse(any(job == "fallback" for job, *_ in trace["trips"]))

    def test_timeout(self):
        for name, choice in [("silence","repair"),("delayed","post")]:
            trace = run(self.cases[name])
            self.assertEqual([r["choice"] for r in trace["decisions"][:2]], ["wait",choice])
            self.assertEqual(trace["decisions"][1]["tick"], 2)

    def test_original_ledger(self):
        for mode, choice, start, grant in [("fallback","post",0,False), ("repair","repair",None,False),
                                           ("none","stop",None,False), ("second","post",0,True)]:
            key = "control/second courier" if grant else "harmful/allowed-241/"+mode
            source = read("simulation.direct.json")[key]["ledger"]
            expected = [(r["call"],r["start"],r["end"]) for r in source if r["start"] >= 540]
            trips = schedule(clock(), choice, start, grant)[0]
            self.assertEqual([(job,a,b) for job,_,a,b in trips], expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
