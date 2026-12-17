"""Freeze one reviewed public replay. Existing versions are never replaced."""
from pathlib import Path
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile

repo = Path(__file__).resolve().parents[2]
here = Path(__file__).parent.resolve()
evidence = repo / "site/ArchitectureRepository/evidence"
item, version = sys.argv[1:]
folder = evidence / ("wbs-" + item)
folder.mkdir(exist_ok=True)
archive = folder / f"wbs-{item}-{version}.zip"
if archive.exists():
    raise SystemExit("Use a new version")
work = Path(tempfile.mkdtemp(prefix="wbs-record-"))
print(work, flush=True)
logs = work / "recorded"
logs.mkdir()
def copy(src, name):
    dest = work / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)

def capture(name, *cmd):
    with (logs/name).open("wb") as stdout, (logs/(name+".stderr")).open("wb") as stderr:
        subprocess.run(cmd, cwd=work, env=env, stdout=stdout, stderr=stderr, check=True)

env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", WBS_LOG_DIR=str(logs),
           INTELLECTUS_MONOREPO=str(work), INTELLECTUS_UNDERSTANDING=str(work/"Understanding"))
copy(here/"verify.py", "verify.py")
instructions = "Use Python 3.14.2 with assertions enabled."
if item == "1.1":
    instructions += """
Install Node 22.23.2 and npm 10.9.8. Ensure python and node are on PATH.
From the extracted folder run
cd Understanding
npm ci --ignore-scripts --no-audit --no-fund
cd ..
Use npm.cmd in Windows PowerShell. This requires the npm registry or a populated cache."""
    u = repo / "Understanding"
    for group in ["dist", "corpora", "scripts", "frozen-*", "research/knowledge"]:
        for directory in u.glob(group):
            for f in directory.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc" and f.name != "protocol_1_3.py":
                    copy(f, f.relative_to(repo))
    for path in ["docs/p0-controls.json", "docs/p0-controls-2.json", "package.json", "package-lock.json", "tsconfig.json",
                 "research/native-semantic/test_application_council.mjs",
                 "research/native-semantic/compile_graph.py", "research/native-semantic/test_compiler.py",
                 "research/native-semantic/fixtures/bounded-inventory.json",
                 "research/weekend-spikes/flow_experience.py", "research/weekend-spikes/test_flow_experience.py"]:
        copy(u/path, "Understanding/"+path)
    for group in ("src/Understanding", "test/Understanding"):
        for path in (repo/group).rglob("*"):
            if path.is_file():
                copy(path, path.relative_to(repo))
    for path in ["tools/project.cjs", "Understanding/tsconfig.test.json", "IntellectusRuntime/bridge.mjs", "test/qualification/bridge.test.mjs"]:
        copy(repo/path, path)
    copy(folder/"revision.json", "expected.json")
    subprocess.run(["npm.cmd" if os.name=="nt" else "npm","ci","--offline","--ignore-scripts","--no-audit","--no-fund"], cwd=work/"Understanding",check=True)
    capture("baseline.txt",sys.executable,"Understanding/scripts/baseline_1_1.py")
    capture("actual.json","node","Understanding/scripts/trace_1_1.mjs")
elif item == "1.2":
    for file in ["library.py","library.json"]:
        copy(here/file,file)
    copy(here/"library-expected.json","expected.json")
    capture("actual.json",sys.executable,"library.py")
elif item == "1.3":
    copy(repo/"Understanding/scripts/protocol_1_3.py","protocol_1_3.py")
    if version == "v1":
        copy(folder/"controls.json","expected.json")
        capture("actual.json",sys.executable,"protocol_1_3.py")
    else:
        for file in ["baseline_1_3.py","allocate_1_3.py","public.json","development.json","limits.json"]:
            copy(here/file,file)
        copy(here/"baseline-expected.json","expected.json")
        copy(folder/"controls.json","controls.json")
        capture("controls.json",sys.executable,"protocol_1_3.py")
        capture("actual.json",sys.executable,"baseline_1_3.py")
        instructions += "\nPublic replay needs no private files. Authorized allocation audit only: python allocate_1_3.py verify PATH_TO_PRIVATE_FOLDER"
elif item == "1.4":
    for file in ["architecture.py", "check_architecture.py", "packet.json", "plan.csv"]:
        copy(here/file, file)
    copy(here/"architecture-expected.json", "expected.json")
    capture("actual.json",sys.executable,"check_architecture.py")
elif item == "2.1":
    source = repo/"Understanding/research/native-semantic"
    for file in ["temporal_schema.py", "check_temporal_schema.py", "temporal-library.json",
                 "temporal-trace.json", "temporal-cases.json"]:
        copy(source/file, file)
    copy(here/"packet.json", "packet.json")
    copy(source/"temporal-expected.json", "expected.json")
    capture("actual.json", sys.executable, "check_temporal_schema.py")
elif item == "2.2":
    source = repo/"Understanding/research/native-semantic"
    for file in ["temporal_schema.py", "temporal-library.json", "composition.py",
                 "check_composition.py", "composition-plan.json"]:
        copy(source/file, file)
    copy(here/"packet.json", "packet.json")
    copy(source/"composition-expected.json", "expected.json")
    capture("actual.json",sys.executable,"check_composition.py")
else:
    raise ValueError(item)
if json.loads((logs/"actual.json").read_bytes()) != json.loads((work/"expected.json").read_bytes()):
    raise ValueError("Output differs from reference")
(work/"README.txt").write_text(f"""WBS {item} {version} | Public synthetic replay
Recorded on {platform.system()} {platform.machine()} with Python {platform.python_version()}.
{instructions}
Run python verify.py in the extracted folder. Success prints PASS WBS {item}.
The verifier checks SHA-256 hashes, creates a fresh run directory, and compares
actual.json to expected.json and recorded/actual.json. Logs retain stderr.
Keep the original archive and report its hash with any discrepancy.
Recorded outputs are local reference runs. Independent review remains open.
""",encoding="utf8")
files = sorted(f for f in work.rglob("*") if f.is_file() and "node_modules" not in f.parts)
manifest = dict(id=item,version=version,files={f.relative_to(work).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr("manifest.json",json.dumps(manifest,indent=2))
    for f in files:
        z.write(f,f.relative_to(work))
print(archive.name,hashlib.sha256(archive.read_bytes()).hexdigest())
