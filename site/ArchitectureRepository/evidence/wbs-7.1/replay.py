import json
from pathlib import Path
from norms import assess


def read(path):
    return json.loads(Path(path).read_bytes())


def inputs():
    return read("scope.json"), read("examples.json"), read("library.json"), read("plan.json")


def replay(output):
    scope, examples, forecasts, plan = inputs()
    if set(scope) != set(examples):
        raise ValueError("Case roster changed")
    output.mkdir()
    actual = {}
    trace = {}
    for name, source in scope.items():
        row = examples[name]
        actual[name] = assess(name, source, row, forecasts, plan)
        trace[name] = dict(scope=source, record=row, result=actual[name])
    for key, value in [("actual",actual), ("trace",trace)]:
        (output / (key+".json")).write_bytes((json.dumps(value, indent=2)+"\n").encode())
    if actual != read("expected.json"):
        raise ValueError("Mismatch. Inspect " + str(output))


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
