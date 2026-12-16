import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def verify():
    for index in ("manifest.json", "methods.json"):
        hashes = json.loads(Path(index).read_bytes())
        if index == "manifest.json":
            hashes = hashes["files"]
        for name, digest in hashes.items():
            if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
                raise ValueError("Checksum mismatch: " + name)
    from replay import read, replay
    dest = Path(tempfile.mkdtemp(prefix="wbs73-")) / "results"
    print("New results:", dest, flush=True)
    replay(dest)
    for name in ("trace.json", "summary.json", "actual.json"):
        if read(dest / name) != read(Path("recorded") / name):
            raise ValueError("Difference in " + name)
    subprocess.run([sys.executable, "-B", "test_curriculum.py"], check=True)
    print("PASS WBS 7.3 public curriculum checks")


if __name__ == "__main__":
    verify()
