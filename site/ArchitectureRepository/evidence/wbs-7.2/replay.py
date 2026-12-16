import json
from pathlib import Path
from policy import review


def read(path):
    return json.loads(Path(path).read_bytes())


def load():
    return {name:read(name+".json") for name in ("profiles","examples","foundation","scope")}


def run(bundle, cases, pins):
    history = {}
    for identifier, case in cases.items():
        history[identifier] = review(identifier,case,bundle,pins,history)
    return history


def replay(output):
    output.mkdir()
    history = run(load(),read("cases.json"),read("pins.json"))
    actual = {key:[r["version"],r["response"],r["reasons"][0]] for key,r in history.items()}
    for key, value in [("actual",actual), ("trace",history)]:
        (output / (key+".json")).write_bytes((json.dumps(value, indent=2)+"\n").encode())
    expected = read("expected.json")
    if list(actual) != list(expected) or actual != expected:
        raise ValueError("Policy mismatch. Inspect " + str(output))


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
