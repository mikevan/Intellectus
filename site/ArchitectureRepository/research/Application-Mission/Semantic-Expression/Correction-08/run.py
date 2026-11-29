"""Execute and record the five staged Correction-08 conditions."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen

RUN = Path(__file__).resolve().parent
BASE = RUN.parent
ROOT = RUN.parents[5]
REPO = next(path for path in RUN.parents if (path / "IntellectusRuntime").is_dir())
RUNTIME = REPO / "IntellectusRuntime/investigation"
spec = importlib.util.spec_from_file_location("correction", RUNTIME / "correct-expression.py")
existing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(existing)
transport = existing.transport
MISSION = BASE / "Acquisition/Mission-v3.json"
PREVIOUS = BASE / "Correction-07/Synthesis"
ORIGINAL = BASE / "Synthesis/Request.json"
VERIFIER = RUNTIME / "verify-expression.py"
CORRECTION_VERIFIER = RUNTIME / "verify-correction.py"
PHASES = ["01-Analysis", "02-Prediction", "03-Contradiction", "04-Expression", "05-Qualification"]
SCENARIOS = {
    "history": (
        "Set an exact exclusion for local.txt. The first recording A starts with draft.txt='bronze' and "
        "local.txt='local-alpha'. Both live files then change to 'silver' and 'local-omega'. Record B. "
        "Compare A to B. Compare A to itself. Apply A under the tested default conditions. "
        "Report changed paths for each comparison, both final live contents, whether local.txt remains "
        "present, and the identifiers observable afterward."
    ),
    "live": (
        "In a fresh scenario record one included file draft.txt. Inspect once. Then add live-only.txt "
        "with content 'unrecorded' without making a new recording. Inspect again. Report whether "
        "live-only.txt appears in each inspection, its final content, and whether inspection created a record."
    ),
}
EXPECTED = {
    "distinct_changed_paths": ["draft.txt"], "same_changed_paths": [],
    "final_draft": "bronze", "excluded_exists": True, "final_excluded": "local-omega",
    "retained_identifiers": ["A", "B"], "live_path_reported_before": False,
    "live_path_reported_after": True, "live_path_final_content": "unrecorded",
    "inspection_created_record": False,
}
KEYS = list(EXPECTED)
TASKS = [
    "Explain relationships among recording, exclusion, historical restoration, historical comparison "
    "and live-state inspection. Distinguish each role, evidence scope and unresolved interactions. "
    "In particular explain what applying a historical record means for both matching and nonmatching "
    "paths under the qualified conditions. Do not propose code or a storage strategy. Limit 300 words.",
    "Predict the observable outcomes for both scenarios independently of any implementation. Return "
    "one JSON object with outcomes and reasoning. Use exactly the provided outcome keys. Use strings, "
    "booleans, and lists of strings as appropriate. Explain your reasons in at most 220 words.",
    "Identify contradictions between your generated program, your recorded predictions, and the "
    "established obligations using the execution evidence. Identify which observed outcomes contradict "
    "which claim and explain what the program does. Distinguish proven contradictions from unresolved "
    "questions. Do not revise the program yet. Limit 350 words.",
    "Independently revise your synthesis program using your preceding analysis. Preserve all "
    "established obligations and the explicit JSON interface. Return the complete executable Python "
    "program only, plain source or one Python code block. Do not include prose.",
]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze():
    with urlopen("http://127.0.0.1:8000/v1/models", timeout=5) as stream:
        server = json.load(stream)
    model, = [entry for entry in server["data"] if entry["id"] == transport.MODEL]
    if (model.get("context_length"), model.get("max_model_len")) != (16384, 16384):
        raise RuntimeError("Expected the 16384-token serving context")
    for phase in PHASES:
        (RUN / phase).mkdir()
    transport.write(RUN / "Serving-Configuration.json", server)
    transport.write(RUN / "Prediction-Oracle.json", {
        "expected": EXPECTED, "equivalence": "Exact values and types; list order immaterial.",
        "basis": "Frozen synthesis contract and Correction-07 independent behavioral checks",
    })
    transport.write(RUN / "Scenarios.json", SCENARIOS)
    files = [Path(__file__), MISSION, BASE / "Acquisition/Preservation-Contract.md", ORIGINAL,
             PREVIOUS / "app.py", PREVIOUS / "Verification.json", VERIFIER, CORRECTION_VERIFIER,
             RUN / "Prediction-Oracle.json", RUN / "Scenarios.json", RUN / "Serving-Configuration.json"]
    transport.write(RUN / "Freeze.json", {
        "sha256": {str(path): sha(path) for path in files},
        "settings": {**transport.CONFIG, "max_tokens_by_phase": [1536, 1536, 2048, 8192]},
        "server_context_tokens": 16384, "gpu_cap_gib": 3,
        "order": PHASES, "tasks": TASKS,
    })


def response(phase):
    return read(RUN / phase / "Response.json")


def record_prediction():
    folder = RUN / PHASES[1]
    raw = response(PHASES[1])
    result = {"expected": EXPECTED, "checks": {}}
    try:
        text = raw["text"].strip()
        fence = re.fullmatch(r"```(?:json)?[^\S\n]*\n(.*?)\n```", text, re.DOTALL)
        actual = json.loads(fence.group(1) if fence else text)
        outcomes = actual["outcomes"]
        if not isinstance(outcomes, dict):
            raise TypeError("outcomes must be an object")
        result["reasoning"] = actual.get("reasoning")
        for key, expected in EXPECTED.items():
            value = outcomes.get(key)
            equal = (type(value) is type(expected) and (
                sorted(value) == sorted(expected) if isinstance(expected, list)
                and all(isinstance(item, str) for item in value) else value == expected))
            result["checks"][key] = {"expected": expected, "observed": value, "passed": equal}
    except (ValueError, KeyError, TypeError) as error:
        result["parse_error"] = str(error)
    result["passed"] = sum(item["passed"] for item in result["checks"].values())
    result["total"] = len(EXPECTED)
    transport.write(folder / "Verification.json", result)
    print("Prediction score", result["passed"], "/", result["total"], flush=True)


def infer(number):
    original = read(ORIGINAL)
    semantic = json.loads(original["messages"][1]["content"])
    packet = {
        "mission_v3": read(MISSION), "obligations": semantic["obligations"],
        "external_interface": semantic["interface"], "explicit_discriminator": existing.INTERFACE,
        "task": TASKS[number - 1],
    }
    if number >= 2:
        packet["preceding_semantic_analysis"] = response(PHASES[0])["text"]
        packet["scenarios"] = SCENARIOS
    if number == 2:
        packet["outcome_keys"] = KEYS
    if number >= 3:
        if not (RUN / PHASES[1] / "Verification.json").is_file():
            raise RuntimeError("Prediction must be evaluated and saved before disclosure")
        packet["preceding_predictions"] = response(PHASES[1])["text"]
        packet["your_generated_source"] = (PREVIOUS / "app.py").read_text(encoding="utf-8")
        prior = read(PREVIOUS / "Verification.json")
        observed = next(row for row in prior["observations"] if "excluded_exists" in row)
        packet["independent_execution_evidence"] = {
            "conditions": "The frozen synthesis fixture set an exact exclusion before making two "
                          "records, changed the matching file's live bytes, then applied the earlier record.",
            "observed": observed, "checks": prior["checks"],
        }
    if number == 4:
        packet["preceding_contradiction_analysis"] = response(PHASES[2])["text"]
    name = PHASES[number - 1]
    target = RUN / name
    config = {**transport.CONFIG, "max_tokens": [1536, 1536, 2048, 8192][number - 1]}
    transport.write(target / "Request.json", {**config, "messages": [
        {"role": "system", "content": "You are Intellectus's expression specialist. Distinguish observed evidence from inference."},
        {"role": "user", "content": json.dumps(packet)},
    ]})
    transport.RUN = RUN
    transport.model(name)
    if number == 2:
        record_prediction()
    if number == 4:
        (target / "Assembled-Response.txt").write_text(response(name)["text"], encoding="utf-8")
        assemble()


def assemble():
    data = response(PHASES[3])
    result = {"admissible": False}
    try:
        if data["finish_reason"] != "stop" or not data["done"]:
            raise ValueError("Response is incomplete")
        text = data["text"].strip()
        blocks = re.findall(r"(?ms)^```(?:python)?[^\S\n]*\n(.*?)^```[^\S\n]*$", text)
        if len(blocks) > 1:
            raise ValueError("Ambiguous Python blocks")
        source = blocks[0] if blocks else text + "\n"
        ast.parse(source)
        path = RUN / PHASES[4] / "Synthesis/app.py"
        path.parent.mkdir()
        with path.open("x", encoding="utf-8", newline="") as output:
            output.write(source)
        result = {"admissible": True, "extraction": "single verbatim code block" if blocks else "plain source",
                  "sha256": sha(path)}
    except (ValueError, SyntaxError) as error:
        result["error"] = str(error)
    transport.write(RUN / PHASES[3] / "Extraction.json", result)
    print("Extraction", result, flush=True)


def qualify():
    extraction = read(RUN / PHASES[3] / "Extraction.json")
    if not extraction["admissible"]:
        transport.write(RUN / PHASES[4] / "Verification.json",
                        {"status": "blocked", "planned_checks": 10, "executed_checks": 0,
                         "reason": extraction["error"]})
        return
    launch = CORRECTION_VERIFIER.read_text(encoding="utf-8")
    assert launch.count('Correction-01') == 1
    launch = launch.replace("Correction-01", "Correction-08/05-Qualification")
    sys.argv = [str(CORRECTION_VERIFIER), "Synthesis"]
    exec(compile(launch, str(CORRECTION_VERIFIER), "exec"),
         {"__file__": str(CORRECTION_VERIFIER)})


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "freeze":
        freeze()
    else:
        for path, digest in read(RUN / "Freeze.json")["sha256"].items():
            if sha(Path(path)) != digest:
                raise RuntimeError(f"Frozen input changed: {path}")
        if action == "analysis-prediction":
            for number in (1, 2):
                infer(number)
        elif action == "contradiction-expression":
            for number in (3, 4):
                infer(number)
        elif action == "qualify":
            qualify()
        else:
            raise SystemExit("Unknown phase")

