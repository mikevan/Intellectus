"""Package a completed, public synthetic Karaf run with its replay sources."""
from pathlib import Path
import csv, io
import json
import sys
import zipfile
from hashlib import sha256

root = Path(__file__).resolve().parents[2]
run = Path(sys.argv[1]).resolve()
evidence = root/"site/ArchitectureRepository/evidence"
if len(sys.argv)!=4:
    raise SystemExit("Usage: package_replay.py KARAF_RUN DESTINATION COMPARISON_RUN")
dest = Path(sys.argv[2])
dest.mkdir(exist_ok=True,parents=True)
archive = dest/"wbs-4.4-v1.zip"
demo=root/".intellectus-local/demo44b"
receipt=json.loads((demo/"receipt.json").read_bytes())
if receipt['private'] or receipt['count']!=96 or (demo/'trees.out').read_bytes()!=(run/'trees.out').read_bytes():
    raise ValueError("Only the public development run may be packaged")
files = {}


def add(pattern):
    for p in root.glob(pattern):
        if p.is_file():
            files[p.relative_to(root).as_posix()] = p.read_bytes()


for pattern in ["Understanding/validation/limits.json","Understanding/validation/public.json",
                "Understanding/validation/development.json","Understanding/validation/interventions/reference.py",
                "Understanding/validation/interventions/intake.py",".vscode/settings.json","src/IntellectusRuntime/java/**/*.java", "test/qualification/persistence/java/**/*.java",
                "src/IntellectusRuntime/java/semantic/observations.json", "IntellectusRuntime/bridge.mjs",
                "IntellectusRuntime/Build-KarafBundles.ps1", "IntellectusRuntime/README.md",
                "test/qualification/*.*","test/qualification/java/**/*.java","tools/project.cjs","Understanding/tsconfig.test.json","test/qualification/persistence/README.md",
                "src/Understanding/**/*.ts","test/Understanding/**/*.ts","test/Understanding/**/*.py","test/Understanding/**/*.json","test/compiled/Understanding/**/*.js",
                "Understanding/docs/p0-controls*.json","Understanding/corpora/**/*","Understanding/frozen-*/**/*.ts",
                "Understanding/research/native-semantic/test_application_council.mjs",
                "DeepTest/vendor/tree-sitter-typescript.*","DeepTest/vendor/tree-sitter-javascript.*",
                "src/DeepTest/engine/density.ts","src/DeepTest/engine/types.ts","src/DeepTest/languages/typescript/structure.ts",
                "src/complexity/*.ts","src/Witness/instrument.ts","Witness/hooks/witness.cjs",
                "Understanding/package*.json","Understanding/dist/src/**/*.js",
                "Understanding/research/knowledge/*.mjs","Understanding/research/knowledge/pilot.*",
                "Understanding/scripts/compare*mbcc*","Understanding/dist/scripts/measure.js","Understanding/tsconfig.json",
                "Understanding/scripts/*.ts","Understanding/scripts/baseline_1_1.py",
                "Understanding/research/weekend-spikes/flow_experience.py",
                "Understanding/research/weekend-spikes/test_flow_experience.py",
                "Understanding/research/native-semantic/compile_graph.py",
                "Understanding/research/native-semantic/test_compiler.py",
                "Understanding/research/native-semantic/fixtures/bounded-inventory.json","Understanding/docs/experiment-log.md",
                "site/ArchitectureRepository/evidence/karaf-0.3.0/runtime-0.3.0.zip","Understanding/research/knowledge/fixtures/observe.*",
                "site/ArchitectureRepository/evidence/wbs-1.1/revision.json",
                "site/ArchitectureRepository/evidence/wbs-1.4/wbs-1.4-v2.zip",
                "site/ArchitectureRepository/evidence/wbs-2.1/wbs-2.1-v1.zip",
                "site/ArchitectureRepository/evidence/wbs-2.2/wbs-2.2-v1.zip"]:
    add(pattern)

for item in json.loads((run/'inventory.json').read_bytes())['archives']:
    add(f'site/ArchitectureRepository/evidence/wbs-{item}/wbs-{item}-v1.zip')

comparison = Path(sys.argv[3])
for name in ["current.json","original.json"]:
    files["recorded/comparison/"+name]=(comparison/name).read_bytes()
if files["recorded/comparison/current.json"] != files["recorded/comparison/original.json"]:
    raise ValueError("Behavioral comparison mismatch")
