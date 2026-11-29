
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from acquire import ROOT, SOURCES
from run_cu1 import CONFIG, MODEL, SKILL, URL, write

HERE = Path(__file__).resolve().parent
RUN = HERE / "Run-01"
FIRST, SECOND, EXTRA = "quartz\n", "cobalt\n", "amber\n"
COMMON = {
    "R1": "Recording the current state twice with different file contents yields two selectable identifiers.",
    "R2": "Selecting the first identifier after the second recording restores the earlier note bytes and removes the extra file that was recorded only in the second state.",
    "R3": "After R2, both identifiers remain listed, in the same order as before.",
}
SPECIFIC = {
    "KeepSafe": "With the second recording omitted, selecting the first identifier still restores the first note bytes and leaves the never-recorded extra file intact.",
    "MVS": "With the second recording omitted, selecting the first identifier returns a failure and leaves both changed files intact. Source inspection establishes that the default restore checks for differences from the latest recorded state before writing files.",
}
PROMPT = """The supplied relationships are qualified within their observed scope.
Use them as premises. Propose at most two distinct capabilities that arise
from composing at least two premises. Use your own language and explain
what the whole enables, the scope and limits, and what observation would
disprove the claim. For the supplied new sequence, predict the second
selection's exit classification (success or failure), final note (first or
second), final extra file (absent or present), and retained identifiers
(one or two). Explain the derivation or explicitly state uncertainty.
Do not infer ultimate intent. Use concise prose."""
QUERY = ("Record a state containing a note, then record a changed note with an added file. "
         "Select the first identifier, then immediately select the second identifier. "
         "Use default behavior, with no rerecording or edits between selections.")
BASELINE = {
    "KeepSafe": {"exit": "success", "note": "second", "extra": "present", "identifiers": 2},
    "MVS": {"exit": "failure", "note": "first", "extra": "absent", "identifiers": 2},
}


def packet(subject):
    return {"relationships": {**COMMON, "R4": SPECIFIC[subject]}, "task": PROMPT,
            "new_sequence": QUERY}


def acquire(subject):
    keepsafe = subject == "KeepSafe"
    with tempfile.TemporaryDirectory(dir=ROOT / ".git/cu1-research", prefix="cu2-") as temp:
        folder = Path(temp)
        work = folder / "workspace"
        work.mkdir()
        env = dict(os.environ, PYTHONPATH=str(SOURCES[subject]),
                   MVS_HOME=str(folder / "mvs-home"), PYTHONUTF8="1")
        prefix = (["-m", "keepsafe", "--root", str(work)] if keepsafe else
                  ["-m", "mvs.cli"])
        note, extra = work / "note.txt", work / "extra.txt"
        records = []

        def run(*args, allow_failure=False):
            result = subprocess.run([sys.executable, "-B", *prefix, *args], cwd=work,
                                    env=env, capture_output=True, encoding="utf-8", timeout=30)
            records.append({"args": args, "exit": result.returncode, "stdout": result.stdout,
                            "stderr": result.stderr, "note_hex": note.read_bytes().hex()
                            if note.exists() else None, "extra_hex": extra.read_bytes().hex()
                            if extra.exists() else None})
            if not allow_failure:
                result.check_returncode()
            return result

        def identifiers():
            return [row.split("\t", 1)[0] for row in run("list").stdout.splitlines()
                    if "\t" in row]

        if not keepsafe:
            run("init")
            assert (work / ".mvs/HEAD").is_file()
        create = ("checkpoint",) if keepsafe else ("create", "checkpoint")
        note.write_bytes(FIRST.encode())
        run(*create, "first")
        first, = identifiers()
        note.write_bytes(SECOND.encode())
        extra.write_bytes(EXTRA.encode())
        run(*create, "second")
        before = identifiers()
        second, = set(before) - {first}
        run("restore", first)
        first_outcome = {"note": note.read_bytes().hex(), "extra": extra.exists()}
        attempt = run("restore", second, allow_failure=True)
        after = identifiers()
        payload = note.read_bytes()
        result = {"exit": "success" if attempt.returncode == 0 else "failure",
                  "note": {FIRST.encode(): "first", SECOND.encode(): "second"}.get(payload, "other"),
                  "extra": "present" if extra.exists() else "absent", "identifiers": len(after)}
        return {"predicted": BASELINE[subject], "observed": result,
                "baseline_match": BASELINE[subject] == result,
                "history_unchanged": before == after, "first_selection": first_outcome,
                "raw": records}


