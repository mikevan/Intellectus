import json
import sys
from pathlib import Path
from focus import decide


def read(path):
    return json.loads(Path(path).read_bytes())


def replay(output):
    cases = read("cases.json")
    trace = {key: decide(case) for key, case in cases.items()}
    actual = {key: pair[0] for key, pair in trace.items()}
    output.mkdir()
    for name, data in (("actual", actual), ("trace", trace)):
        (output / (name + ".json")).write_bytes((json.dumps(data, indent=2) + "\n").encode())
    if actual != read("expected.json"):
        raise ValueError("Unexpected decision")
    print(len(actual), "cases matched")


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
