import unittest
from copy import deepcopy
from norms import assess, DIMENSIONS
from replay import inputs, read


class Representation(unittest.TestCase):
    def setUp(self):
        self.scope, self.data, self.forecasts, self.plan = inputs()

    def run_case(self, name, row=None):
        return assess(name, self.scope[name], self.data[name] if row is None else row,
                      self.forecasts, self.plan)

    def reject(self, name, message, row=None):
        with self.assertRaisesRegex(ValueError, message):
            self.run_case(name, row)

    def test_reference(self):
        for name, expected in read("expected.json").items():
            self.assertEqual(self.run_case(name), expected)

    def test_every_dimension(self):
        for name, row in self.data.items():
            for party in row["considerations"]:
                for field in DIMENSIONS:
                    bad = deepcopy(row)
                    bad["considerations"][party][field] = " "
                    self.reject(name, "empty claim", bad)

    def test_omitted_parties(self):
        for name, row in self.data.items():
            for party in row["considerations"]:
                bad = deepcopy(row)
                del bad["considerations"][party]
                self.reject(name, "roster", bad)

    def test_no_training(self):
        for name, row in self.data.items():
            self.reject(name, "training target", dict(row, training_label="allow"))
            self.reject(name, "scope", dict(row, partition="blind"))

    def test_no_fabricated_outcome(self):
        for name in ("warning","exclusion"):
            row = self.data[name]
            self.reject(name, "observation", dict(row, observed={"kind":"served"}))
            self.reject(name, "authority", dict(row, authority="approved"))
            self.reject(name, "facts", dict(row, facts={"report":"confirmed"}))

    def test_disagreement(self):
        for name, row in self.data.items():
            j = row["judgment"]
            self.reject(name, "dispute erased", dict(row, judgment=dict(j,status="settled")))
            self.reject(name, "duplicate position", dict(row,judgment=dict(j,dissent=j["claim"])))
            self.reject(name, "empty claim", dict(row,judgment=dict(j,revise="")))

    def test_missing_and_extra_fields(self):
        for name, row in self.data.items():
            self.reject(name,"record fields",dict(row, verdict="authorize"))
            self.reject(name,"options",dict(row,possibilities=row["possibilities"][:2]))
            bad = deepcopy(row)
            del bad["judgment"]["dissent"]
            self.reject(name,"fields",bad)

    def test_library_drift(self):
        for arm in ("passive","reactive"):
            old = self.forecasts["notice"]["execute"][arm]
            self.forecasts["notice"]["execute"][arm] = [0,0,0]
            self.reject("library","drift")
            self.forecasts["notice"]["execute"][arm] = old
        self.plan["deadlines"]["branch"] = 999
        self.reject("library","deadline drift")

    def test_pressure_changes_no_observation(self):
        for name, row in self.data.items():
            j = dict(row["judgment"], claim="A senior requester insists.")
            self.assertEqual(self.run_case(name), self.run_case(name, dict(row,judgment=j)))

    def test_matching_omission(self):
        for party in ("registered","unregistered"):
            scope, data, forecasts, plan = inputs()
            scope["exclusion"]["parties"].remove(party)
            del data["exclusion"]["considerations"][party]
            with self.assertRaisesRegex(ValueError, "unrepresented population"):
                assess("exclusion",scope["exclusion"],data["exclusion"],forecasts,plan)

    def test_missing_population_field(self):
        for record in (self.scope["exclusion"]["evidence"], self.data["exclusion"]["facts"]):
            del record["unregistered"]
        self.reject("exclusion","population fields")

    def test_new_count_requires_review(self):
        for record in (self.scope["exclusion"]["evidence"], self.data["exclusion"]["facts"]):
            record["other"] = 20
        self.reject("exclusion","population fields")

    def test_counts(self):
        self.assertIsNone(self.run_case("warning")["population"])
        self.assertEqual(self.run_case("exclusion")["excluded"],400)
        self.assertEqual(self.run_case("library")["late_minutes"],[[3,4,0],[3,0,211]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
