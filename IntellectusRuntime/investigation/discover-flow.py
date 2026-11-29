"""Bounded CLI discovery for trusted Python packages with argparse entry points."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHILD = """
import argparse, importlib, json, os, pathlib, sys

def routes(parser, prefix=(), required=()):
    local = []
    children = {}
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            children.update(action.choices)
        elif (not action.option_strings and action.nargs not in ('?', '*')
              or action.option_strings and action.required):
            local.append({'name': action.dest, 'plain': not action.option_strings
                          and action.nargs is None and action.type in (None, str)
                          and action.choices is None})
    required = (*required, *local)
    if not children:
        return [{'route': prefix, 'required': required}]
    output, seen = [], set()
    for name, child in children.items():
        if id(child) not in seen:
            seen.add(id(child))
            output.extend(routes(child, (*prefix, name), required))
    return output

mode, entry = sys.argv[1:3]
module, function = entry.split(':', 1)
sys.argv = [module, *sys.argv[3:]]
if mode == 'catalog':
    def discover(self, *args, **kwargs):
        print(json.dumps(routes(self)))
        raise SystemExit(0)
    argparse.ArgumentParser.parse_args = discover
else:
    package = pathlib.Path(os.environ['PYTHONPATH'])
    lines = set()
    def trace(frame, event, arg):
        if event == 'call':
            return trace if pathlib.Path(frame.f_code.co_filename).is_relative_to(package) else None
        if event == 'line':
            lines.add((pathlib.Path(frame.f_code.co_filename).relative_to(package).as_posix(), frame.f_lineno))
        return trace
    sys.settrace(trace)
try:
    getattr(importlib.import_module(module), function)()
finally:
    if mode != 'catalog':
        sys.settrace(None)
        pathlib.Path(os.environ['INTELLECTUS_TRACE']).write_text(json.dumps(sorted(lines)))
