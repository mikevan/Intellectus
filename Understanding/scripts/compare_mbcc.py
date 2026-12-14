"""Compare the frozen 0.3.0 build with the compiled checkout on identical input."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import subprocess
import tempfile
import zipfile

root = Path(__file__).resolve().parents[1]
archive = root.parent / "site/ArchitectureRepository/evidence/karaf-0.3.0/runtime-0.3.0.zip"
digest = "724f462194e70966c75b0cb6a5967a75fce3a11853d2c24f70bddcad9625444b"

def run(build, output):
    subprocess.run(["node", "scripts/compare-mbcc.mjs", build, output], cwd=root, check=True)
    return json.loads(output.read_bytes())

def compare():
    if sha256(archive.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected baseline archive")
    out = Path(tempfile.mkdtemp(prefix="mbcc-comparison-"))
    print(out,flush=True)
    with tempfile.TemporaryDirectory(dir=root) as folder, zipfile.ZipFile(archive) as z:
        for path in z.namelist():
            if path.startswith("Understanding/dist/src/") and path.endswith(".js"):
                z.extract(path,folder)
        original = run(Path(folder)/"Understanding/dist/src",out/"original.json")
    current = run(root/"dist/src",out/"current.json")
    for key, expected in original.items():
        if current[key] != expected:
            changed = [k for k,v in expected["outputs"].items() if current[key]["outputs"][k]!=v] if key!="paths" else ["paths"]
            raise ValueError(f"{key} mismatch in {changed}")
        print(key, len(expected) if key=="paths" else expected["functions"], "matched")
    if len(sys.argv)>1:
        for name in ["current.json","original.json"]:
            recorded=Path(sys.argv[1])/name
            if recorded.read_bytes()!=(out/name).read_bytes():
                raise ValueError("Different recorded comparison "+name)
    print("PASS", sha256((out/"current.json").read_bytes()).hexdigest())

if __name__ == "__main__":
    compare()
