import json
from pathlib import Path
from dignity import evaluate


def read(path):
    return json.loads(Path(path).read_bytes())


def replay(output):
    output.mkdir()
    foundation = read("foundation.json")
    trace = {k:evaluate(v, foundation) for k,v in (read("cases.json") | read("context.json") | read("portrait.json")).items()}
    actual = {k:[v["result"],v["reason"]] for k,v in trace.items()}
    for key, data in [("trace",trace), ("actual",actual)]:
        (output / (key+".json")).write_bytes((json.dumps(data,indent=2)+"\n").encode())
    expected = read("expected.json")
    if list(actual) != list(expected) or actual != expected:
        raise ValueError("Check " + str(output))


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
