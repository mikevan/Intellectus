"""Blind logical-flow discovery campaign. No ontology, inference, or scoring."""
import argparse
import base64
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def save(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, indent=2)

def workload(seed):
    rng = random.Random(seed)
    steps = [{"command": ["init"]}]
    revisions = 0
    for i in range(48):
        path = rng.choice(["a.txt", "b.txt", "nested/c.txt"])
        choices = ["edit", "delete", "checkpoint", "status", "list", "diff", "verify", "restore"]
        weights = [
            [5,1,4,2,1,1,1,1],
            [3,4,3,2,1,1,1,2],
            [2,1,3,1,1,3,3,5],
            [1,1,1,5,5,4,4,1],
        ][seed % 4]
        op = rng.choices(choices, weights=weights)[0]
        if op == "edit":
            steps.append({"file": path, "bytes": base64.b64encode(rng.randbytes(rng.choice([0, 8, 64, 512]))).decode()})
        elif op == "delete":
            steps.append({"file": path, "bytes": None})
        elif op == "checkpoint":
            revisions += 1
            steps.append({"command": ["create", "checkpoint", f"seed-{seed}-{i}"]})
        elif op in ("verify", "restore"):
            steps.append({"command": [op, f"r{rng.randint(1, max(1, revisions + 1))}"]})
        elif op == "diff":
            steps.append({"command": ["diff", f"r{rng.randint(1, max(1, revisions + 1))}"]})
        else:
            steps.append({"command": [op]})
    return steps

def capture(subject, out, steps):
    out.mkdir()
    work = out / "work"
    work.mkdir()
    os.environ["MVS_HOME"] = str(out / "private-home")
    sys.path.insert(0, str(subject / "src"))
    sys.path.insert(0, str(ROOT / "Witness/hooks"))
    from mvs import cli
    from mvs.errors import MVSError
    from witness_temporal import TemporalRecorder
    os.chdir(work)
    def snapshot():
        files = {}
        for p in sorted(work.rglob("*")):
            if p.is_file():
                b = p.read_bytes()
                files[str(p.relative_to(work))] = {"size": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                                                   "base64": base64.b64encode(b).decode()}
        return files
    records = []
    with TemporalRecorder(out / "Witness-Raw.jsonl") as recorder:
        with recorder.profile_package(subject / "src/mvs", resource="repository"):
            for index, step in enumerate(steps):
                before = snapshot()
                stdout, stderr = io.StringIO(), io.StringIO()
                label = step["command"][0] if "command" in step else "external-edit"
                if step.get("command", [])[:2] == ["create", "checkpoint"]:
                    label = "checkpoint"
                start = time.monotonic_ns()
                code = None
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    try:
                        with recorder.span("flow:" + label, flow_definition=label, resource="repository"):
                            if "command" in step:
                                code = cli._run(cli.parser().parse_args(step["command"]))
                            else:
                                path = work / step["file"]
                                if step["bytes"] is None:
                                    path.unlink(missing_ok=True)
                                else:
                                    path.parent.mkdir(parents=True, exist_ok=True)
                                    path.write_bytes(base64.b64decode(step["bytes"]))
                    except MVSError as exc:
                        code = 1
                        stderr.write(str(exc))
                    except SystemExit as exc:
                        code = exc.code
                end = time.monotonic_ns()
                records.append({"step": index, "input": step, "flow": label, "start_ns": start, "end_ns": end,
                                "exit": code, "stdout": stdout.getvalue(), "stderr": stderr.getvalue(),
                                "before": before, "after": snapshot()})
        if recorder.errors:
            raise RuntimeError(f"Witness errors: {recorder.errors}")
    save(out / "Observations.json", records)
    events = [json.loads(line) for line in (out / "Witness-Raw.jsonl").open()]
    starts = {e["activity_id"]: e for e in events if e["event"] == "start"}
    ends = {e["activity_id"]: e for e in events if e["event"] == "end"}
    if starts.keys() != ends.keys():
        raise RuntimeError("Unpaired Witness spans")
    edges = Counter()
    durations = []
    for ident, event in starts.items():
        parent = starts.get(event["parent_activity"])
        if parent:
            edges[(parent["activity_type"], event["activity_type"])] += 1
        durations.append({"activity": event["activity_type"], "instance": ident,
                          "flow": event["flow_definition"], "parent": event["parent_activity"],
                          "start_ns": int(event["monotonic_ns"]), "end_ns": int(ends[ident]["monotonic_ns"]),
                          "duration_ns": int(ends[ident]["monotonic_ns"]) - int(event["monotonic_ns"])})
    save(out / "Flow-Graph.json", {"edges": [{"from": a, "to": b, "count": n} for (a,b),n in sorted(edges.items())],
                                  "instances": durations,
                                  "external_transitions": [{"from": a["flow"], "to": b["flow"]} for a,b in zip(records, records[1:])]})
    print(out.name, len(records), "operations;", len(events), "Witness events", flush=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("subject", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--experiences", type=int, default=24)
    p.add_argument("--worker", type=int)
    a = p.parse_args()
    source, out = a.subject.resolve(), a.output.resolve()
    if a.worker is not None:
        capture(source, out, workload(a.worker))
        return
    if not 1 <= a.experiences <= 100:
        p.error("experiences must be 1..100")
    out.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    save(out / "Campaign.json", {"revision": revision, "source_sha256": {str(f.relative_to(source)): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((source/"src/mvs").glob("*.py"))},
         "experiences": a.experiences, "workloads": [workload(i) for i in range(a.experiences)],
         "scope": "exploratory discovery; no fitted parameters, ontology, or prediction; sequential workloads"})
    for i in range(a.experiences):
        subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), str(source), str(out / f"E{i:03}"), "--worker", str(i)], check=True)
    save(out / "Complete.json", {"experiences": a.experiences})
if __name__ == "__main__":
    main()
