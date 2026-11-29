"""Expose generated-source slices and apply model-selected line edits."""
import ast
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
RUN = ORIGINAL / "Correction-04-Sliced"


def locations(source):
    tree = ast.parse(source)
    definitions = {node.name: node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    selected = {
        node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "operation" for target in node.targets)
    }
    pending = [name for name in definitions if name in {"apply", "op_apply"}]
    done = set()
    while pending:
        name = pending.pop()
        if name in done:
            continue
        done.add(name)
        node = definitions[name]
        selected.update(range(node.lineno, node.end_lineno + 1))
        pending.extend(call.func.id for call in ast.walk(node)
                       if isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                       and call.func.id in definitions and call.func.id not in done)
    lines = source.splitlines()
    return {number: lines[number - 1] for number in sorted(selected) if lines[number - 1].strip()}


def freeze():
    RUN.mkdir()
    paths = [Path(__file__), HERE / "verify-correction-sliced.py",
             HERE / "verify-correction.py", HERE / "verify-expression.py"]
    for condition in ("Reconstruction", "Synthesis"):
        initial = correction.RUN / condition / "Request.json"
        request = correction.read(initial)
        original = ORIGINAL / condition / "app.py"
        earlier = json.loads(request["messages"][1]["content"])
        evidence = earlier["counterexamples"]
        packet = {"unchanged_obligations": earlier["behavioral_obligations"],
                  "required_request_field": "op",
                  "counterexamples": {
                      "wire": "op was rejected; operation was accepted in a diagnostic",
                      "actual": evidence["observed"],
                      "expected_restored_hex": evidence["expected_restored_hex"],
                      "expected_excluded_file": evidence["expected_excluded_file"],
                  },
                  "source_lines": locations(original.read_text(encoding="utf-8")),
                  "task": ("Correct these independently observed failures. Return only a compact JSON "
                           "array of [line_number, replacement_line] edits. Keep indentation and preserve "
                           "passing behavior. Use only shown line numbers. A replacement can contain "
                           "multiple lines. Do not repeat source or explain. Choose your own corrections.")}
        request["messages"][1]["content"] = json.dumps(packet, separators=(",", ":"))
        target = RUN / condition
        target.mkdir()
        transport.write(target / "Request.json", request)
        paths.extend([initial, original, target / "Request.json"])
    transport.write(RUN / "Freeze.json", {
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
        "gpu_memory_cap_gib": 3,
    })


def execute():
    manifest = correction.read(RUN / "Freeze.json")
    for path, digest in manifest["sha256"].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"Frozen input changed: {path}")
    transport.RUN = RUN
    for condition in ("Reconstruction", "Synthesis"):
        folder = RUN / condition
        transport.model(condition)
        response = correction.read(folder / "Response.json")
        result = {"applied": False}
        try:
            if not response["done"] or response["finish_reason"] != "stop":
                raise ValueError("Incomplete edit response")
            text = response["text"].strip()
            if text.startswith("```") and text.endswith("```"):
                text = text.split("\n", 1)[1].removesuffix("```").strip()
            edits = json.loads(text)
            original = (ORIGINAL / condition / "app.py").read_text(encoding="utf-8")
            permitted = locations(original)
            lines = original.splitlines()
            used = set()
            if not isinstance(edits, list) or not edits:
                raise ValueError("Expected a nonempty edit array")
            for number, replacement in edits:
                if type(number) is not int or number not in permitted or number in used or not isinstance(replacement, str):
                    raise ValueError(f"Invalid edit at line {number!r}")
                used.add(number)
                lines[number - 1] = replacement
            source = "\n".join(lines) + "\n"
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

