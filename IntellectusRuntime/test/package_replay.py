"""Package a completed, public synthetic Karaf run with its replay sources."""
from pathlib import Path
import json
import sys
import zipfile
from hashlib import sha256

root = Path(__file__).resolve().parents[2]
run = Path(sys.argv[1]).resolve()
evidence = root/"site/ArchitectureRepository/evidence"
dest = evidence/"karaf-0.3.0"
if len(sys.argv)>2:
    dest=Path(sys.argv[2])
dest.mkdir(exist_ok=True,parents=True)
files = {}


def add(pattern):
    for p in root.glob(pattern):
        if p.is_file():
            files[p.relative_to(root).as_posix()] = p.read_bytes()


for pattern in [".vscode/settings.json","IntellectusRuntime/java/**/*.java", "IntellectusRuntime/persistence/java/**/*.java",
                "IntellectusRuntime/java/semantic/observations.json", "IntellectusRuntime/bridge.mjs",
                "IntellectusRuntime/Build-KarafBundles.ps1", "IntellectusRuntime/README.md",
                "IntellectusRuntime/test/*.*","IntellectusRuntime/persistence/README.md",
                "Understanding/src/**/*.ts","Understanding/test/**/*.ts","Understanding/test/**/*.py","Understanding/test/**/*.json","Understanding/dist/test/**/*.js",
                "Understanding/docs/p0-controls*.json","Understanding/corpora/**/*","Understanding/frozen-*/**/*.ts",
                "Understanding/research/native-semantic/test_application_council.mjs",
                "DeepTest/vendor/tree-sitter-typescript.*","DeepTest/vendor/tree-sitter-javascript.*",
                "DeepTest/src/engine/density.ts","DeepTest/src/engine/types.ts","DeepTest/src/languages/typescript/structure.ts",
                "complexity/src/*.ts","Witness/src/instrument.ts","Witness/hooks/witness.cjs",
                "Understanding/package*.json","Understanding/dist/src/**/*.js",
                "Understanding/research/knowledge/*.mjs","Understanding/research/knowledge/fixtures/observe.*",
                "site/ArchitectureRepository/evidence/wbs-1.1/revision.json",
                "site/ArchitectureRepository/evidence/wbs-1.4/wbs-1.4-v2.zip",
                "site/ArchitectureRepository/evidence/wbs-2.1/wbs-2.1-v1.zip",
                "site/ArchitectureRepository/evidence/wbs-2.2/wbs-2.2-v1.zip"]:
    add(pattern)

for pattern in ["per-test/*.exec","karaf.exec","bundles/**/*.class","witness-*/*.trace.json"]:
    for p in run.glob(pattern):
        files["recorded/"+p.relative_to(run).as_posix()]=p.read_bytes()

for p in run.iterdir():
    if not p.is_file() or p.suffix not in (".in",".out",".json",".ndjson",".gogo",".tap",".log"):
        continue
    data=p.read_bytes()
    if p.suffix in (".log",".gogo",".tap"):
        text=data.decode("utf8",errors="replace")
        for prefix in [str(run.parent),run.parent.as_posix(),str(root),root.as_posix()]:
            text=text.replace(prefix,"<TEMP>")
        data=text.encode()
    files["recorded/"+p.name]=data

if sha256(files["recorded/trial.ndjson"]).hexdigest()!=json.loads(files["recorded/results.json"])["journal_sha256"]:
    raise ValueError("Journal mismatch")
files["verify.py"]=b'''from hashlib import sha256
from pathlib import Path
import json,subprocess,sys
for name,value in json.loads(Path("manifest.json").read_bytes()).items():
    if sha256(Path(name).read_bytes()).hexdigest()!=value:
        raise SystemExit("File changed: "+name)
print("Archive inputs verified")
if len(sys.argv)>1:
    subprocess.run([sys.executable,"IntellectusRuntime/test/karaf.py",sys.argv[1],"--measure"],check=True)
'''
files["manifest.json"]=json.dumps({k:sha256(v).hexdigest() for k,v in files.items()},indent=2).encode()
with zipfile.ZipFile(dest/"runtime-0.3.0.zip","x",zipfile.ZIP_DEFLATED) as z:
    for name,data in files.items():
        z.writestr(name,data)
for name in ["coverage.json","results.json","console.log","missing.out","restored.out","composition.out","composition.in","temporal.out","decision.out","council.out"]:
    (dest/name).write_bytes(files["recorded/"+name])
print(sha256((dest/"runtime-0.3.0.zip").read_bytes()).hexdigest())
