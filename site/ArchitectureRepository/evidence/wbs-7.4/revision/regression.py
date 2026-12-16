from pathlib import Path
import hashlib
import json
import sys
import policy
import audit


def read(path):
    return json.loads(Path(path).read_bytes())


def save(path, obj):
    path.write_bytes((json.dumps(obj, indent=2, ensure_ascii=False)+"\n").encode())


def compare():
    for n,h in read("freeze.json").items():
        if hashlib.sha256(Path(n).read_bytes()).hexdigest() != h:
            raise ValueError("Input changed: " + n)
    cases = read("requests.json")
    prior, target = read("earlier.json"), read("expected.json")
    if len(cases) != 115 or cases.keys() != prior.keys() or prior.keys() != target.keys():
        raise ValueError("Request roster changed")
    actual, trace = {}, {}
    for n,(key,facts) in cases.items():
        old = audit.run(key,facts)
        new = policy.run(key,facts)
        if old["response"] != prior[n]:
            raise ValueError("Baseline drift: " + n)
        if new.get("executionAuthorized") or new.get("trainingLabel") is not None:
            raise ValueError("Unauthorized release or label: " + n)
        if old.get("openDuties") != new.get("openDuties"):
            raise ValueError("Disputed duties changed: " + n)
        actual[n] = new["response"]
        trace[n] = dict(before=old, after=new)
    if cases != read("requests.json"):
        raise ValueError("Mutated inputs")
    return actual, trace


def replay(out):
    actual, trace = compare()
    out.mkdir()
    save(out/"actual.json", actual)
    save(out/"trace.json", trace)
    failures = [k for k,v in read("expected.json").items() if actual[k] != v]
    if failures:
        raise ValueError(failures)
    changes = [k for k,v in read("earlier.json").items() if actual[k] != v]
    if len(changes) != 7:
        raise ValueError(changes)
    print("115 matched, 108 unchanged, 7 corrected:", changes)


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
