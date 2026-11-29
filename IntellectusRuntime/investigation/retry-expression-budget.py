"""Repeat only truncated correction responses with a larger token budget."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("correction", HERE / "correct-expression.py")
correction = importlib.util.module_from_spec(spec)
spec.loader.exec_module(correction)
INITIAL = correction.RUN
RUN = INITIAL.with_name("Correction-02-Budget")


def freeze():
    RUN.mkdir()
    paths = [Path(__file__), HERE / "verify-correction-budget.py", INITIAL / "Freeze.json"]
    selected = []
    for condition in ("Reconstruction", "Synthesis"):
        previous = INITIAL / condition
        response = correction.read(previous / "Response.json")
        if response["finish_reason"] != "length":
            continue
        request = correction.read(previous / "Request.json")
        request["max_tokens"] = 8192
        target = RUN / condition
        target.mkdir()
        correction.transport.write(target / "Request.json", request)
        selected.append(condition)
        paths.extend([previous / "Request.json", previous / "Response.json", target / "Request.json"])
    correction.transport.write(RUN / "Freeze.json", {
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
        "conditions": selected, "changed_variable": {"max_tokens": [4096, 8192]},
        "gpu_memory_cap_gib": 3,
    })


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    else:
        correction.RUN = RUN
        for selected in correction.read(RUN / "Freeze.json")["conditions"]:
            correction.correct(selected)


