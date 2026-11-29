"""Measure preserved A3 evidence without semantic interpretation or inference."""
from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE.parent / "Run-01"
SUBJECT = HERE.parents[1]


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def size(value):
    return len(value.encode("utf-8"))


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def records(value):
    if isinstance(value, dict):
        for child in value.values():
            if isinstance(child, list):
                yield from (canonical(item) for item in child if isinstance(item, dict))


def duplicates(values):
    counts = Counter(values)
    return {"record_occurrences": sum(counts.values()), "unique_records": len(counts),
            "duplicate_occurrences_beyond_first": sum(count - 1 for count in counts.values())}


def verify_hashes(folder):
    declared = load(folder / "Artifact-Hashes.json")
    return {name: (folder / name).is_file() and sha(folder / name) == digest
            for name, digest in declared.items()}


rows = []
for folder in sorted(path for path in RUN.iterdir() if path.is_dir()):
    request_path = folder / "Request.json"
    request = load(request_path)
    system, user = [message["content"] for message in request["messages"]]
    payload = json.loads(user)
    operational = load(folder / "Operational-Results.json")
    response = load(folder / "Response.json")
    hashes = load(folder / "Input-Hashes.json")
    source = SUBJECT / payload["reference"]
    outputs = folder / "Acquired-Knowledge.json"
    inputs = []
    aggregate = []
    for item in payload["prior_colibri_artifacts"]:
        stage, knowledge = item["stage"], item["knowledge"]
        artifact = RUN / stage / "Acquired-Knowledge.json"
        data = load(artifact)
        aggregate.extend(records(knowledge))
        inputs.append({
            "stage": stage, "path": artifact.relative_to(RUN).as_posix(),
            "original_file_bytes": artifact.stat().st_size,
            "embedded_knowledge_json_bytes": size(json.dumps(knowledge)),
            "embedded_wrapper_json_bytes": size(json.dumps(item)),
            "original_hash_matches_recorded": sha(artifact) == hashes["previous"][stage],
            "ordered_reserialization_matches": json.dumps(knowledge) == json.dumps(data),
            "parsed_json_value_unchanged": canonical(knowledge) == canonical(data),
            "records": duplicates(records(knowledge)),
        })
    usage = operational["usage"]
    settings = {key: value for key, value in request.items() if key != "messages"}
    prior_json = size(json.dumps(payload["prior_colibri_artifacts"]))
    source_json = size(json.dumps(payload["source"]))
    reference_json = size(json.dumps(payload["reference"]))
    row = {
        "stage": folder.name, "settings": settings,
        "response_model": response.get("response_model"),
        "context": {
            "message_roles_in_order": [message["role"] for message in request["messages"]],
            "request_file_bytes": request_path.stat().st_size,
            "system_prompt_utf8_bytes": size(system), "user_prompt_utf8_bytes": size(user),
            "reference_json_value_bytes": reference_json,
            "source_decoded_utf8_bytes": size(payload["source"]),
            "source_json_value_bytes": source_json, "prior_array_json_value_bytes": prior_json,
            "user_json_keys_and_delimiters_bytes": size(user) - reference_json - source_json - prior_json,
            "user_prompt_equals_default_json_reserialization": user == json.dumps(payload),
            "prior_artifacts": inputs, "prior_record_duplicates": duplicates(aggregate),
        },
        "output": {
            "raw_sse_bytes": (folder / "Raw.sse").stat().st_size,
            "response_json_file_bytes": (folder / "Response.json").stat().st_size,
            "visible_response_utf8_bytes": size(response["text"]),
            "parsed_output_file_bytes": outputs.stat().st_size if outputs.exists() else None,
            "parsed_output_records": duplicates(records(load(outputs))) if outputs.exists() else None,
        },
        "integrity": {"recorded_request_hash_matches": sha(request_path) == hashes["request"],
                      "recorded_source_hash_matches": sha(source) == hashes["source"],
                      "decoded_source_matches": payload["source"] == source.read_text(encoding="utf-8-sig"),
                      "stage_artifact_hashes": verify_hashes(folder)},
        "elapsed_seconds": operational["seconds"], "usage": usage,
        "finish_reason": operational["finish_reason"],
        "serialization": operational.get("serialization"),
        "serialization_error": operational.get("serialization_error"),
    }
    if rows:
        previous = rows[-1]
        row["growth_from_previous"] = {
            "prompt_tokens": usage["prompt_tokens"] - previous["usage"]["prompt_tokens"],
            "user_prompt_utf8_bytes": size(user) - previous["context"]["user_prompt_utf8_bytes"],
            "prior_array_json_value_bytes": prior_json - previous["context"]["prior_array_json_value_bytes"],
        }
    rows.append(row)

