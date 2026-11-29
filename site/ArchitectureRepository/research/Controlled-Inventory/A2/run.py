"""Operator-only source forwarding and artifact capture for acquisition A2."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
from urllib.request import urlopen

RUN = Path(__file__).resolve().parent
REPO = next(parent for parent in RUN.parents if (parent / "IntellectusRuntime").is_dir())
source_path = RUN.parent / "Reference/app.py"
spec = importlib.util.spec_from_file_location(
    "expression", REPO / "IntellectusRuntime/investigation/express-mission.py")
expression = importlib.util.module_from_spec(spec)
spec.loader.exec_module(expression)
transport = expression.transport

TASK = """Systematically acquire semantic knowledge directly from the supplied reference source.
1. Independently identify the application's flows.
2. Examine how each flow affects shared state.
3. Investigate relationships and dependencies between flows.
4. Identify invariants that remain true across sequences of operations.
5. Investigate temporal constraints, failure conditions, boundary conditions, and state preservation obligations.
6. Assign each semantic assertion a stable unique identifier and cite its supporting source evidence.
7. Distinguish established assertions, hypotheses, contradictions, and unknowns.
8. Retain the acquired knowledge in a structured JSON object.

Use only the source. Connect assertions by identifier where useful, and explain the evidence for assertions spanning multiple flows. Separate what the source establishes from what remains uncertain. Return one JSON object without surrounding prose. Do not generate application code."""

with urlopen("http://127.0.0.1:8000/v1/models", timeout=5) as response:
    server = json.load(response)
model, = [entry for entry in server["data"] if entry["id"] == transport.MODEL]
if (model.get("context_length"), model.get("max_model_len")) != (16384, 16384):
    raise RuntimeError("Expected the existing 16384-token context")
raw_source = source_path.read_bytes()
transport.write(RUN / "Serving-Configuration.json", server)
request = {**transport.CONFIG, "max_tokens": 16384, "messages": [
    {"role": "system", "content": TASK},
    {"role": "user", "content": json.dumps({"reference": "Reference/app.py",
                                           "source": raw_source.decode("utf-8-sig")})},
]}
transport.write(RUN / "Request.json", request)
transport.write(RUN / "Freeze.json", {
    "source": "Reference/app.py", "source_sha256": hashlib.sha256(raw_source).hexdigest(),
    "request_sha256": hashlib.sha256((RUN / "Request.json").read_bytes()).hexdigest(),
    "context_tokens": 16384, "gpu_cap": "existing cap retained without change", "endpoint": transport.URL,
})
transport.RUN = RUN.parent
transport.model(RUN.name)
response = json.loads((RUN / "Response.json").read_text(encoding="utf-8"))
status = {"done": response["done"], "finish_reason": response["finish_reason"],
          "elapsed_seconds": response["seconds"], "usage": response["usage"],
          "error": response.get("error"), "knowledge_artifact": None}
try:
    if not response["done"] or response["finish_reason"] != "stop":
        raise ValueError("Acquisition response incomplete")
    text = response["text"].strip()
    block = re.fullmatch(r"```(?:json)?[^\S\n]*\n(.*?)\n```", text, re.DOTALL | re.IGNORECASE)
    if not block and not text.startswith("{"):
        blocks = re.findall(r"(?ms)^```json[^\S\n]*\n(.*?)^```[^\S\n]*$", text)
        if len(blocks) == 1:
            text = blocks[0]
    elif block:
        text = block.group(1)
    knowledge = json.loads(text)
    if not isinstance(knowledge, dict):
        raise ValueError("Expected a JSON object")
    with (RUN / "Acquired-Knowledge.json").open("x", encoding="utf-8") as handle:
        handle.write(text)
    status["knowledge_artifact"] = "Acquired-Knowledge.json"
except ValueError as error:
    status["serialization_error"] = str(error)
status["source_unchanged"] = hashlib.sha256(source_path.read_bytes()).hexdigest() == hashlib.sha256(raw_source).hexdigest()
transport.write(RUN / "Operational-Results.json", status)
transport.write(RUN / "Artifact-Hashes.json", {
    path.name: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in sorted(RUN.iterdir()) if path.is_file()
})
print(json.dumps(status), flush=True)

