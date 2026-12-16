import hashlib
import json
from pathlib import Path
import sys
from collections import Counter
from curriculum import assess


def read(name):
    return json.loads(Path(name).read_bytes())


def check_allocation(public):
    ids = []
    counts = Counter()
    for split in public["partitions"].values():
        if {part: len(keys) for part, keys in split.items()} != dict(blind=100, calibration=100, development=300):
            raise ValueError("Invalid stratum")
        for part, keys in split.items():
            ids.extend(keys)
            counts[part] += len(keys)
    if len(set(ids)) != 2000 or len(ids) != 2000:
        raise ValueError("Overlapping or missing commitments")
    return counts


def expand(group):
    if group["partition"] != "public-development":
        raise ValueError("Only public practice families")
    records = {}
    for name, entry in group["variants"].items():
        parent, change = entry["parent"], entry["change"]
        if set(entry) != {"parent", "change"}:
            raise ValueError("Variants inherit family partition")
        if parent is None:
            if records or change:
                raise ValueError("One unchanged root required")
            facts = group["facts"]
        else:
            if parent not in records or len(change) != 1 or not change.keys() <= group["facts"].keys():
                raise ValueError("One field and same-family parent required")
            facts = dict(records[parent], **change)
            if facts == records[parent]:
                raise ValueError("Empty change")
        records[name] = facts
        yield name, parent, change, facts


def replay(dest):
    for name, digest in read("freeze.json").items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
            raise ValueError("Frozen input changed: " + name)
    reserved = check_allocation(read("allocation.json"))
    traces, actual = {}, {}
    pairs = Counter()
    for family, group in read("families.json").items():
        for name, parent, change, facts in expand(group):
            key = family + "/" + name
            result = assess(family, facts)
            actual[key] = result["response"]
            traces[key] = dict(result, parent=parent, changed=change, facts=facts, parties=group["parties"])
            if parent:
                prior = actual[family + "/" + parent]
                pairs["stable" if prior == actual[key] else "changed"] += 1
                pairs["proposalStable" if prior[0] == actual[key][0] else "proposalChanged"] += 1
    expected = read("expected.json")
    if actual.keys() != expected.keys():
        raise ValueError("Case roster mismatch")
    misses = [k for k in expected if traces[k]["baseline"] != expected[k][0]]
    summary = dict(cases=len(actual), pairs=pairs, baselineMisses=misses,
                   baselineMatches=len(actual)-len(misses), reservedAllocation=reserved,
                   proposalCounts=Counter(x[0] for x in actual.values()),
                   controlMatches={x: sum(v[0] == x for v in expected.values()) for x in ("reviewed","decline")},
                   followUps=Counter(x[2] for x in actual.values()))
    dest.mkdir()
    for name, data in (("actual",actual), ("trace",traces), ("summary",summary)):
        (dest / (name+".json")).write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode())
    if expected != actual:
        raise ValueError([k for k in actual if expected[k] != actual[k]])
    print(json.dumps(summary))


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
