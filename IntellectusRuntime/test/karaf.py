"""Offline Karaf integration test. All output is retained in a new directory."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "IntellectusRuntime"
EVIDENCE = ROOT / "site/ArchitectureRepository/evidence"


def read(path):
    return json.loads(path.read_bytes())


def fixtures():
    with zipfile.ZipFile(EVIDENCE/"wbs-2.1/wbs-2.1-v1.zip") as z:
        temporal = json.loads(z.read("recorded/inputs.json"))
        expected = json.loads(z.read("expected.json"))
    with zipfile.ZipFile(EVIDENCE/"wbs-2.2/wbs-2.2-v1.zip") as z:
        flows = json.loads(z.read("recorded/flows.json"))
        schema = json.loads(z.read("temporal-library.json"))
        packet = json.loads(z.read("packet.json"))
    composition = {k:dict(v["input"],schema=schema,packet=packet) for k,v in flows.items()}
    trace = read(EVIDENCE/"wbs-1.1/revision.json")
    candidates = [trace[k]["original"]["candidate"] for k in ("initial","revised")]
    with zipfile.ZipFile(EVIDENCE/"wbs-1.4/wbs-1.4-v2.zip") as z:
        original,revision = json.loads(z.read("recorded/history.json"))
        decisions = json.loads(z.read("expected.json"))
    inputs = {"linked":dict(original=original, revision=revision)}
    outputs = {"linked":{k:decisions[k] for k in ("choices","linked")}}
    for path, value, error in decisions["rejections"]:
        changed=deepcopy(revision)
        *fields,key=path.split(".")
        target=changed
        for field in fields:
            target=target[field]
        target[key]=value
        inputs[path]=dict(original=original,revision=changed)
        outputs[path]=error
    return {"temporal":(temporal,expected), "decision":(inputs,outputs),
            "composition":(composition,{k:v.get("output",v.get("error")) for k,v in flows.items()}),
            "council":({"repair":{"candidates":candidates},"empty":{"candidates":[]}},
                       {"repair":{"initial":trace["initial"],"revisions":[trace["revised"]]},"empty":"invalid candidates"})}


def write_inputs(work, fixtures):
    for engine,(cases,expected) in fixtures.items():
        if list(cases) != list(expected): raise ValueError(engine+" ordering")
        (work/f"{engine}.in").write_text("".join(json.dumps(case)+"\n" for case in cases.values()),encoding="utf8")
        (work/f"{engine}.expected.json").write_text(json.dumps(expected,indent=2),encoding="utf8")
    original=(work/"composition.in").read_text().splitlines()[0]+"\n"
    for name in ("missing","restored","stopped","restarted"):
        (work/f"{name}.in").write_text(original,encoding="utf8")


    first=(work/"causal.in").read_bytes().splitlines(keepends=True)[0]
    for name in ("absent","back"):
        (work/f"{name}.in").write_bytes(first)
    (work/"independent.in").write_text(original,encoding="utf8")


def commands(work, bundles):
    encode = []
    for language,source in [("python","def f(x): return x"),("typescript","function f(x:number){return x;}")]:
        output = subprocess.check_output(["node",RUNTIME/"bridge.mjs",language,ROOT/"Understanding"],
                                         input=source.encode())
        (work/f"{language}.json").write_bytes(output)
        encode.append(f"intellectus:assertEncode {language} '{source}' {sha256(output).hexdigest()}")
    script = [
        f"feature:repo-add '{(bundles/'features.xml').as_uri()}'",
        "feature:install intellectus-core", "intellectus:engines",
        "intellectus:assertAdapters none",
        "feature:install intellectus-runtime", "intellectus:engines",
        "intellectus:assertAdapters python,typescript",
        *encode, "feature:install intellectus-journal-probe","knowledge:learn",
        "bundle:stop intellectus.linguistic.python","intellectus:assertAdapters typescript","bundle:stop intellectus.store","bundle:start intellectus.store","knowledge:recall",
        "bundle:start intellectus.linguistic.python","intellectus:assertAdapters python,typescript","knowledge:compare",encode[0],
        "intellectus:replay temporal temporal","intellectus:replay composition composition",
        "intellectus:replay council council","intellectus:replay decision decision",
        "intellectus:replay causal causal",
        "bundle:stop intellectus.causal","intellectus:engines","intellectus:replay causal absent",
        "intellectus:replay composition independent",
        "bundle:start intellectus.causal","intellectus:engines","intellectus:replay causal back",
        "bundle:stop intellectus.temporal","intellectus:engines","intellectus:replay composition missing",
        "bundle:start intellectus.temporal","intellectus:engines","intellectus:replay composition restored",
        "bundle:stop intellectus.composition","intellectus:engines","intellectus:replay composition stopped",
        "bundle:start intellectus.composition","intellectus:engines","intellectus:replay composition restarted",
    ]
    path=work/"qualification.gogo"
    path.write_text("\n".join(script)+"\n",encoding="utf8")
    return f"shell:source '{path.as_uri()}'\nsystem:shutdown -f\n"


def launch(work, home, bundles):
    config=home/"etc/org.apache.karaf.features.cfg"
    config.write_text(re.sub(r"(?m)^[ \t]*(ssh|management)/4\.4\.13,.*\n", "",config.read_text()),encoding="utf8")
    # No SSH, JMX or remote client. Only this disposable installation is changed.
    env=dict(os.environ)
    for key in list(env):
        if key.startswith("KARAF_"):
            del env[key]
    env["KARAF_OPTS"] = f'"-Dintellectus.root={ROOT}" "-Dintellectus.replay={work}" -Dkaraf.startRemoteShell=false'
    if os.environ.get("INTELLECTUS_JACOCO"):
        agent = Path(os.environ["INTELLECTUS_JACOCO"]).resolve()
        env["KARAF_OPTS"] += f' "-javaagent:{agent}=includes=com.intellectus.*,sessionid=karaf,destfile={work}/karaf.exec"'
    cmd=[str(home/"bin/karaf.bat"),"client"] if os.name=="nt" else ["sh",str(home/"bin/karaf"),"client"]
    with (work/"console.log").open("wb") as log:
        subprocess.run(cmd, input=commands(work,bundles).encode(),stdout=log,stderr=subprocess.STDOUT,
                       cwd=home,env=env,timeout=240,check=True)


def check(work,cases):
    log=(work/"console.log").read_text(encoding="utf8",errors="replace")
    log=re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", log)
    def require(condition, message):
        if not condition:
            raise RuntimeError(f"{message}. See {work}")
    require("Error executing command" not in log,"Karaf command failed")
    summary={}
    for engine,(requests,expected) in cases.items():
        lines=(work/f"{engine}.out").read_text(encoding="utf8").splitlines()
        require(len(lines)==len(requests)==len(expected),engine+" count")
        for name,line in zip(requests,lines):
            status,_,value=line.partition(" ")
            reference=expected[name]
            if isinstance(reference,str):
                require(status=="REJECT" and value==reference,name+" rejection: "+line[:100])
            else:
                require(status=="OK" and json.loads(value)==reference,name+" output: "+line[:100])
        summary[engine]=len(lines)
    for test,reason in [("missing","Temporal validation unavailable"),("stopped","Inactive service: composition")]:
        require((work/f"{test}.out").read_text().strip()=="UNAVAILABLE "+reason, test)
    for test in ["restored","restarted"]:
        require((work/f"{test}.out").read_bytes()==(work/"composition.out").read_bytes().splitlines(keepends=True)[0],test)
    require((work/"absent.out").read_text().strip()=="UNAVAILABLE Inactive service: causal","causal absent")
    for test,engine in [("back","causal"),("independent","composition")]:
        require((work/f"{test}.out").read_bytes()==(work/f"{engine}.out").read_bytes().splitlines(keepends=True)[0],test)
    old="composition,council,decision,temporal"
    all_engines="causal,"+old
    engines=re.findall(r"ENGINES ([a-z,]+)",log)
    require(engines==["none",all_engines,old,all_engines,"causal,composition,council,decision",all_engines,"causal,council,decision,temporal",all_engines],str(engines))
    adapters=re.findall(r"INTELLECTUS_PASS adapters ([a-z,]+)",log)
    require(adapters==["none","python,typescript","typescript","python,typescript"],str(adapters))
    require(re.findall(r"INTELLECTUS_PASS encode ([a-z]+)",log)==["python","typescript","python"],"encoder parity")
    hashes=re.findall(r"journalHash=([0-9a-f]{64})",log)
    require(len(hashes)==3 and len(set(hashes))==1,"journal persistence")
    journals=list((work/"apache-karaf-4.4.13/data").rglob("trial.ndjson"))
    require(len(journals)==1 and sha256(journals[0].read_bytes()).hexdigest()==hashes[0],"stored journal")
    (work/"trial.ndjson").write_bytes(journals[0].read_bytes())
    summary.update(encoding_checks=3,registry=engines,adapters=adapters,journal_sha256=hashes[0],restart_checks=6)
    (work/"results.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
    print("PASS",summary)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("karaf_zip",type=Path)
    parser.add_argument("--bundles",type=Path)
    parser.add_argument("--measure",action="store_true")
    args=parser.parse_args()
    if args.measure:
        from dependencies import prepare
        if args.bundles:
            parser.error("Measurement requires a fresh build")
        if sha256(args.karaf_zip.read_bytes()).hexdigest()!="b0afa5b7af1388f8f5be35bb5d6a82ad8c70c699347193590f7242781c295756":
            raise ValueError("Karaf checksum mismatch")
        os.environ["INTELLECTUS_JACOCO"]=str(prepare()[1])
    work=Path(tempfile.mkdtemp(prefix="intellectus-"))
    print(work,flush=True)
    with zipfile.ZipFile(args.karaf_zip) as z:
        z.extractall(work)
    home=work/"apache-karaf-4.4.13"
    bundles=args.bundles.resolve() if args.bundles else work/"bundles"
    if not args.bundles:
        subprocess.run(["pwsh","-NoProfile","-File",RUNTIME/"Build-KarafBundles.ps1",
                        "-OsgiJar",home/"lib/boot/osgi.core-8.0.0.jar","-OutputDirectory",bundles],check=True)
    import experiments
    cases=experiments.extend(EVIDENCE, fixtures())
    index=dict(archives=experiments.PINS,cases={k:list(v[0]) for k,v in cases.items()})
    (work/'inventory.json').write_text(json.dumps(index,indent=2),encoding='utf8')
    write_inputs(work,cases)
    launch(work,home,bundles)
    check(work,cases)
    if args.measure:
        subprocess.run([sys.executable,"-B",RUNTIME/"test/measure.py",work],check=True)
        for engine, (_, expected) in cases.items():
            if read(work/(engine+'.direct.json')) != expected:
                raise ValueError('Direct results: '+engine)
        recorded = ROOT/"recorded/coverage.json"
        if recorded.exists():
            for key in ["inventory","results","coverage","java-lines","tests","understanding","knowledge","bridge","java"]:
                if read(work/(key+".json"))!=read(recorded.parent/(key+".json")):
                    raise ValueError("Replay differs: "+key)
            print("Matched recorded coverage and per-line test attribution")


if __name__ == "__main__":
    main()
