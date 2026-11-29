"""Request a targeted revision of a retained provisional mission."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mission", HERE / "synthesize-mission.py")
mission = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mission)
transport = mission.transport
PREVIOUS = mission.RUN
RUN = PREVIOUS.parent / "Autonomous-03"
TASK = (
    "Revise only the part of the retained provisional mission affected by the new qualified flow. "
    "Classify the effect as extension, refinement, contradiction or unresolved, and state which "
    "prior obligations remain. Cite F3 and relevant earlier flow IDs. Distinguish the repeated "
    "checks from the single boundary probe. State an observable falsifier and remaining unknowns. "
    "Do not infer implementation mechanisms from outcomes. Caching and live-state comparison "
    "remain unsupported unless independently checked. Return compact JSON with disposition, "
    "mission_delta, retained, obligations, scope, falsifiers and unresolved."
)


def freeze():
    system = transport.SKILL.read_text(encoding="utf-8").split("---", 2)[2].strip()
    system = system.rsplit("\n\nReturn JSON", 1)[0] + "\n\nUse the targeted response format in the task."
    prior = PREVIOUS / "Mission-v1.json"
    paths = [Path(__file__), HERE / "discover-application.py", prior, transport.SKILL]
    for subject in transport.SOURCES:
        original = PREVIOUS / subject / "Request.json"
        new = RUN / f"{subject}-Apply.json"
        evidence = json.loads(new.read_text())
        if evidence["status"] != "verified-in-scope":
            raise RuntimeError(f"No F3 qualified for {subject}")
        boundary = evidence["second_recording_omitted"]
        packet = {
            "retained_mission": json.loads(prior.read_text()),
            "earlier_flows": json.loads(json.loads(original.read_text())["messages"][1]["content"])["flows"],
            "new_flow": {"id": "F3", "scope": evidence["scope"], "obligation": evidence["obligation"],
                         "verification": [trial["passed"] for trial in evidence["verification"]],
                         "relates_to": evidence["relates_to"]},
            "single_boundary_observation": {"condition": "second recording omitted",
                                            "status": boundary["status"],
                                            "changed_user_bytes": boundary["changed_user_bytes"],
                                            "diagnostic": boundary["stderr"]},
            "task": TASK,
        }
        folder = RUN / subject
        folder.mkdir()
        request = folder / "Request.json"
        transport.write(request, {**transport.CONFIG, "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(packet)},
        ]})
        paths.extend((new, original, request))
    transport.write(RUN / "Revision-Freeze.json", {
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
        "gpu_memory_cap_gib": 3,
    })


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    else:
        saved = json.loads((RUN / "Revision-Freeze.json").read_text())
        for path, expected in saved["sha256"].items():
            if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
                raise RuntimeError(f"Frozen content changed: {path}")
        transport.RUN = RUN
        for subject in transport.SOURCES:
            transport.model(subject)

