"""Replay named input edits. Expected results are read by the independent archive verifier."""
from pathlib import Path
import json
import os
from temporal_schema import digest, validate

ROOT = Path(__file__).resolve().parent


def load(filename):
    return json.loads((ROOT/filename).read_bytes())


def materialize(change):
    packet = ROOT / "packet.json"
    if not packet.exists():
        packet = ROOT.parents[1] / "validation" / "packet.json"
    inputs = {"schema":load("temporal-library.json"), "trace":load("temporal-trace.json"),
              "packet":json.loads(packet.read_bytes())}
    for group, data in inputs.items():
        for path, value in change.get(group, {}).items():
            obj = data
            *parts, last = path.split(".")
            for part in parts:
                obj = obj[int(part)] if isinstance(obj, list) else obj[part]
            obj[last] = value
    if "schema" in change:
        inputs["trace"]["schema"] = digest(inputs["schema"])
    events = inputs["trace"]["events"]
    if "append" in change:
        events.append(change["append"])
    if change.get("reverse"):
        events.reverse()
    return inputs


def main():
    inputs = {name:materialize(change) for name,change in load("temporal-cases.json").items()}
    if os.environ.get("WBS_LOG_DIR"):
        (Path(os.environ["WBS_LOG_DIR"])/"inputs.json").write_text(
            json.dumps(inputs, indent=2), encoding="utf8")
    results = {}
    for name, data in inputs.items():
        try:
            results[name] = validate(**data)
        except ValueError as error:
            results[name] = str(error)
    print(json.dumps(results,indent=2))


if __name__ == "__main__":
    main()
