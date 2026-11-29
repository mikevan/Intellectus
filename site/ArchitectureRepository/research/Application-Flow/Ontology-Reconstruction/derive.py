"""Give Colibri Python evidence and collect a language-independent ontology."""
import ast
import hashlib
import json
import sys
from pathlib import Path

import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MANIFEST = HERE / "derivation-input.json"
OUTPUT = HERE / "derivation-01.json"
SYSTEM = """Derive a language-independent semantic ontology from the supplied source and verified executions.
Describe what the workflow does in domain terms. Separate behavioral rules from implementation evidence.
Return only one JSON object, no Markdown. Use keys contract, concepts, rules, and limits.
Give each rule an id, condition, and observable effect. Include ordered input handling, exact text
normalization including punctuation and case, treatment of blank candidates, every supported
addressee count, the literal greeting and separators, the default presentation, and loud rendering.
State what happens to exclamation marks wherever they occur. Preserve ordering and duplicate behavior.
Scope: exactly two supplied name candidates consisting only of printable ASCII plus ASCII whitespace
U+0009 through U+000D, and an optional normal/loud presentation flag. Represent the returned text.
Use compact rule descriptions with enough detail for another model to recreate the behavior using
only the ontology. Do not encode Python names, calls, source syntax, or branch counts as rules.
Distinguish rules established by reading the evidence from any behavior you cannot establish."""


def capture_source(path, names):
    text = path.read_text(encoding="utf-8")
    functions = [ast.get_source_segment(text, node) for node in ast.parse(text).body
                 if isinstance(node, ast.FunctionDef) and node.name in names]
    if len(functions) != len(names):
        raise ValueError(f"Missing function in {path}")
    return {"file": path.relative_to(ROOT).as_posix(), "functions": functions,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def compact_trace(trace):
    return {"method": trace["method"], "bound_arguments": trace["bound_arguments"],
            "returned": trace["returned"],
            "decisions": [[item["predicate"], item["outcome"]] for item in trace["decisions"]],
            "calls": [compact_trace(call) for call in trace["calls"]]}


def evaluate_with_skill():
    skill = (HERE / "colibri-semantic-ontology" / "SKILL.md").read_text(encoding="utf-8")
    evidence = json.loads(MANIFEST.read_text(encoding="utf-8"))
    evidence["observation_boundary"] = (
        "Exactly two text name candidates in printable ASCII plus U+0009–U+000D, "
        "and optional normal/loud presentation. Observe the returned text."
    )
    packet = json.dumps(evidence, separators=(",", ":"), ensure_ascii=False)
    messages = [{"role": "system", "content": skill.split("---", 2)[2].strip()},
                {"role": "user", "content": packet}]
    generate.collect(messages, HERE / "skill-evaluation-01.json",
                     "evidence_sha256", packet.encode("utf-8"), 2048)


def main():
    if "--skill" in sys.argv:
        evaluate_with_skill()
        return
    before = (HERE.parent / "workflow-03.jsonl").open(encoding="utf-8")
    with before:
        run = json.loads(before.readline())
    evidence = {
        "source": [
            capture_source(HERE.parent / "workflow.py", {"greet_group"}),
            capture_source(ROOT / "HelloWorlds/python/helloworld/names.py", {"clean_name"}),
            capture_source(ROOT / "HelloWorlds/python/helloworld/greet.py", {"hello", "hello_many", "shout"}),
        ],
        "verified_executions": [
            {"id": case["id"], "trace": compact_trace(case["trace"])}
            for case in run["verified"]["observations"]
        ],
    }
    with MANIFEST.open("x", encoding="utf-8") as saved:
        json.dump(evidence, saved, indent=2)
        saved.write("\n")
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": json.dumps(evidence, separators=(",", ":"))}]
    generate.collect(messages, OUTPUT, "evidence_sha256", MANIFEST.read_bytes(), 2048)


if __name__ == "__main__":
    main()
