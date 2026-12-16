"""Verify the public files, replay the fixture and check observations."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

manifest = json.loads(Path("manifest.json").read_bytes())
for name, expected in manifest["files"].items():
    if hashlib.sha256(Path(name).read_bytes()).hexdigest() != expected:
        raise ValueError("Checksum mismatch for " + name)

from experiment import read, replay

output = Path(tempfile.mkdtemp(prefix="wbs62-", dir=".")) / "results"
print("Replay directory", output, flush=True)
if replay(output) != read("recorded/trace.json"):
    raise ValueError("Recorded trace differs")
if read(output / "actual.json") != read("recorded/actual.json"):
    raise ValueError("Recorded comparison differs")
subprocess.run([sys.executable, "-B", "test_policies.py"], check=True)
print("PASS WBS 6.2")
