import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESEARCH = ROOT / "site/ArchitectureRepository/research"
DATA = RESEARCH / "Application-Mission"
spec = importlib.util.spec_from_file_location(
    "cu2_transport", RESEARCH / "Compositional-Understanding/CU-2/run_cu2.py")
transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)
RUN = DATA / "Autonomous-02"

TASK = (
    "Synthesize a provisional observed mission from the verified flows. Cite flow IDs for "
    "each clause. Explain their dependency and collective effect, give observable preservation "
    "obligations, state unexplored behavior and distinguish it from author intent. Give an "
    "observation that could invalidate each mission clause. Avoid prescribing software "
    "implementation or making claims about untested capabilities. Output concise JSON "
    "with mission, relationships, obligations, unexplored, and falsifiers."
)


def prepare():
    manifest = {}
    system = transport.SKILL.read_text(encoding="utf-8").split("---", 2)[2].strip()
    system = system.rsplit("\n\nReturn JSON", 1)[0] + "\n\nUse the targeted response format in the task."
    for subject in transport.SOURCES:
        target = RUN / subject
        paths = [DATA / "Autonomous-01" / f"{subject}-Flow-V2.json",
                 RUN / f"{subject}-Contrast-V2.json"]
        flow_records = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
        if any(record["status"] != "verified-in-scope" for record in flow_records):
            raise RuntimeError(f"Insufficient qualified flows for {subject}")
        flows = [{
            "id": f"F{index}", "obligation": record["obligation"], "scope": record["scope"],
            "checks": [check["passed"] for check in record["verification"]],
            "depends_on": ["F1"] if index == 2 else [],
            "evidence_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        } for index, (record, path) in enumerate(zip(flow_records, paths), 1)]
        packet = {"flows": flows, "qualification": "bounded observations only", "task": TASK}
        target.mkdir()
        transport.write(target / "Request.json", {**transport.CONFIG, "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(packet)},
        ]})
        for path in [*paths, target / "Request.json"]:
            manifest[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest[str(transport.SKILL)] = hashlib.sha256(transport.SKILL.read_bytes()).hexdigest()
    manifest[str(Path(__file__))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    transport.write(RUN / "Mission-Freeze.json", {"sha256": manifest, "gpu_cap_gib": 3})


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        prepare()
    else:
        manifest = json.loads((RUN / "Mission-Freeze.json").read_text(encoding="utf-8"))
        for path, digest in manifest["sha256"].items():
            if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
                raise RuntimeError(f"Frozen evidence changed: {path}")
        transport.RUN = RUN
        for subject in transport.SOURCES:
            transport.model(subject)