def model(subject):
    from urllib.request import Request, urlopen
    import time

    directory = RUN / subject
    request = json.loads((directory / "Request.json").read_text(encoding="utf-8"))
    headers = {"Content-Type": "application/json"}
    if key := os.environ.get("COLI_API_KEY"):
        headers["Authorization"] = "Bearer " + key
    outcome = {"done": False, "text": "", "usage": None, "finish_reason": None}
    started = time.monotonic()
    with (directory / "Raw.sse").open("xb") as raw:
        try:
            with urlopen(Request(URL, data=json.dumps(request).encode(), headers=headers),
                         timeout=600) as response:
                for line in response:
                    raw.write(line)
                    raw.flush()
                    if not line.startswith(b"data:"):
                        continue
                    data = line[5:].strip()
                    if data == b"[DONE]":
                        outcome["done"] = True
                        break
                    event = json.loads(data)
                    if event.get("error"):
                        raise ValueError(event["error"])
                    outcome["usage"] = event.get("usage") or outcome["usage"]
                    for choice in event.get("choices", []):
                        outcome["text"] += choice.get("delta", {}).get("content") or ""
                        outcome["finish_reason"] = choice.get("finish_reason") or outcome["finish_reason"]
        except (OSError, ValueError) as error:
            outcome["error"] = str(error)
    outcome["seconds"] = time.monotonic() - started
    write(directory / "Response.json", outcome)
    print(subject, outcome["finish_reason"], outcome["seconds"], flush=True)


def freeze():
    import hashlib
    paths = [Path(__file__), HERE / "Protocol.md", SKILL,
             HERE.parent / "CU-1-Run-01/Freeze.json",
             HERE.parent / "CU-1-Run-01/Scores.json",
             *[HERE.parent / "CU-1-Run-01" / subject / str(repeat) / "HeldoutChecks.json"
               for subject in SOURCES for repeat in range(1, 4)],
             *[source for directory in SOURCES.values() for source in sorted(directory.rglob("*.py"))]]
    RUN.mkdir()
    write(RUN / "Freeze.json", {
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
        "runtime": sys.version, "gpu_memory_cap_gib": 3, "inference": CONFIG,
        "baseline_predictions": BASELINE, "endpoint": URL,
    })
    system = SKILL.read_text(encoding="utf-8").split("---", 2)[2].strip()
    for subject in SOURCES:
        directory = RUN / subject
        directory.mkdir()
        write(directory / "Request.json", {**CONFIG, "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(packet(subject))},
        ]})


def run_models():
    from urllib.request import urlopen

    with urlopen(URL.replace("chat/completions", "models"), timeout=5) as response:
        if MODEL not in {record["id"] for record in json.load(response)["data"]}:
            raise RuntimeError(f"{MODEL} unavailable")
    for subject in SOURCES:
        model(subject)


if __name__ == "__main__":
    import hashlib

    action = sys.argv[1]
    if action == "freeze":
        freeze()
    else:
        manifest = json.loads((RUN / "Freeze.json").read_text(encoding="utf-8"))
        if any(hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest
               for path, digest in manifest["sha256"].items()):
            raise RuntimeError("Frozen material changed")
        if action == "deterministic":
            for subject in SOURCES:
                evidence = acquire(subject)
                write(RUN / subject / "Deterministic.json", evidence)
                print(subject, evidence["observed"], evidence["baseline_match"])
        elif action == "model":
            run_models()
        else:
            raise SystemExit("Expected freeze, deterministic, or model")

