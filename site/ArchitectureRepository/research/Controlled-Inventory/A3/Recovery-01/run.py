"""Replay only the sealed A3 consolidation request."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
A3 = HERE.parent
ORIGINAL = A3 / "Run-01"
STAGE = ORIGINAL / "06-Consolidation"
spec = importlib.util.spec_from_file_location("a3_frozen", A3 / "run.py")
a3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a3)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


a3.CONTEXT = 32768
catalog = a3.catalog()
before = read(ORIGINAL / "Serving-Configuration.json")
old_model, = [model for model in before["data"] if model["id"] == a3.MODEL]
assert (old_model["context_length"], old_model["max_model_len"]) == (16384, 16384)
log_dir, = sorted(HERE.glob("Colibri-A3-Recovery-*"))
startup_log = log_dir / "stderr.log"
cap_lines = [line for line in startup_log.read_text(encoding="utf-8", errors="replace").splitlines()
             if re.search(r"COLI_VK_DEVICE_CAP_MB=3072\b", line)]
if not cap_lines:
    raise RuntimeError("No matching 3072 MiB cap confirmation in engine startup log")

original_path = STAGE / "Request.json"
recorded = read(STAGE / "Input-Hashes.json")
frozen = read(ORIGINAL / "Freeze.json")
a3.verify_source()
if digest(A3 / "run.py") != frozen["runner_sha256"] or digest(original_path) != recorded["request"]:
    raise RuntimeError("Frozen scaffold or request changed")
original = read(original_path)
packet = json.loads(original["messages"][1]["content"])
if len(packet["prior_colibri_artifacts"]) != 5:
    raise RuntimeError("Expected five predecessors")
for item in packet["prior_colibri_artifacts"]:
    stage = item["stage"]
    path = ORIGINAL / stage / "Acquired-Knowledge.json"
    if digest(path) != recorded["previous"][stage] or json.dumps(read(path)) != json.dumps(item["knowledge"]):
        raise RuntimeError(f"Predecessor mismatch: {stage}")
assert packet["source"] == a3.SOURCE.read_text(encoding="utf-8-sig")
assert original["max_tokens"] == 16384
request = {**original, "max_tokens": 32768}
changes = {key: {"original": original[key], "recovery": request[key]}
           for key in original if original[key] != request[key]}
assert set(changes) == {"max_tokens"}
a3.write(HERE / "Request.json", request)
a3.write(HERE / "Serving-Configuration.json", catalog)
a3.write(HERE / "Freeze.json", {
    "stage": "06-Consolidation", "original_request": "../Run-01/06-Consolidation/Request.json",
    "original_request_sha256": digest(original_path),
    "recovery_request_sha256": digest(HERE / "Request.json"), "request_differences": changes,
    "messages_identical": original["messages"] == request["messages"],
    "original_context": 16384, "recovery_context": 32768, "model": a3.MODEL,
    "gpu_device_cap_mib": 3072, "engine_cap_log": cap_lines,
    "engine_log": startup_log.relative_to(HERE).as_posix(),
    "launcher_sha256": digest(HERE / "Start-RecoveryColibri.ps1"),
    "frozen_runner_sha256": digest(A3 / "run.py"),
    "recovery_runner_sha256": digest(Path(__file__)),
    "source_sha256": recorded["source"], "predecessor_sha256": recorded["previous"],
})

outcome = a3.inference(HERE, request)
status = {key: value for key, value in outcome.items() if key != "text"}
status["stage"] = "06-Consolidation"
status["knowledge_artifact"] = None
try:
    if not outcome["done"] or outcome["finish_reason"] != "stop" or outcome.get("error"):
        raise ValueError("Incomplete or unsuccessful inference")
    text, serialization = a3.extract(outcome["text"])
    with (HERE / "Acquired-Knowledge.json").open("x", encoding="utf-8", newline="") as output:
        output.write(text)
    status.update(knowledge_artifact="Acquired-Knowledge.json", serialization=serialization)
except ValueError as error:
    status["serialization_error"] = str(error)
status["original_request_unchanged"] = digest(original_path) == recorded["request"]
status["predecessors_unchanged"] = all(
    digest(ORIGINAL / name / "Acquired-Knowledge.json") == value
    for name, value in recorded["previous"].items())
a3.write(HERE / "Operational-Results.json", status)
a3.write(HERE / "Artifact-Hashes.json", {
    path.relative_to(HERE).as_posix(): digest(path)
    for path in sorted(HERE.rglob("*")) if path.is_file()
})
print(json.dumps(status), flush=True)
raise SystemExit(0 if status["knowledge_artifact"] else 1)