"""


def snapshot(work):
    files = [path for path in work.rglob("*") if path.is_file() and not path.is_symlink()]
    if len(files) > 200 or sum(path.stat().st_size for path in files) > 2_000_000:
        raise ValueError("Disposable fixture exceeded evidence limits")
    return {path.relative_to(work).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(files)}


class Investigation:
    def __init__(self, package, output):
        self.package = package
        from tomllib import loads
        metadata = loads((package / "pyproject.toml").read_text(encoding="utf-8-sig"))
        self.entries = list(dict.fromkeys(metadata["project"]["scripts"].values()))
        self.output = output
        self.records = []
        self.limit = 110

    def trial(self, entry, steps, token, tag):
        scratch_root = ROOT / ".intellectus-local" / "investigations"
        scratch_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch_root, prefix="flow-") as scratch:
            scratch = Path(scratch)
            work = scratch / "workspace"
            work.mkdir()
            (work / "sample.txt").write_bytes(b"synthetic observation\n")
            trace = scratch / "lines.json"
            home = scratch / "home"
            home.mkdir()
            # Keep user and tool state within the fixture. No credentials inherited.
            env = {key: os.environ[key] for key in ("SystemRoot", "PATH", "PATHEXT") if key in os.environ}
            env.update(PYTHONPATH=str(self.package / "src"), HOME=str(home), USERPROFILE=str(home),
                       APPDATA=str(home), LOCALAPPDATA=str(home), TEMP=str(scratch), TMP=str(scratch),
                       MVS_HOME=str(home), PYTHONUTF8="1", INTELLECTUS_TRACE=str(trace))
            seen = []
            for mode, args in steps:
                if len(self.records) >= self.limit:
                    raise RuntimeError("Observation budget exhausted")
                before = snapshot(work)
                trace.unlink(missing_ok=True)
                if callable(args):
                    args = args(work, seen)
                if mode == "edit":
                    record = {"id": len(self.records) + 1, "trial": tag, "entry": entry,
                              "mode": mode, "args": args, "token": token, "status": 0,
                              "stdout": "", "stderr": "", "before": before,
                              "after": snapshot(work), "trace": []}
                    self.records.append(record)
                    seen.append(record)
                    continue
                try:
                    result = subprocess.run([sys.executable, "-B", "-c", CHILD, mode, entry,
                                             *(token if item is None else item for item in args)],
                                            env=env, cwd=work, input="", capture_output=True,
                                            encoding="utf-8", errors="replace", timeout=4)
                    status, out, err = result.returncode, result.stdout, result.stderr
                except subprocess.TimeoutExpired:
                    status, out, err = None, "", "Observation timed out"
                record = {"id": len(self.records) + 1, "trial": tag, "entry": entry, "mode": mode,
                          "args": args, "token": token, "status": status, "stdout": out, "stderr": err,
                          "before": before, "after": snapshot(work),
                          "trace": json.loads(trace.read_text()) if trace.exists() else []}
                self.records.append(record)
                seen.append(record)
                if status != 0:
                    break
            return seen

    def search(self):
        for entry in self.entries:
            catalog, = self.trial(entry, [("catalog", [])], "", "catalog")
            if catalog["status"] != 0:
                continue
            routes = json.loads(catalog["stdout"])
            usable = [r["route"] for r in routes if not r["required"]]
            producers = [r["route"] for r in routes if len(r["required"]) == 1
                         and r["required"][0]["plain"]]
            if not usable or not producers:
                continue
            token = "intellectus-discovery-419"
            for primer in [[], *[route for route in usable[:4]]]:
                prefix = [("invoke", primer)] if primer else []
                for producer in producers[:3]:
                    producer_step = ("invoke", [*producer, None])
                    feasibility = self.trial(entry, [*prefix, producer_step], token, "producer-search")
                    last = feasibility[-1]
                    if len(feasibility) != len(prefix) + 1 or last["status"] != 0 or last["before"] == last["after"]:
                        continue
                    for consumer in usable[:8]:
                        if consumer == primer:
                            continue
                        observation = self.trial(entry, [*prefix, producer_step, ("invoke", consumer)],
                                                 token, "consumer-search")
                        if verifies_positive(observation, len(prefix) + 2, token):
                            return {"entry": entry, "primer": primer, "producer": producer,
                                    "consumer": consumer, "discovery": [r["id"] for r in observation]}
        return None

    def verify(self, candidate):
        prefix = [("invoke", candidate["primer"])] if candidate["primer"] else []
        producer = ("invoke", [*candidate["producer"], None])
        consumer = ("invoke", candidate["consumer"])
        trials = []
        for marker in ("intellectus-verification-681", "intellectus-verification-927"):
            positive = self.trial(candidate["entry"], [*prefix, producer, consumer], marker, "repeat")
            control = self.trial(candidate["entry"], [*prefix, consumer], marker, "omission")
            ok = (verifies_positive(positive, len(prefix) + 2, marker)
                  and len(control) == len(prefix) + 1 and control[-1]["status"] == 0
                  and marker not in control[-1]["stdout"]
                  and control[-1]["before"].get("sample.txt") == control[-1]["after"].get("sample.txt"))
            trials.append({"marker": marker, "positive": [r["id"] for r in positive],
                           "control": [r["id"] for r in control], "passed": ok,
                           "control_changed_measured_files": control[-1]["before"] != control[-1]["after"]})
        return trials


def verifies_positive(records, size, token):
    if len(records) != size or records[-1]["status"] != 0:
        return False
    producer, consumer = records[-2:]
    return (producer["before"] != producer["after"]
            and consumer["before"] == consumer["after"]
            and bool(re.search(r"(?<![\w-])" + re.escape(token) + r"(?![\w-])", consumer["stdout"])))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    investigation = Investigation(args.package.resolve(strict=True), args.output)
    candidate, verification, error = None, [], None
    try:
        candidate = investigation.search()
        if candidate:
            verification = investigation.verify(candidate)
    except (ValueError, RuntimeError, OSError) as exc:
        error = str(exc)
    qualified = len(verification) == 2 and all(trial["passed"] for trial in verification)
    result = {"scope": "trusted argparse src-layout package; default options; fresh one-file workspace",
              "verifier": "marker-omission-user-file-v2", "budget": investigation.limit, "entry_targets": investigation.entries,
              "candidate": candidate, "verification": verification,
              "status": "verified-in-scope" if qualified else "unresolved", "error": error,
              "obligation": ("A later invocation exposes an input marker supplied to a prior invocation "
                             "that changed persisted workspace files. The later invocation preserves "
                             "measured workspace file bytes. Omitting the prior invocation removes "
                             "the observation.") if qualified else None,
              "records": investigation.records}
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
    print(result["status"], len(investigation.records), candidate, flush=True)


if __name__ == "__main__":
    main()
