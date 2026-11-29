import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
COMPOSITION = RESEARCH / "Compositional-Understanding"
CU3 = COMPOSITION / "CU-3/Run-01"
spec = importlib.util.spec_from_file_location("cu2", COMPOSITION / "CU-2/run_cu2.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

STRUCTURED = {
    "shared": [
        {"id": "R1", "when": {"successful_recordings": 2, "bytes_differ": True},
         "then": {"identifiable_states": 2}, "evidence": "CU-1 intact workflows"},
        {"id": "R2", "activity": "select earlier record", "depends_on": ["R1"],
         "when": {"recorded_states": 2, "live_state_matches_latest": True, "options": "default"},
         "then": {"note_bytes": "earlier", "extra_file_recorded_only_later": "removed"},
         "evidence": "CU-1 and CU-2"},
        {"id": "R3", "activity": "observe history", "depends_on": ["R1", "R2"],
         "when": ["tested successful earlier selection", "tested second-selection outcomes"],
         "then": {"listed_identifiers": 2, "order": "unchanged"}, "evidence": "CU-2"},
    ],
    "profiles": [
        {"id": "K", "depends_on": ["R2", "R3"],
         "when": {"workflow": "tested two-record", "selection": "immediate second", "options": "default"},
         "then": {"selection": "success", "note": "later", "extra": "recreated"},
         "limits": {"arbitrary_sequences": "unverified", "omission_test_never_recorded_extra": "survived"},
         "evidence": "CU-1 omission; CU-2 round trip"},
        {"id": "M", "depends_on": ["R2", "R3"],
         "when": {"options": "default", "after": "earlier selection",
                  "comparison": {"left": "live file contents", "operator": "differ",
                                 "right": "contents of latest recorded state"}},
         "then": {"subsequent_selection": "refused", "live_bytes": "preserved",
                  "listed_identifiers": "preserved"},
         "limits": {"alternate_options": "outside CU-2",
                    "matching_bytes_distinct_identifier": "outside CU-2"},
         "evidence": "CU-1 omission; CU-2 round trip; executable default guard"},
    ],
}
FOCUSED = """Use the qualified relationships as premises. Investigate only their open question.
Consider two fresh cases. Record A, B, C with distinct identifiers and differing adjacent note bytes.
In match, C has A's bytes. In different, C has different bytes. After recording C, select A then B
with default options and no edits. Predict the second selection for K and M in both cases.
Explain what the pair distinguishes. Identify one relationship the pair would leave unresolved
and a concrete observation to discriminate it, if supported. Distinguish evidence from hypothesis.
Do not regenerate the model or infer intent. Reply in a compact JSON object with predictions
(K and M, each with match and different values success, failure, or unresolved),
explanation, and open_question. Cite premise IDs in the explanation."""

def freeze():
    original = CU3 / "Conceptual/Request.json"
    request = json.loads(original.read_text(encoding="utf-8"))
    b = json.loads(original.read_text(encoding="utf-8"))
    packet = json.loads(b["messages"][1]["content"])
    packet["evidence"] = {**STRUCTURED, **{key: packet["evidence"][key]
                                        for key in ("open_question", "boundaries")}}
    b["messages"][1]["content"] = json.dumps(packet)
    c = json.loads(json.dumps(b))
    system = request["messages"][0]["content"]
    c["messages"][0]["content"] = system.rsplit("\n\nReturn JSON", 1)[0] + (
        "\n\nFor this targeted comparison use the response format specified in the task.")
    c["messages"][1]["content"] = json.dumps({**packet, "task": FOCUSED})
    for key, value in zip("ABC", (request, b, c)):
        folder = HERE / key
        folder.mkdir()
        if key == "A":
            shutil.copyfile(original, folder / "Request.json")
        else:
            runner.write(folder / "Request.json", value)
        runner.write(folder / "Evidence.json", json.loads(value["messages"][1]["content"])["evidence"])
    shutil.copyfile(runner.SKILL, HERE / "Frozen-Skill.md")
    sources = [Path(__file__), HERE / "Protocol.md", HERE / "Frozen-Skill.md",
               HERE / "Intellectus-Prompt-Audit-CU2-CU3.md", original,
               CU3 / "Verification.json", CU3 / "ReadOnly.json", CU3 / "Writable.json",
               COMPOSITION / "CU-2/run_cu2.py",
               *[HERE / key / name for key in "ABC" for name in ("Request.json", "Evidence.json")]]
    runner.write(HERE / "Freeze.json", {
        "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        "gpu_cap_gib": 3, "settings": {k: v for k, v in request.items() if k != "messages"},
        "endpoint": runner.URL, "order": list("ABC"),
    })

if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    else:
        manifest = json.loads((HERE / "Freeze.json").read_text(encoding="utf-8"))
        for path, digest in manifest["sha256"].items():
            if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
                raise RuntimeError(f"Frozen material changed: {path}")
        runner.RUN = HERE
        for condition in "ABC":
            runner.model(condition)

