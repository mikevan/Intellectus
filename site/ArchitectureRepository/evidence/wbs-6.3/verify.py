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

from replay import read, replay

output = Path(tempfile.mkdtemp(prefix="wbs63-", dir=".")) / "results"
print("Replay directory", output, flush=True)
replay(output)
for name in ("actual", "traces", "scores", "summary"):
    if read(output / (name+".json")) != read("recorded/"+name+".json"):
        raise ValueError("Recorded evidence differs in " + name)
subprocess.run([sys.executable, "-B", "test_benchmark.py"], check=True)
print("PASS WBS 6.3 public rehearsal only")
