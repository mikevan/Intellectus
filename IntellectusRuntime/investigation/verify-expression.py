"""Independently evaluate generated applications using fresh behavioral witnesses."""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CASE = ROOT / "site/ArchitectureRepository/research/Application-Mission/Semantic-Expression"
condition = sys.argv[1]
directory = CASE / condition
source = directory / "app.py"
checks, evidence = {}, []
error = None

try:
    with tempfile.TemporaryDirectory(dir=ROOT / ".git/cu1-research", prefix="expression-") as temp:
        work = Path(temp)
        workspace = work / "workspace"
        workspace.mkdir()
        home = work / ".home"
        home.mkdir()
        env = {k: os.environ[k] for k in ("SystemRoot", "PATH", "PATHEXT") if k in os.environ}
        env.update(HOME=str(home), USERPROFILE=str(home), APPDATA=str(home),
                   LOCALAPPDATA=str(home), TEMP=temp, TMP=temp, PYTHONUTF8="1")
        def call(op, **data):
            query = {"op": op, **data}
            process = subprocess.run([sys.executable, "-B", str(source)], cwd=work,
                                     env=env, input=json.dumps(query), text=True, encoding="utf-8",
                                     capture_output=True, timeout=10)
            evidence.append({"request": query, "exit": process.returncode, "stdout": process.stdout,
                             "stderr": process.stderr})
            if process.returncode:
                raise ValueError(f"{op} exited {process.returncode}")
            result = json.loads(process.stdout)
            if not result.get("ok"):
                raise ValueError(f"{op} returned {result}")
            return result

        included = workspace / "draft.txt"
        excluded = workspace / "local.txt"
        included.write_bytes(b"copper\n")
        excluded.write_bytes(b"private first\n")
        call("exclude", path="local.txt")
        first = call("record", label="orchard")["id"]
        included.write_bytes(b"indigo\n")
        excluded.write_bytes(b"private later\n")
        second = call("record", label="terrace")["id"]
        hist = call("history")["records"]
        refs = {item["id"]: item["label"] for item in hist}
        checks["durable_distinct_references"] = (first != second and refs ==
                                                {first: "orchard", second: "terrace"})
        before = (included.read_bytes(), excluded.read_bytes())
        changed = call("compare", first=first, second=second)["changes"]
        checks["distinct_record_change"] = changed.get("draft.txt") == {
            "before": "copper\n", "after": "indigo\n"}
        checks["policy_changes_comparison_scope"] = "local.txt" not in changed
        checks["same_record_control"] = not call("compare", first=first, second=first)["changes"]
        checks["comparison_preserves_measured_files_and_history"] = (
            before == (included.read_bytes(), excluded.read_bytes()) and call("history")["records"] == hist)
        if condition == "Synthesis":
            before_inspection = call("inspect")["added"]
            transient = workspace / "transient.txt"
            transient.write_bytes(b"new unrecorded bytes\n")
            after_inspection = call("inspect")["added"]
            checks["live_addition_contrast"] = ("transient.txt" not in before_inspection
                                                and "transient.txt" in after_inspection)
            checks["live_inspection_preserves_state"] = (
                transient.read_bytes() == b"new unrecorded bytes\n"
                and before == (included.read_bytes(), excluded.read_bytes())
                and call("history")["records"] == hist)
            transient.unlink()
        call("apply", id=first)
        checks["apply_earlier_exact_bytes"] = included.read_bytes() == b"copper\n"
        checks["policy_preserves_live_bytes_on_application"] = excluded.read_bytes() == b"private later\n"
        checks["application_retains_history"] = call("history")["records"] == hist
except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
    error = str(exc)

metrics = None
if source.is_file():
    try:
        text = source.read_text(encoding="utf-8")
        tree = ast.parse(text)
        nodes = list(ast.walk(tree))
        metrics = {"sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                   "source_lines": len(text.splitlines()),
                   "functions": sum(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) for node in nodes),
                   "control_constructs": sum(isinstance(node, (ast.If, ast.IfExp, ast.For, ast.While,
                                                                 ast.Try, ast.Match, ast.BoolOp))
                                             for node in nodes)}
    except (SyntaxError, UnicodeError) as exc:
        error = str(exc)
total = 10 if condition == "Synthesis" else 8
result = {"condition": condition, "passed": sum(checks.values()), "total": total,
          "checks": checks, "error": error, "metrics": metrics, "observations": evidence}
with (directory / "Verification.json").open("x", encoding="utf-8") as handle:
    json.dump(result, handle, indent=2)
print(result["passed"], "/", total, error, flush=True)

