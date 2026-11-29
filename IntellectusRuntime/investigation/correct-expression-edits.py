"""Apply only exact source edits emitted by the expression specialist."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("correction", HERE / "correct-expression.py")
correction = importlib.util.module_from_spec(spec)
spec.loader.exec_module(correction)
transport = correction.transport
ORIGINAL = correction.ORIGINAL
RUN = ORIGINAL / "Correction-03-Edits"
TASK = ("Return only a compact JSON array of [old,new] literal source string edits. "
        "Use exact unique old substrings, applied in order. Fix the observed failures only. "
        "Keep all obligations and all previously passing behavior. No explanation.")


def freeze():
    RUN.mkdir()
    paths = [Path(__file__), HERE / "verify-correction-edits.py",
             correction.RUN / "Freeze.json", HERE / "verify-correction.py", HERE / "verify-expression.py"]
    for condition in ("Reconstruction", "Synthesis"):
        previous = correction.RUN / condition / "Request.json"
        request = correction.read(previous)
        packet = json.loads(request["messages"][1]["content"])
        observations = packet["counterexamples"]
        # Preserve the material measurements, drop escaped subprocess and absolute path details.
        packet["counterexamples"] = {
            "wire": "Frozen op request rejected; operation accepted in the diagnostic.",
            "actual": observations["observed"],
            "expected_hex": observations["expected_restored_hex"],
            "required_excluded": observations["expected_excluded_file"],
            "failed": observations["checks_failing"],
        }
        packet["task"] = TASK
        request["messages"][0]["content"] = "You are Intellectus's expression specialist. Correct your generated source."
        request["messages"][1]["content"] = json.dumps(packet, separators=(",", ":"))
        target = RUN / condition
        target.mkdir()
        transport.write(target / "Request.json", request)
        paths.extend([previous, target / "Request.json", ORIGINAL / condition / "app.py"])
    transport.write(RUN / "Freeze.json", {
        "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "gpu_memory_cap_gib": 3, "retained_obligations": True,
    })


def execute():
    frozen = correction.read(RUN / "Freeze.json")
    for path, digest in frozen["sha256"].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"Frozen content changed: {path}")
    transport.RUN = RUN
    for condition in ("Reconstruction", "Synthesis"):
        folder = RUN / condition
        transport.model(condition)
        response = correction.read(folder / "Response.json")
        result = {"applied": False, "edits": []}
        try:
            if response["finish_reason"] != "stop" or not response["done"]:
                raise ValueError("Incomplete edit response")
            text = response["text"].strip()
            if text.startswith("```") and text.endswith("```"):
                text = text.split("\n", 1)[1].removesuffix("```").strip()
            edits = json.loads(text)
            if not isinstance(edits, list) or not edits:
                raise ValueError("Expected nonempty edit array")
            source = (ORIGINAL / condition / "app.py").read_text(encoding="utf-8")
            for pair in edits:
                if (not isinstance(pair, list) or len(pair) != 2 or
                        not all(isinstance(item, str) for item in pair) or not pair[0] or source.count(pair[0]) != 1):
                    raise ValueError(f"Expected one exact match for edit: {pair!r}")
                source = source.replace(pair[0], pair[1], 1)
            compile(source, str(folder / "app.py"), "exec")
            with (folder / "app.py").open("x", encoding="utf-8") as output:
                output.write(source)
            result = {"applied": True, "edits": edits}
        except (ValueError, TypeError, SyntaxError) as error:
            result["error"] = str(error)
        transport.write(folder / "Edit-Application.json", result)
        print(condition, result, flush=True)


if __name__ == "__main__":
    {"freeze": freeze, "run": execute}[sys.argv[1]]()

