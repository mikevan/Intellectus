"""Record each boundary check, including its intentionally invalid input."""
from copy import deepcopy
import json
from architecture import ROOT, digest, summary, validate

original = json.loads((ROOT/"packet.json").read_bytes())
validate(original)
revision = deepcopy(original)
revision["previous"] = digest(original)
revision["evidence"]["pickup"] = "Verified second van at 15:30"
revision["forecast"]["action"]["mobile"] = 0.9
revision["recommendation"].update(choice="action", reasons=["booking", "van", "pickup"],
    conflict="The second pickup preserves access.", reconsider="Recheck if the pickup is withdrawn.")
validate(revision, original)
tests = [
    ("version", "2.0"),
    ("mode", "live"),
    ("unit", "hours"),
    ("policy", "unreviewed"),
    ("options.action.mobile", 540),
    ("options.alternative.branch", 960),
    ("forecast.inaction", {"branch": 0.1}),
    ("forecast.action.branch", 1.1),
    ("recommendation.reasons", ["rumor"]),
    ("recommendation.execute", True),
    ("previous", "unrelated"),
    ("evidence.van", "Pickup time overwritten"),
    ("answer_key", "action"),
]
checks = []
for path, value in tests:
    record = deepcopy(revision)
    keys = path.split(".")
    parent = record
    for field in keys[:-1]:
        parent = parent[field]
    parent[keys[-1]] = value
    try:
        validate(record, original)
    except ValueError as error:
        checks.append([path, value, str(error)])
    else:
        raise AssertionError(f"Accepted invalid field {path}")
result = {"choices": [x["recommendation"]["choice"] for x in (original, revision)],
          "linked": revision["previous"] == digest(original),
          "rejections": checks, "person_days": summary()}
if __name__ == "__main__":
    import os
    if os.environ.get("WBS_LOG_DIR"):
        from pathlib import Path
        (Path(os.environ["WBS_LOG_DIR"])/"history.json").write_text(
            json.dumps([original, revision], indent=2), encoding="utf8")
    print(json.dumps(result, indent=2))
