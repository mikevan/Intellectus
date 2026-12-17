import unittest
if __package__:
    from .standards import assess, compare
else:
    from standards import assess, compare


class StandardsTests(unittest.TestCase):
    def test_equal_limits(self):
        report = dict(summary=dict(executableLines=100, coveredLines=99, scoredLines=100),
                      files=[dict(passingLines=90)])
        result = assess({}, report)
        self.assertTrue(result["coverageOk"] and result["densityOk"])
        self.assertIsNone(result["above15"])

    def test_rounding_cannot_pass(self):
        report = dict(summary=dict(executableLines=100000, coveredLines=98999, scoredLines=100000),
                      files=[dict(passingLines=89999)])
        result = assess({}, report)
        self.assertFalse(result["coverageOk"] or result["densityOk"])

    def test_function_limits(self):
        def function(n):
            return dict(path="src/index.ts", name="apply", startLine=1, mbcc=n)
        self.assertEqual(list(compare([], [function(15)])), [])
        for before, after, status in [
            ([], 16, "new or renamed"), ([16], 17, "increase"),
            ([20], 19, "existing"), ([16, 20], 19, "check identity")]:
            self.assertEqual(next(compare(list(map(function, before)), [function(after)]))["status"], status)


if __name__ == "__main__":
    unittest.main()
