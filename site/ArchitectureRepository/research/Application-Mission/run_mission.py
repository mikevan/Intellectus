import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
COMP = HERE.parent / "Compositional-Understanding"
sys.path.insert(0, str(COMP))
from acquire import ROOT, SOURCES
from run_cu1 import CONFIG, SKILL, write

spec = importlib.util.spec_from_file_location("cu2", COMP / "CU-2/run_cu2.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
RUN = HERE / "Run-02"
TRACE = """
import json, os, sys
from pathlib import Path
root = Path(os.environ["PYTHONPATH"])
seen = set()
def tracer(frame, event, arg):
    if event == "call":
        return tracer if frame.f_code.co_filename.startswith(str(root)) else None
    if event == "line":
        seen.add((Path(frame.f_code.co_filename).relative_to(root).as_posix(), frame.f_lineno))
    return tracer
sys.settrace(tracer)
try:
    if sys.argv[1] == "KeepSafe":
        from keepsafe.cli import main
    else:
        from mvs.cli import main
    sys.argv = [sys.argv[1], *sys.argv[2:]]
    main()
finally:
    sys.settrace(None)
    Path(os.environ["AM_TRACE"]).write_text(json.dumps(sorted(seen)), encoding="utf-8")
"""
FLOW = {
    "F1": {"starts": "A new disposable workspace contains a note. The note changes and a second file is added.",
           "accomplishes": "Preserve both distinct states under distinct persistent identifiers.",
           "constraint": "Both recordings complete. M requires prior initialization.",
           "relates": "Supplies durable states to F2 and F3.",
           "obligation": "After separate invocations, both recorded identifiers remain discoverable."},
    "F2": {"starts": "Two recorded states differ in note bytes and one file was added.",
           "accomplishes": "Expose differences between recorded states without changing live bytes or recorded identifiers.",
           "constraint": "Both identifiers resolve.",
           "relates": "Uses F1 and provides evidence to select a target for F3.",
           "obligation": "Report the changed note and added file without altering workspace data or listed history."},
    "F3": {"starts": "The workspace matches the second recorded state and the earlier identifier is selected.",
           "accomplishes": "Apply the earlier state's recorded content while retaining history.",
           "constraint": "Tested default options and writable synthetic files. Successful admission and actual write completion are separate.",
           "relates": "Uses F1 and complements F2.",
           "obligation": "Restore the earlier note bytes, remove the later recorded extra file, and retain both identifiers."},
}
SPECIFIC = {
    "KeepSafe": {"F4": {"starts": "A workspace has one recorded note; live note changes and an unrecorded file is introduced.",
        "accomplishes": "Recover the recorded note while retaining the never-recorded file.",
        "constraint": "Tested default selection and a previously unrecorded path.",
        "relates": "Refines which files F3 can affect.",
        "obligation": "Restore the note while preserving the never-recorded file's exact bytes."},
        "F5": {"starts": "An exclusion is configured before recording two states.",
        "accomplishes": "Leave excluded bytes outside the tested comparison and restoration.",
        "constraint": "Explicit file pattern in a disposable workspace.",
        "relates": "Restricts the recording scope of F1 and downstream F2 and F3.",
        "obligation": "An excluded file is absent from the historical comparison and keeps its latest live bytes after restoration."}},
    "MVS": {"F4": {"starts": "A workspace has one recorded note; live note changes and an unrecorded file is introduced.",
        "accomplishes": "Refuse default restoration and preserve the pending workspace changes.",
        "constraint": "Live tracked state differs from the latest recorded state.",
        "relates": "Adds a condition to F3. F5 can expose the discrepancy.",
        "obligation": "Signal failure while preserving both live files and recorded history."},
        "F5": {"starts": "A recorded state initially matches the workspace, then live bytes change.",
        "accomplishes": "Distinguish recorded-history integrity from live-state agreement.",
        "constraint": "Healthy recorded history and a controlled live-note change.",
        "relates": "Inspects F1 and provides an observable condition relevant to F4.",
        "obligation": "History verification still succeeds while workspace verification signals the live discrepancy."}},
}

def acquire(subject, variant):
    keep = subject == "KeepSafe"
    with tempfile.TemporaryDirectory(dir=ROOT / ".git/cu1-research", prefix="am-") as location:
        folder = Path(location)
        work = folder / "work"
        work.mkdir()
        note, extra, local = (work / name for name in ("note.txt", "extra.txt", "private.txt"))
        trace = folder / "trace.json"
        env = dict(os.environ, PYTHONPATH=str(SOURCES[subject]), MVS_HOME=str(folder / "home"),
                   AM_TRACE=str(trace), PYTHONUTF8="1")
        records = []
        before, after = b"morning\n", b"evening\n"

        def snapshot():
            return {path.name: path.read_bytes().hex() if path.exists() else None
                    for path in (note, extra, local)}

        def invoke(*args, expected=0):
            prior = snapshot()
            prefix = ["--root", str(work)] if keep else []
            p = subprocess.run([sys.executable, "-B", "-c", TRACE, subject, *prefix, *args],
                               cwd=work, env=env, capture_output=True, encoding="utf-8", timeout=30)
            records.append({"args": args, "status": p.returncode, "out": p.stdout, "err": p.stderr,
                            "before": prior, "after": snapshot(),
                            "lines": json.loads(trace.read_text(encoding="utf-8"))})
            if p.returncode != expected:
                raise RuntimeError(f"{subject} {args}: {p.returncode}: {p.stderr}")
            return p.stdout

        def listing():
            return [line.split("\t", 1)[0] for line in invoke("list").splitlines() if "\t" in line]

        if not keep:
            invoke("init")
            assert (work / ".mvs/HEAD").is_file()
        create = ("checkpoint",) if keep else ("create", "checkpoint")
        note.write_bytes(before)
        if keep and variant == "portfolio":
            invoke("ignore", "add", "private.txt")
            local.write_bytes(b"outside one\n")
        invoke(*create, "first")
        first, = listing()
        if not keep and variant == "pending":
            invoke("verify-workspace")
        note.write_bytes(after)
        extra.write_bytes(b"addition\n")
        if variant == "pending":
            if not keep:
                invoke("verify", first)
                assert "note.txt" in invoke("verify-workspace", expected=2)
                invoke("restore", first, expected=1)
                assert note.read_bytes() == after
            else:
                invoke("restore", first)
                assert note.read_bytes() == before
            assert extra.read_bytes() == b"addition\n" and listing() == [first]
            return records

        if keep:
            local.write_bytes(b"outside two\n")
        invoke(*create, "second")
        ids = listing()
        second, = set(ids) - {first}
        prior = snapshot()
        difference = invoke("diff", first, second)
        assert all(name in difference for name in ("note.txt", "extra.txt"))
        assert "private.txt" not in difference and snapshot() == prior and listing() == ids
        invoke("restore", first)
        assert note.read_bytes() == before and not extra.exists() and listing() == ids
        if keep:
            assert local.read_bytes() == b"outside two\n"
        return records


def coverage(subject, records):
    touched = {tuple(line) for record in records for line in record["lines"]}
    decision_types = (ast.If, ast.IfExp, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.Match,
                      ast.BoolOp, ast.comprehension)
    result = {}
    for path in sorted(SOURCES[subject].rglob("*.py")):
        name = path.relative_to(SOURCES[subject]).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        nodes = [node for node in ast.walk(tree) if isinstance(node, decision_types)]
        result[name] = {"static_candidates": len(nodes), "candidates_at_traced_lines":
                        sum((name, (node.iter.lineno if isinstance(node, ast.comprehension) else node.lineno)) in touched for node in nodes),
                        "executed_line_count": sum(file == name for file, _ in touched)}
    return result


def prepare():
    RUN.mkdir()
    paths = [Path(__file__), HERE / "Protocol.md", HERE / "Deterministic-Synthesis.md", SKILL,
             COMP / "CU-3/Run-01/Verification.json", COMP / "CU-3/Run-01/Writable.json",
             *[p for parent in SOURCES.values() for p in sorted(parent.rglob("*.py"))]]
    write(RUN / "Freeze.json", {"sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                                           for p in paths}, "settings": CONFIG, "gpu_cap_gib": 3})
    system = SKILL.read_text(encoding="utf-8").split("---", 2)[2].strip()
    system = system.rsplit("\n\nReturn JSON", 1)[0] + "\n\nUse the targeted response format in the task."
    for subject in SOURCES:
        target = RUN / subject
        target.mkdir()
        evidence = {variant: acquire(subject, variant) for variant in ("portfolio", "pending")}
        write(target / "Raw-Workflows.json", evidence)
        write(target / "Coverage.json", coverage(subject, evidence["portfolio"] + evidence["pending"]))
        packet = {"qualified_flows": {**FLOW, **SPECIFIC[subject]},
                  "task": ("Synthesize the application's observed mission from these qualified flows. "
                           "Use only the evidence. Reply with JSON containing mission, relationships, "
                           "preservation_obligations, and unknowns. For each mission relationship cite "
                           "two or more flow IDs with distinct effects, give its scope, and propose a "
                           "falsifier. Separate tested obligations from unverified essentiality and "
                           "author intent. Do not prescribe implementation. Keep under 450 words.")}
        write(target / "Request.json", {**CONFIG, "messages": [
            {"role": "system", "content": system}, {"role": "user", "content": json.dumps(packet)}]})
        print(subject, "workflow obligations passed", flush=True)
    write(RUN / "Discovery-Freeze.json", {
        subject: hashlib.sha256((RUN / subject / "Request.json").read_bytes()).hexdigest()
        for subject in SOURCES
    })


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    else:
        hashes = json.loads((RUN / "Discovery-Freeze.json").read_text(encoding="utf-8"))
        runner.RUN = RUN
        for subject in SOURCES:
            assert hashlib.sha256((RUN / subject / "Request.json").read_bytes()).hexdigest() == hashes[subject]
            if not (RUN / subject / "Response.json").exists():
                runner.model(subject)


