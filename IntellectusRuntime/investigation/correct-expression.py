"""Run a source-preserving evidence-driven expression correction condition."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("expression", HERE / "express-mission.py")
expression = importlib.util.module_from_spec(spec)
spec.loader.exec_module(expression)
transport = expression.transport
ORIGINAL = expression.RUN
RUN = ORIGINAL / "Correction-01"
INTERFACE = (
    "Each request is one JSON object. The required operation discriminator is the string field op. "
    "For example, a history request is {\"op\":\"history\"}. Other fields are at the same JSON "
    "object level. The response is one JSON object with ok:true on success and the fields already "
    "specified by the original interface. Use op for every operation. No alternate field is required."
)
TASK = (
    "You are Intellectus's expression specialist. Revise your generated application using the "
    "independent observations and the explicit wire contract. Preserve all behavioral obligations. "
    "Choose corrections yourself. Avoid complexity optimization and new restrictions not required "
    "by evidence. Return only the complete revised executable Python source, plain or in one code block. "
    "Keep effects inside the disposable working directory."
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def freeze():
    RUN.mkdir()
    paths = [Path(__file__), HERE / "verify-expression.py", HERE / "verify-correction.py",
             ORIGINAL / "Freeze.json", ORIGINAL / "Acquisition/Mission-v3.json",
             ORIGINAL / "Acquisition/Preservation-Contract.md"]
    for condition in ("Reconstruction", "Synthesis"):
        original = ORIGINAL / condition
        dest = RUN / condition
        dest.mkdir()
        request = read(original / "Request.json")
        original_packet = json.loads(request["messages"][1]["content"])
        frozen = read(original / "Verification.json")
        diagnostic = read(original / "Verification-Complete-Diagnostic.json")
        counterexamples = {
            "frozen_first_request": frozen["observations"][0],
            "separate_diagnostic_field": "operation",
            "checks_already_passing": [key for key, value in diagnostic["checks"].items() if value],
            "checks_failing": [key for key, value in diagnostic["checks"].items() if not value],
            "observed": [row for row in diagnostic["observations"] if "restored_hex" in row],
            "expected_restored_hex": "636f707065720a",
            "expected_excluded_file": "present with unchanged live bytes",
        }
        packet = {"behavioral_obligations": original_packet["obligations"],
                  "original_external_interface": original_packet["interface"],
                  "explicit_json_contract": INTERFACE, "counterexamples": counterexamples,
                  "your_generated_source": (original / "app.py").read_text(encoding="utf-8"),
                  "task": TASK}
        request["messages"] = [
            {"role": "system", "content": "Revise your implementation from independently observed evidence."},
            {"role": "user", "content": json.dumps(packet)},
        ]
        target = dest / "Request.json"
        transport.write(target, request)
        paths.extend([target, *[original / name for name in ("Request.json", "app.py",
                      "Verification.json", "Verification-Complete-Diagnostic.json")]])
    transport.write(RUN / "Freeze.json", {
        "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "interface": INTERFACE, "gpu_memory_cap_gib": 3,
    })


def correct(condition):
    frozen = read(RUN / "Freeze.json")
    for name, expected in frozen["sha256"].items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Frozen correction input changed: {name}")
    transport.RUN = RUN
    transport.model(condition)
    directory = RUN / condition
    result = read(directory / "Response.json")
    source = result["text"].strip()
    if source.startswith("```") and source.endswith("```"):
        source = source.split("\n", 1)[1].removesuffix("```").strip()
    if result["done"] and source:
        with (directory / "app.py").open("x", encoding="utf-8") as output:
            output.write(source + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    else:
        for condition in ("Reconstruction", "Synthesis"):
            correct(condition)

