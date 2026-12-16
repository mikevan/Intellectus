import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

for name, digest in json.loads(Path("manifest.json").read_bytes())["files"].items():
    if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise ValueError("Archive mismatch: " + name)

from replay import read, replay

for group in read("sources.json").values():
    for name, digest in group["members"].items():
        tag = "72" if "cases.json" in group["members"] else "73"
        path = Path(name if name.endswith(".py") else tag+"-"+name.replace("/", "-"))
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Source mismatch: " + name)
with zipfile.ZipFile("reviewer.zip") as z:
    for name in ("worksheet.csv","reviewer.txt"):
        if z.read(name) != Path(name).read_bytes():
            raise ValueError("Reviewer packet mismatch")
dest = Path(tempfile.mkdtemp(prefix="wbs74-")) / "results"
print("New results", dest, flush=True)
replay(dest)
for name in ("actual.json","probes.json","summary.json"):
    if read(dest/name) != read("recorded/"+name):
        raise ValueError("Unexpected change in "+name)
subprocess.run([sys.executable,"-B","test_audit.py"],check=True)
print("PASS WBS 7.4 technical replay only. Seven differences reproduced. Independent review pending.")
