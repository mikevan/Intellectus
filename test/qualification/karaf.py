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


    probe=fixtures["simulation"][0]["harmful/allowed-241/fallback"]
    for name in ("sim-stopped","sim-restored","sim-causal","sim-temporal","sim-composition"):
        (work/f"{name}.in").write_text(json.dumps(probe)+"\n",encoding="utf8")
    batch=(work/"alternatives.in").read_bytes().splitlines(keepends=True)[0]
    for name in ("alt-stopped","alt-restored","alt-causal","alt-simulation","alt-temporal","alt-composition"):
        (work/f"{name}.in").write_bytes(batch)
    read=fixtures["outcomes"][0]["read/matched"]
    for suffix in ("stopped","back","store","recall","offline","blocked","absent"):
        probe=read
        if suffix=="blocked": probe=dict(fixtures["outcomes"][0]["matched"],id="blocked")
        if suffix=="absent": probe=dict(read,id="blocked")
        (work/f"outcome-{suffix}.in").write_text(json.dumps(probe)+chr(10),encoding="utf8")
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
        "intellectus:replay causal causal","intellectus:replay simulation simulation",
        "intellectus:replay alternatives alternatives",
        "intellectus:replay outcomes outcomes",
        "bundle:stop intellectus.outcomes","intellectus:engines","intellectus:replay outcomes outcome-stopped",
        "bundle:start intellectus.outcomes","intellectus:engines","intellectus:replay outcomes outcome-back",
        "bundle:stop intellectus.store","intellectus:replay outcomes outcome-store",
        "bundle:start intellectus.store","intellectus:replay outcomes outcome-recall",
        "bundle:stop intellectus.alternatives","intellectus:engines","intellectus:replay alternatives alt-stopped",
        "intellectus:replay outcomes outcome-offline","intellectus:replay outcomes outcome-blocked",
        "intellectus:replay outcomes outcome-absent",
        "bundle:start intellectus.alternatives","intellectus:engines","intellectus:replay alternatives alt-restored",
        "bundle:stop intellectus.simulation","intellectus:engines","intellectus:replay simulation sim-stopped",
        "intellectus:replay alternatives alt-simulation",
        "bundle:start intellectus.simulation","intellectus:engines","intellectus:replay simulation sim-restored",
        "bundle:stop intellectus.causal","intellectus:engines","intellectus:replay causal absent",
        "intellectus:replay alternatives alt-causal",
        "intellectus:replay simulation sim-causal",
        "intellectus:replay composition independent",
        "bundle:start intellectus.causal","intellectus:engines","intellectus:replay causal back",
        "bundle:stop intellectus.temporal","intellectus:engines","intellectus:replay composition missing",
        "intellectus:replay alternatives alt-temporal",
        "intellectus:replay simulation sim-temporal",
        "bundle:start intellectus.temporal","intellectus:engines","intellectus:replay composition restored",
        "bundle:stop intellectus.composition","intellectus:engines","intellectus:replay composition stopped",
        "intellectus:replay alternatives alt-composition",
        "intellectus:replay simulation sim-composition",
        "bundle:start intellectus.composition","intellectus:engines","intellectus:replay composition restarted",
    ]
    if (work/"trees.in").exists():
        script.append("intellectus:replay simulation trees")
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
    for suffix, reason in [('stopped','Inactive service: simulation'),('causal','causal unavailable'),
                           ('composition','composition unavailable'),('temporal','Temporal validation unavailable')]:
        require((work/f'sim-{suffix}.out').read_text().strip() == 'UNAVAILABLE '+reason, suffix)
    index=list(cases['simulation'][0]).index('harmful/allowed-241/fallback')
    require((work/'sim-restored.out').read_bytes()==(work/'simulation.out').read_bytes().splitlines(keepends=True)[index],
            'simulation restart')
    for suffix, reason in [('stopped','Inactive service: alternatives'),('simulation','simulation unavailable'),
                           ('causal','causal unavailable'),('composition','composition unavailable'),
                           ('temporal','Temporal validation unavailable')]:
        require((work/f'alt-{suffix}.out').read_text().strip() == 'UNAVAILABLE '+reason, 'alternatives '+suffix)
    require((work/'alt-restored.out').read_bytes()==(work/'alternatives.out').read_bytes().splitlines(keepends=True)[0],
            'alternatives restart')
    saved=(work/"outcomes.out").read_bytes().splitlines(keepends=True)[0]
    for suffix in ("back","recall","offline"):
        require((work/f"outcome-{suffix}.out").read_bytes()==saved,"record "+suffix)
    for suffix, status in [("stopped","UNAVAILABLE Inactive service: outcomes"),
                           ("store","UNAVAILABLE store unavailable"),
                           ("blocked","UNAVAILABLE alternatives unavailable"),
                           ("absent","REJECT missing record")]:
        require((work/f"outcome-{suffix}.out").read_text().strip()==status,"record "+suffix)
    all_engines=','.join(sorted(cases))
    expected_registry=['none',all_engines]
    for missing in ('outcomes','alternatives','simulation','causal','temporal','composition'):
        expected_registry.extend([','.join(sorted(set(cases)-{missing})), all_engines])
    engines=re.findall(r"ENGINES ([a-z,]+)",log)
    require(engines==expected_registry,str(engines))
    adapters=re.findall(r"INTELLECTUS_PASS adapters ([a-z,]+)",log)
    require(adapters==["none","python,typescript","typescript","python,typescript"],str(adapters))
    require(re.findall(r"INTELLECTUS_PASS encode ([a-z]+)",log)==["python","typescript","python"],"encoder parity")
    hashes=re.findall(r"journalHash=([0-9a-f]{64})",log)
    require(len(hashes)==3 and len(set(hashes))==1,"journal persistence")
    journals=list((work/"apache-karaf-4.4.13/data").rglob("trial.ndjson"))
    require(len(journals)==1 and sha256(journals[0].read_bytes()).hexdigest()==hashes[0],"stored journal")
    (work/"trial.ndjson").write_bytes(journals[0].read_bytes())
    summary.update(encoding_checks=3,registry=engines,adapters=adapters,journal_sha256=hashes[0],restart_checks=12)
    (work/"results.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
    print("PASS",summary)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("karaf_zip",type=Path)
    parser.add_argument("--bundles",type=Path)
    parser.add_argument("--measure",action="store_true")
    parser.add_argument("--trees",type=Path,help="Frozen 4.4 experiment directory")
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
        subprocess.run(["pwsh","-NoProfile","-File",RUNTIME/"Build-KarafBundles.ps1","-IncludeProbes",
                        "-OsgiJar",home/"lib/boot/osgi.core-8.0.0.jar","-OutputDirectory",bundles],check=True)
    import experiments
    cases=experiments.extend(EVIDENCE, fixtures())
    index=dict(archives=experiments.PINS,cases={k:list(v[0]) for k,v in cases.items()})
    (work/'inventory.json').write_text(json.dumps(index,indent=2),encoding='utf8')
    write_inputs(work,cases)
    if args.trees:
        import validation44
        validation44.inputs(args.trees,work)
    launch(work,home,bundles)
    if args.trees:
        validation44.collect(args.trees,work)
    check(work,cases)
    if args.measure:
        subprocess.run([sys.executable,"-B",ROOT/"test/qualification/measure.py",work],check=True)
        for engine, (_, expected) in cases.items():
            if read(work/(engine+'.direct.json')) != expected:
                raise ValueError('Direct results: '+engine)
        recorded = ROOT/"recorded/coverage.json"
        if recorded.exists():
            for key in ["inventory","results","coverage","java-lines","tests","understanding","knowledge","bridge","java"]:
                if read(work/(key+".json"))!=read(recorded.parent/(key+".json")):
                    raise ValueError("Replay differs: "+key)
            for name in ["outcomes.in","outcomes.out","outcomes.direct.json","outcomes.expected.json"]:
                if (work/name).read_bytes() != (recorded.parent/name).read_bytes():
                    raise ValueError("Outcome replay differs: "+name)
            print("Matched recorded coverage and per-line test attribution")


if __name__ == "__main__":
    main()