for log in (root/".intellectus-local/mbcc-logs").iterdir():
    if log.suffix in (".tap",".txt",".log"):
        files["recorded/suites/"+log.name]=log.read_bytes()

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
files['README.txt']=b"""WBS 4.4 public replay. Check hashes with python verify.py.
Use JDK 17, PowerShell 7, Python 3.10+, Node 22 and npm on Windows. Set JAVA_HOME.
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
python verify.py C:/path/to/apache-karaf-4.4.13.zip
For restricted replay add the authorized original 4.4 directory as a second argument.
Only the public development cases are included. The held-out summary is aggregate evidence.
"""
for name in ["queries.json","references.json","receipt.json","started.json","trees.in","trees.out",
             "trees.direct","predictions.json","summary.json","parties.csv","controls.txt"]:
    files["recorded/public/"+name]=(demo/name).read_bytes()
for name in ("commitment.json","held-out.json","restricted-manifest.json"):
    files["recorded/"+name]=(dest/name).read_bytes()
ref=json.loads((demo/"references.json").read_bytes())
pred=json.loads((demo/"predictions.json").read_bytes())
if len(ref)!=24 or len(pred)!=96 or any(r['family']['partition']!='development' for r in ref):
    raise ValueError("Unexpected evaluation data")
expected=[]
for r in ref:
    for variant in ("response-1","response-2","evidence-1","evidence-2"):
        options=r["variants"][variant]["options"]
        expected.append({k:{p:v["arrival"] for p,v in opt["outcomes"].items()} for k,opt in options.items()})
actual=[{k:{p:v["arrival"] for p,v in opt.items()} for k,opt in r["simulation"].items()} for r in pred]
if actual!=expected:
    raise ValueError("Development arrival mismatch")
files["expected.json"]=json.dumps(expected,sort_keys=True).encode()
files["recorded/actual.json"]=json.dumps(actual,sort_keys=True).encode()
files["verify.py"]=b'''from hashlib import sha256
from pathlib import Path
import json,subprocess,sys
for name,value in json.loads(Path("manifest.json").read_bytes())["files"].items():
    if sha256(Path(name).read_bytes()).hexdigest()!=value:
        raise SystemExit("File changed: "+name)
expected=json.loads(Path("expected.json").read_bytes())
for file in ("recorded/actual.json",):
    if json.loads(Path(file).read_bytes())!=expected: raise SystemExit(file)
print("Archive inputs and recorded results verified")
if len(sys.argv)>1:
    subprocess.run(["node","node_modules/typescript/bin/tsc"],cwd="Understanding",check=True)
    subprocess.run([sys.executable,"-B","Understanding/scripts/compare_mbcc.py","recorded/comparison"],check=True)
    subprocess.run([sys.executable,"-B","Understanding/scripts/baseline_1_1.py"],check=True)
    for corpus in ["ir0-typescript","radon-python","toml-python"]:
        result=subprocess.check_output(["node","dist/scripts/measure.js","corpora/"+corpus+"/src"],cwd="Understanding")
        if b"reproduces " not in result:
            raise SystemExit("Corpus mismatch: "+corpus)
    subprocess.run([sys.executable,"-B","test/qualification/replay44.py",*sys.argv[1:]],check=True)
    print("PASS WBS 4.4")
'''
files["manifest.json"]=json.dumps(dict(id='4.4',version='v1',files={k:sha256(v).hexdigest() for k,v in files.items()}),indent=2).encode()
with zipfile.ZipFile(archive,"x",zipfile.ZIP_DEFLATED) as z:
    for name,data in files.items():
        z.writestr(name,data)
summary = {}
for scope in ["java","understanding","knowledge","bridge"]:
    report = json.loads(files["recorded/"+scope+".json"])
    metrics = report["summary"]
    summary[scope] = {k:metrics[k] for k in ["coveredLines","executableLines","coveragePercent","scoredLines","densityPassRate","coverageOk","densityPassRateOk"]}
    summary[scope]["passingLines"] = sum(f["passingLines"] for f in report["files"])
(dest/"coverage.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
for name in ["results.json","inventory.json","console.log"]:
    (dest/name).write_bytes(files["recorded/"+name])
for name in ["parties.csv","summary.json","trees.out","trees.in","controls.txt"]:
    (dest/name).write_bytes(files["recorded/public/"+name])
print(sha256((archive).read_bytes()).hexdigest())
