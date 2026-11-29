"""Repeat the frozen full-source synthesis correction with larger server context."""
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
PREVIOUS = correction.RUN.with_name("Correction-02-Budget")
RUN = PREVIOUS.with_name("Correction-06-Context")
CONDITION = "Synthesis"


def freeze():
    target = RUN / CONDITION
    target.mkdir(parents=True)
    request = PREVIOUS / CONDITION / "Request.json"
    (target / "Request.json").write_bytes(request.read_bytes())
    paths = [Path(__file__), HERE / "correct-expression.py", HERE / "verify-expression.py",
             PREVIOUS / "Freeze.json", request, PREVIOUS / CONDITION / "Response.json",
             target / "Request.json"]
    correction.transport.write(RUN / "Freeze.json", {
        "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "changed_variable": {"server_context_tokens": [4096, 16384]},
        "request_unchanged": True, "gpu_memory_cap_gib": 3,
    })


def run():
    with urlopen("http://127.0.0.1:8000/v1/models", timeout=5) as response:
        models = json.load(response)
    model = next(m for m in models["data"] if m["id"] == "intellectus-qwen36")
    if model.get("context_length") != 16384:
        raise RuntimeError(f"Expected 16384-token context; observed {model.get('context_length')}")
    correction.transport.write(RUN / "Serving-Configuration.json", models)
    correction.RUN = RUN
    correction.correct(CONDITION)
    result = correction.read(RUN / CONDITION / "Response.json")
    if result.get("finish_reason") != "stop":
        raise RuntimeError(f"No complete response: {result.get('finish_reason')}")
    source = RUN / CONDITION / "app.py"
    compile(source.read_text(encoding="utf-8"), str(source), "exec")
    verifier = HERE / "verify-expression.py"
    code = verifier.read_text(encoding="utf-8")
    code = code.replace('Application-Mission/Semantic-Expression"',
                        'Application-Mission/Semantic-Expression/Correction-06-Context"')
    code = code.replace('dir=ROOT / ".git/cu1-research", ', '')
    code = code.replace('excluded.read_bytes() == b"private later\\n"',
                        '(excluded.is_file() and excluded.read_bytes() == b"private later\\n")')
    sys.argv[1] = CONDITION
    exec(compile(code, str(verifier), "exec"), {"__file__": str(verifier)})


if __name__ == "__main__":
    {"freeze": freeze, "run": run}[sys.argv[1]]()
