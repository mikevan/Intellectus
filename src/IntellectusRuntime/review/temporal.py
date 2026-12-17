"""Run the existing Temporal service in an isolated, local-only Karaf base."""
from hashlib import sha256
import json
import os
from pathlib import Path
from queue import Queue
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
GSON = HERE.parents[2]/".intellectus-local/tools/gson-2.11.0.jar"


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def evidence(events, requires_authority):
    packet = {"case":"tool","unit":"call","scope":["host"],"evidence":{e:e for e in ("request","authority","dispatch")}}
    ops = {}
    for key, before, after in [("request","idle","requested"), ("authority","requested","authorized"),
                               ("dispatch","authorized" if requires_authority else "requested","eligible")]:
        ops[key] = {"parties":["host"],"pre":before,"uses":{"session":1},"throw":{},
                    "return":[{"through":1440,"post":after}],"evidence":key}
    schema = {"case":"tool","unit":"call","version":"temporal/1","packet":digest(packet),
              "source":"DECLARED","initial":{"host":"idle"},"resources":{"session":1},"operations":ops}
    trace = {"schema":digest(schema),"events":[],"final":{"host":"eligible"}}
    state = "idle"
    for i, event in enumerate(events):
        after = ops[event]["return"][0]["post"]
        trace["events"].append(dict(id=str(i),party="host",operation=event,start=i,end=i+1,
                                    before=state,after=after,outcome="return",exception=None,evidence=event))
        state = after
    return dict(packet=packet,schema=schema,trace=trace)


def compile_service(home, base):
    if sha256(GSON.read_bytes()).hexdigest() != "57928d6e5a6edeb2abd3770a8f95ba44dce45f3b23b7a9dc2b309c581552a78b":
        raise ValueError("Gson checksum mismatch")
    cp = os.pathsep.join([str(home/"lib/boot/*"), str(GSON), str(base/"api")])
    jars = []
    for kind, headers in [
        ("api",['Export-Package: com.intellectus.api;version="0.3.0"']),
        ("semantic",["Bundle-Activator: com.intellectus.semantic.Activator","Intellectus-Engine: temporal",
                      "Import-Package: com.intellectus.api,org.osgi.framework,",
                      " com.google.gson,com.google.gson.stream"])]:
        dest = base/kind
        sources = list((HERE.parent/"java"/kind).rglob("*.java"))
        if kind == "api":
            sources.append(HERE/"TemporalHost.java")
        subprocess.run(["javac","--release","17","-encoding","UTF-8","-cp",cp,"-d",dest,*sources],
                       check=True, stdout=subprocess.DEVNULL)
        jars.append(base/(kind+".jar"))
        with ZipFile(jars[-1],"w") as jar:
            jar.writestr("META-INF/MANIFEST.MF","\r\n".join(["Manifest-Version: 1.0",
                "Bundle-ManifestVersion: 2","Bundle-SymbolicName: intellectus."+kind,*headers,"",""]))
            for item in (dest/"com").rglob("*.class"):
                jar.write(item,item.relative_to(dest))
    return jars


class Temporal:
    def __init__(self, home):
        self.base = TemporaryDirectory(prefix="intellectus-",ignore_cleanup_errors=True)
        base = Path(self.base.name)
        home = Path(home).resolve()
        (base/"etc").mkdir()
        for name in ("config.properties","jre.properties"):
            shutil.copy(home/"etc"/name,base/"etc"/name)
        for name in ("custom","system","startup"):
            (base/"etc"/(name+".properties")).touch()
        jars = compile_service(home,base)
        cp = os.pathsep.join((str(home/"lib/boot/*"),str(base/"api")))
        self.proc = subprocess.Popen(["java",f"-Dkaraf.home={home}",f"-Dkaraf.base={base}",
            f"-Dkaraf.data={base/'data'}",f"-Dkaraf.etc={base/'etc'}",f"-Dkaraf.instances={base/'instances'}",
            "-Dkaraf.startLocalConsole=false","-Dkaraf.startRemoteShell=false","-cp",cp,
            "TemporalHost",GSON,*jars],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf8")
        self.lines = Queue()
        Thread(target=self.read,daemon=True).start()
        if self.lines.get(timeout=40) != "READY":
            raise RuntimeError("Karaf did not start")

    def read(self):
        for line in self.proc.stdout:
            self.lines.put(line.strip())
        self.lines.put(None)

    def check(self, events, required):
        self.proc.stdin.write(json.dumps(evidence(events,required))+"\n")
        self.proc.stdin.flush()
        return json.loads(self.lines.get(timeout=10)) == {"host":"eligible"}

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.base.cleanup()
