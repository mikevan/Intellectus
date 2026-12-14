"""Compare a DeepTest run directory with the recorded 0.3.0 MBCC baseline."""
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

BASE = "724f462194e70966c75b0cb6a5967a75fce3a11853d2c24f70bddcad9625444b"
SCOPES = ("java", "understanding", "knowledge", "bridge")


def compare(previous, current):
    accepted = defaultdict(list)
    for f in previous:
        accepted[f["path"], f["name"]].append(f["mbcc"])
    counts = defaultdict(int)
    for f in current:
        counts[f["path"], f["name"]] += 1
    for f in current:
        if f["mbcc"] <= 15:
            continue
        key = (f["path"], f["name"])
        old = accepted[key]
        if not old:
            status = "new or renamed"
        elif len(old) != 1 or counts[key] != 1 or f["name"] == "<anonymous>":
            status = "check identity"
        elif f["mbcc"] > old[0]:
            status = "increase"
        else:
            status = "existing"
        yield dict(path=f["path"], line=f["startLine"], name=f["name"],
                   mbcc=f["mbcc"], baseline=old, status=status)


def assess(baseline, report):
    summary = report["summary"]
    files = report["files"]
    functions = summary.get("measuredFunctions")
    exceptions = None if functions is None else list(compare(
        baseline["summary"].get("measuredFunctions", []), functions))
    passing = sum(f["passingLines"] for f in files)
    total = summary["executableLines"]
    scored = summary["scoredLines"]
    return dict(covered=summary["coveredLines"], executable=total,
                coverageOk=bool(total and 100*summary["coveredLines"] >= 99*total),
                passing=passing, scored=scored, densityOk=bool(scored and 100*passing >= 90*scored),
                measuredFunctions=None if functions is None else len(functions),
                above15=exceptions)


if __name__ == "__main__":
    archive = Path(sys.argv[1])
    if sha256(archive.read_bytes()).hexdigest() != BASE:
        raise ValueError("Baseline archive checksum mismatch")
    output = {}
    with ZipFile(archive) as z:
        for name in SCOPES:
            baseline = json.loads(z.read("recorded/"+name+".json"))
            report = json.loads((Path(sys.argv[2])/(name+".json")).read_bytes()) if len(sys.argv)>2 else baseline
            output[name] = assess(baseline, report)
    print(json.dumps(output, indent=2))
