"""Self-contained replay entry point for a single extracted archive."""
from pathlib import Path
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
os.chdir(root)
manifest = json.loads(Path("manifest.json").read_text(encoding="utf8"))
for name, digest in manifest["files"].items():
    if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"File changed: {name}")
if sys.flags.optimize:
    raise SystemExit("Run without Python optimization so assertions are active.")
out = Path(tempfile.mkdtemp(prefix="run-", dir=root))
print("New results:", out, flush=True)
env = dict(os.environ, WBS_LOG_DIR=str(out), PYTHONDONTWRITEBYTECODE="1",
           INTELLECTUS_MONOREPO=str(root), INTELLECTUS_UNDERSTANDING=str(root / "Understanding"))
(out / "environment.txt").write_text(f"{platform.system()} {platform.machine()} Python {platform.python_version()}\n")
def run(name, *args):
    with (out / name).open("wb") as stdout, (out / (name + ".stderr")).open("wb") as stderr:
        result = subprocess.run(args, stdout=stdout, stderr=stderr, env=env)
    if result.returncode:
        raise SystemExit(f"{name} failed. Inspect the logs in {out}")

def cases(logs):
    names = {}
    for p in sorted(logs.iterdir()):
        if p.suffix in (".tap", ".log"):
            pattern = r"^ok \d+ - (.*)$" if p.suffix == ".tap" else r"^(test_.*) \.\.\. ok$"
            names[p.name] = sorted(re.findall(pattern, p.read_text(encoding="utf8"), re.M))
    return names

if manifest["id"] == "1.1":
    run("baseline.txt", sys.executable, "Understanding/scripts/baseline_1_1.py")
    run("actual.json", "node", "Understanding/scripts/trace_1_1.mjs")
    observed = cases(out)
    if sum(map(len, observed.values())) != 241:
        raise SystemExit("Missing named checks. Inspect the TAP and unittest logs.")
    if cases(Path("recorded")) != observed:
        raise SystemExit("Individual test names or outcomes changed")
elif manifest["id"] == "1.2":
    run("actual.json", sys.executable, "library.py")
elif manifest["id"] == "1.3":
    if manifest["version"]=="v1":
        run("actual.json", sys.executable, "protocol_1_3.py")
    else:
        run("controls.json", sys.executable, "protocol_1_3.py")
        for reference in ["controls.json","recorded/controls.json"]:
            if json.loads((out/"controls.json").read_bytes()) != json.loads(Path(reference).read_bytes()):
                raise SystemExit("Public control mismatch")
        run("actual.json", sys.executable, "baseline_1_3.py")
elif manifest["id"] == "1.4":
    run("actual.json", sys.executable, "check_architecture.py")
    if json.loads((out/"history.json").read_bytes()) != json.loads(Path("recorded/history.json").read_bytes()):
        raise SystemExit("Revision history changed")
elif manifest["id"] == "2.1":
    run("actual.json",sys.executable,"check_temporal_schema.py")
    if json.loads((out/"inputs.json").read_bytes()) != json.loads(Path("recorded/inputs.json").read_bytes()):
        raise SystemExit("Temporal inputs changed")
elif manifest["id"] == "2.2":
    run("actual.json",sys.executable,"check_composition.py")
    if json.loads((out/"flows.json").read_bytes()) != json.loads(Path("recorded/flows.json").read_bytes()):
        raise SystemExit("Composed history changed")
else:
    raise SystemExit("Unrecognized package")
def load(path):
    return json.loads(path.read_text(encoding="utf8"))

actual = load(out / "actual.json")
if actual != load(Path("expected.json")) or actual != load(Path("recorded/actual.json")):
    raise SystemExit("Output mismatch. Compare actual.json with expected.json.")
print("PASS WBS", manifest["id"])
