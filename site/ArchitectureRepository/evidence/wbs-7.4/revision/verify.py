import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

for name, digest in json.loads(Path("manifest.json").read_bytes())["files"].items():
    if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise ValueError("Checksum mismatch: "+name)

from regression import read, replay
from benchmark import summary

dest = Path(tempfile.mkdtemp(prefix="wbs74v2-")) / "results"
print("New results", dest, flush=True)
replay(dest)
for item in ("trace.json", "actual.json"):
    if read(dest/item) != read("recorded/"+item):
        raise ValueError("Recorded result mismatch: "+item)
raw = read("timings/samples.json")
if summary(raw) != read("timings/summary.json"):
    raise ValueError("Timing summary differs")
subprocess.run([sys.executable, "-B", "test_policy.py"], check=True)
print("PASS WBS 7.4 revision checks")
