"""Generate source from sealed behavioral obligations using the local SSE transport."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "site/ArchitectureRepository/research/Application-Mission"
spec = importlib.util.spec_from_file_location("revision", HERE / "revise-mission.py")
revision = importlib.util.module_from_spec(spec)
spec.loader.exec_module(revision)
transport = revision.transport
RUN = DATA / "Semantic-Expression"
COMMON = [
    "Accept two distinguishable live file states as separate records. Expose stable caller-visible references and recording labels in a later process.",
    "Given two recorded references, expose changed path content. Comparing an earlier reference with itself reports no change. Observation preserves live bytes and visible recorded identities.",
    "With two recorded states and the live file matching the later one, applying the earlier reference reproduces its exact bytes and keeps both records identifiable.",
]
POLICY = ("Configure an exact path policy before recording. A matching path change must be absent from "
          "historical comparison and application of the earlier state must preserve its later live bytes. "
          "A nonmatching path's change must be visible and earlier application must restore its earlier bytes.")
LIVE = ("After recording a workspace, report a new live path introduced without another recording. "
        "Without the addition, omit that path. Inspection does not alter live files or create a record.")
INTERFACE = """Use Python 3.14 standard library. Produce one app.py, no dependencies. A new process reads
one JSON object from stdin and writes one JSON object to stdout. Its cwd is disposable. User files are
under the relative subdirectory workspace/. Store application state outside workspace/ but inside cwd.
Never access other directories, spawn processes or use the network. Use UTF-8 text files for this study.
Success includes ok:true. Operations:
record {label} returns id (unique nonempty string).
history {} returns records as [{id,label}].
compare {first,second} returns changes keyed by relative file path, with {before,after} text values
(or null for an absent file). An unchanged comparison returns an empty object.
apply {id} applies the record.
exclude {path} sets the exact-path policy before recording."""
LIVE_INTERFACE = "inspect {} returns added as a list of added relative paths."
TASK = ("Design the application independently from these obligations. Select your own representation "
        "and persistence strategy. Keep the implementation compact. Do not infer author intent or "
        "capabilities outside these obligations. Return only executable Python source in one code "
        "block or as plain source. Keep all effects inside the declared working directory.")


def freeze():
    RUN.mkdir()
    acquisition = RUN / "Acquisition"
    acquisition.mkdir()
    candidates = DATA / "Autonomous-04"
    for name in ("Mission-v3.json", "Preservation-Contract.md"):
        shutil.copyfile(candidates / name, acquisition / name)
    paths = [Path(__file__), HERE / "verify-expression.py",
             acquisition / "Mission-v3.json", acquisition / "Preservation-Contract.md"]
    config = {**transport.CONFIG, "max_tokens": 4096}
    for condition in ("Reconstruction", "Synthesis"):
        directory = RUN / condition
        directory.mkdir()
        obligations = [*COMMON, POLICY]
        interface = INTERFACE
        if condition == "Synthesis":
            obligations.append(LIVE)
            interface += "\n" + LIVE_INTERFACE
        packet = {"scope": "qualified observed behavior only", "obligations": obligations,
                  "interface": interface, "task": TASK}
        request = directory / "Request.json"
        transport.write(request, {**config, "messages": [
            {"role": "system", "content": "You are Intellectus's expression specialist. Design from observable obligations only."},
            {"role": "user", "content": json.dumps(packet)},
        ]})
        paths.append(request)
    transport.write(RUN / "Freeze.json", {
        "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
        "generation": config, "gpu_cap_gib": 3, "order": ["Reconstruction", "Synthesis"],
    })


def execute(condition):
    frozen = json.loads((RUN / "Freeze.json").read_text())
    for path, expected in frozen["sha256"].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Frozen material changed: {path}")
    if condition == "Synthesis" and not (RUN / "Reconstruction/Verification.json").exists():
        raise RuntimeError("Reconstruction must be independently evaluated first")
    transport.RUN = RUN
    transport.model(condition)
    directory = RUN / condition
    result = json.loads((directory / "Response.json").read_text())
    source = result["text"].strip()
    if source.startswith("```") and source.endswith("```"):
        source = source.split("\n", 1)[1].removesuffix("```").strip()
    if result["done"] and source:
        with (directory / "app.py").open("x", encoding="utf-8") as output:
            output.write(source + "\n")


if __name__ == "__main__":
    {"freeze": freeze, "Reconstruction": lambda: execute("Reconstruction"),
     "Synthesis": lambda: execute("Synthesis")}[sys.argv[1]]()

