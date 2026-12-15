"""Check the archive and run all cases into a fresh directory."""
import hashlib
import tempfile
from pathlib import Path

import json

manifest = json.loads(Path("manifest.json").read_bytes())
for name, expected in manifest["files"].items():
    if hashlib.sha256(Path(name).read_bytes()).hexdigest() != expected:
        raise ValueError("Checksum mismatch for " + name)

from experiment import read, replay

output = Path(tempfile.mkdtemp(prefix="wbs55-", dir=".")) / "results"
print("Replay directory", output)
trace = replay(output)
if trace != read("recorded/trace.json") or read(output / "actual.json") != read("recorded/actual.json"):
    raise ValueError("Recorded evidence differs")
print("PASS WBS 5.5")
