import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from acquire import ROOT, SOURCES
from run_cu1 import CONFIG, SKILL, write

spec = importlib.util.spec_from_file_location("cu2_runner", HERE.parent / "CU-2/run_cu2.py")
cu2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cu2)
RUN = HERE / "Run-01"
BASELINE = {
    "KeepSafe": {"match": "success", "different": "success"},
    "MVS": {"match": "success", "different": "failure"},
}
TASK = (
    "Use the supplied qualified relationships as premises. Investigate only the open question. "
    "Distinguish what follows from the existing evidence from what remains hypothetical. "
    "Consider two fresh cases: record A, B, C with distinct identifiers and differing adjacent "
    "note bytes. In case one C has A's bytes, in case two C has different bytes. "
    "Immediately after recording C, select A and then B with default options and no edits. "
    "Predict the second selection in both cases for each profile and explain what the paired "
    "outcomes would distinguish. Identify one unresolved relationship not settled by this pair, "
    "with a concrete discriminating observation if supported. Do not regenerate the model "
    "or speculate about author intent. Answer in at most 350 words."
)


def freeze():
    paths = [Path(__file__), HERE / "Models.json", HERE / "README.md", SKILL,
             HERE.parent / "CU-2/Run-01/Findings.md",
             *[HERE.parent / "CU-2/Run-01" / subject / "Deterministic.json" for subject in SOURCES],
             *[source for directory in SOURCES.values() for source in sorted(directory.rglob("*.py"))]]
    RUN.mkdir()
    directory = RUN / "Conceptual"
    directory.mkdir()
    models = json.loads((HERE / "Models.json").read_text(encoding="utf-8"))
    models["profiles"] = list(models["profiles"].values())
    system = SKILL.read_text(encoding="utf-8").split("---", 2)[2].strip()
    write(directory / "Request.json", {**CONFIG, "messages": [
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps({"evidence": models, "task": TASK})},
    ]})
    paths.append(directory / "Request.json")
    write(RUN / "Freeze.json", {
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
        "baseline": BASELINE, "gpu_memory_cap_gib": 3,
    })


def probe(subject, mode):
    keep = subject == "KeepSafe"
    with tempfile.TemporaryDirectory(dir=ROOT / ".git/cu1-research", prefix="cu3-") as scratch:
        scratch = Path(scratch)
        work = scratch / "work"
        work.mkdir()
        env = dict(os.environ, PYTHONPATH=str(SOURCES[subject]), MVS_HOME=str(scratch / "home"),
                   PYTHONUTF8="1")
        prefix = ["-m", "keepsafe", "--root", str(work)] if keep else ["-m", "mvs.cli"]
        note = work / "note.txt"
        commands = []

        def run(*args, allow_failure=False):
            result = subprocess.run([sys.executable, "-B", *prefix, *args], cwd=work, env=env,
                                    capture_output=True, encoding="utf-8", timeout=30)
            commands.append({"args": args, "exit": result.returncode, "stdout": result.stdout,
                             "stderr": result.stderr,
                             "note_hex": note.read_bytes().hex() if note.exists() else None})
            if not allow_failure:
                result.check_returncode()
            return result

        def listing():
            return [line.split("\t", 1)[0] for line in run("list").stdout.splitlines()
                    if "\t" in line]

        if not keep:
            run("init")
            assert (work / ".mvs/HEAD").exists()
        create = ("checkpoint",) if keep else ("create", "checkpoint")
        for label, data in [("A", b"alder\n"), ("B", b"birch\n"),
                            ("C", b"alder\n" if mode == "match" else b"cedar\n")]:
            note.write_bytes(data)
            run(*create, label)
        ids = listing()
        assert len(ids) == 3 and len(set(ids)) == 3
        run("restore", ids[0])
        assert note.read_bytes() == b"alder\n"
        outcome = "failure" if run("restore", ids[1], allow_failure=True).returncode else "success"
        final = note.read_bytes()
        unchanged = listing() == ids
        expected = BASELINE[subject][mode]
        return {"subject": subject, "condition": mode, "expected": expected,
                "observed": outcome, "history_unchanged": unchanged,
                "matches": outcome == expected and unchanged
                and final == (b"birch\n" if expected == "success" else b"alder\n"),
                "commands": commands}


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    else:
        frozen = json.loads((RUN / "Freeze.json").read_text(encoding="utf-8"))
        if any(hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest
               for path, digest in frozen["sha256"].items()):
            raise RuntimeError("Frozen CU-3 material changed")
        if sys.argv[1] == "model":
            cu2.RUN = RUN
            cu2.model("Conceptual")
        elif sys.argv[1] == "verify":
            results = [probe(subject, mode) for subject in SOURCES for mode in ("match", "different")]
            write(RUN / "Verification.json", results)
            for result in results:
                print(result["subject"], result["condition"], result["observed"], result["matches"])
        else:
            raise SystemExit("Expected freeze, model, or verify")

