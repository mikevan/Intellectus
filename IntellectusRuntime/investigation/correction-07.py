"""Frozen sequential full-program corrections on the verified 16K server."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("correction", HERE / "correct-expression.py")
correction = importlib.util.module_from_spec(spec)
spec.loader.exec_module(correction)
transport = correction.transport
ORIGINAL = correction.ORIGINAL
RUN = ORIGINAL / "Correction-07"
START = {
    "Synthesis": ORIGINAL / "Correction-06-Context/Synthesis",
    "Reconstruction": ORIGINAL / "Correction-05-Indented/Reconstruction",
}
ORDER = tuple(START)


def read(path):
    return correction.read(path)


def freeze():
    with urlopen("http://127.0.0.1:8000/v1/models", timeout=5) as response:
        server = json.load(response)
    model, = [entry for entry in server["data"] if entry["id"] == transport.MODEL]
    if model.get("context_length") != 16384 or model.get("max_model_len") != 16384:
        raise RuntimeError("Expected a 16384-token context")
    RUN.mkdir()
    transport.write(RUN / "Serving-Configuration.json", server)
    paths = [Path(__file__), HERE / "verify-correction-07.py", HERE / "verify-correction.py",
             HERE / "verify-expression.py", ORIGINAL / "Acquisition/Mission-v3.json",
             ORIGINAL / "Acquisition/Preservation-Contract.md", RUN / "Serving-Configuration.json"]
    for condition, base in START.items():
        original = ORIGINAL / condition / "Request.json"
        previous = read(original)
        packet = json.loads(previous["messages"][1]["content"])
        verification = read(base / "Verification.json")
        if condition == "Synthesis":
            assert verification["checks"]["policy_preserves_live_bytes_on_application"] is False
            assert sum(verification["checks"].values()) == 9
            observation = {
                "condition": "A policy matched an excluded path before two states were recorded. The live bytes of that path changed between the records. Applying the earlier record failed the independent check that the excluded file still existed with its unchanged later bytes.",
                "expected": "The excluded file remains present with its later live bytes after applying the earlier record.",
                "previous_passed": [key for key, value in verification["checks"].items() if value],
                "previous_failed": "policy_preserves_live_bytes_on_application",
            }
        else:
            diagnostic = read(base / "Verification-Operation-Diagnostic.json")
            assert diagnostic["passed"] == diagnostic["total"] == 8
            observation = {
                "direct_first_request_and_response": verification["observations"][0],
                "separate_diagnostic": "All eight behavioral checks passed when the operation field was used instead. The contract requires op and direct verification will not use a field adapter.",
            }
            paths.append(base / "Verification-Operation-Diagnostic.json")
        content = {
            "unchanged_semantic_obligations": packet["obligations"],
            "external_interface": packet["interface"],
            "explicit_discriminator": correction.INTERFACE,
            "your_generated_source": (base / "app.py").read_text(encoding="utf-8"),
            "independent_counterexample": observation,
            "task": ("Reconcile your implementation with all established obligations, preserve previously "
                     "passing behavior, and choose the correction yourself. Avoid optimization or added "
                     "requirements. Return only the complete corrected executable Python program, plain "
                     "or in one Python code block. Keep effects within the disposable working directory."),
        }
        config = {key: value for key, value in previous.items() if key != "messages"}
        config["max_tokens"] = 8192
        target = RUN / condition
        target.mkdir()
        request = target / "Request.json"
        transport.write(request, {**config, "messages": [
            {"role": "system", "content": "You are Intellectus's expression specialist. Correct your generated implementation using independent evidence."},
            {"role": "user", "content": json.dumps(content)},
        ]})
        paths.extend([original, base / "app.py", base / "Verification.json", request])
    transport.write(RUN / "Freeze.json", {
        "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "gpu_memory_cap_gib": 3, "server_context": 16384, "order": ORDER,
        "source_boundary": "Only prior generated implementation, unchanged obligations, explicit wire contract and independent outcome evidence enter expression.",
    })


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "freeze":
        freeze()
    elif action in ORDER:
        if action == "Reconstruction" and not (RUN / "Synthesis/Verification.json").exists():
            raise RuntimeError("Evaluate synthesis before running reconstruction")
        correction.RUN = RUN
        correction.correct(action)
    else:
        raise SystemExit("Expected freeze, Synthesis, or Reconstruction")

