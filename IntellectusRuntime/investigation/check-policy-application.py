"""Test whether a comparison policy changes later application of a record."""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("boundaries", HERE / "discover-boundaries.py")
boundary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boundary)
DATA = boundary.DATA
subject, package = sys.argv[1:]
root = DATA / "Autonomous-04"
prior = json.loads((DATA / "Autonomous-01" / f"{subject}-Flow-V2.json").read_text())
application = json.loads((DATA / "Autonomous-03" / f"{subject}-Apply.json").read_text())
policy = json.loads((root / f"{subject}-filter.json").read_text())
if any(item["status"] != "verified-in-scope" for item in (prior, application, policy)):
    raise ValueError("Qualified prerequisite missing")
known = prior["candidate"]
route = application["candidate"]["route"]
target = root / f"{subject}-policy-application.json"
engine = boundary.contrast.base.Investigation(Path(package).resolve(strict=True), target)
trials = []

for filename in ("probe-cross-check-43.txt", "probe-cross-check-66.txt"):
    results = []
    for matches in (True, False):
        plan = boundary.filter_plan(known, [], policy["candidate"]["route"], filename, matches)
        compute_pair = plan[-1][1]

        def select(work, rows):
            first, _ = compute_pair(work, rows)
            return [*route, first]

        plan[-1] = ("invoke", select)
        steps = engine.trial(known["entry"], plan, "", "matching" if matches else "nonmatching")
        last = steps[-1]
        passed = (len(steps) == len(plan) and last["status"] == 0 and filename in last["before"]
                  and filename in last["after"]
                  and (last["before"][filename] == last["after"][filename]) == matches
                  and (matches or last["after"][filename] == next(
                      step["after"][filename] for step in steps if step["mode"] == "edit")))
        results.append({"matching": matches, "passed": passed, "ids": [step["id"] for step in steps]})
    trials.append(results)

status = "verified-in-scope" if all(check["passed"] for trial in trials for check in trial) else "unresolved"
with target.open("x", encoding="utf-8") as output:
    json.dump({"status": status, "trials": trials, "records": engine.records}, output, indent=2)
print(subject, status, flush=True)