reference_freeze = load(SUBJECT / "Freeze.json")
run_freeze = load(RUN / "Freeze.json")
measurements = {
    "units": "UTF-8 bytes for decoded prompt text and JSON value serialization, physical bytes for saved files; tokens are server-reported totals without a per-component token attribution.",
    "record_definition": "Object directly inside a top-level array of a parsed knowledge object. Duplicate occurrences have identical canonical JSON with sorted object keys, array order and value types preserved. Partial unparsed output is excluded.",
    "reference_integrity": {name: sha(SUBJECT / name) == digest
                            for name, digest in reference_freeze["sha256"].items()},
    "a3_runner_matches_freeze": sha(HERE.parent / "run.py") == run_freeze["runner_sha256"],
    "a3_protocol_matches_freeze": sha(HERE.parent / "Protocol.md") == run_freeze["protocol_sha256"],
    "run_level_artifact_hashes": verify_hashes(RUN),
    "stages": rows,
}
(HERE / "Measurements.json").write_text(json.dumps(measurements, indent=2) + "\n", encoding="utf-8")
headers = ["Stage", "System B", "User B", "Prior array B", "Visible output B", "Parsed output B",
           "Prompt tokens", "Δ prompt tokens", "Completion tokens", "Seconds", "Input duplicates", "Output duplicates"]
lines = ["# A3 deterministic measurements", "", "| " + " | ".join(headers) + " |",
         "| " + " | ".join("---" for _ in headers) + " |"]
for row in rows:
    c, o, u = row["context"], row["output"], row["usage"]
    values = [row["stage"], c["system_prompt_utf8_bytes"], c["user_prompt_utf8_bytes"],
              c["prior_array_json_value_bytes"], o["visible_response_utf8_bytes"],
              o["parsed_output_file_bytes"], u["prompt_tokens"],
              row.get("growth_from_previous", {}).get("prompt_tokens"), u["completion_tokens"],
              round(row["elapsed_seconds"], 1), c["prior_record_duplicates"]["duplicate_occurrences_beyond_first"],
              (o["parsed_output_records"] or {}).get("duplicate_occurrences_beyond_first")]
    lines.append("| " + " | ".join("—" if value is None else str(value) for value in values) + " |")
lines += ["", "Every request contains a system message and a user JSON document. See the",
          "[machine-readable measurements](Measurements.json) for each component, prior artifact,",
          "content comparison and hash check. Counts describe exact record equality under the",
          "stated comparison rule. Semantic overlap requires independent assessment.", ""]
(HERE / "Measurements.md").write_text("\n".join(lines), encoding="utf-8")
print([(row["stage"], row["usage"]["prompt_tokens"], len(row["context"]["prior_artifacts"]),
        all(item["parsed_json_value_unchanged"] for item in row["context"]["prior_artifacts"]),
        all(row["integrity"]["stage_artifact_hashes"].values())) for row in rows])
print("runner", measurements["a3_runner_matches_freeze"], "protocol", measurements["a3_protocol_matches_freeze"],
      "reference", measurements["reference_integrity"])

