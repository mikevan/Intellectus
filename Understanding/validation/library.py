"""Enumerate the library choices under the illustrative WBS 1.2 policy."""
import json
from pathlib import Path

data = json.loads(Path(__file__).with_name("library.json").read_text(encoding="utf8"))
early, late = data["slots"]
choices = {"swap": (late, early), "keep": (early, late), "inaction": (early, None)}
results = {}
for case, facts in data["cases"].items():
    cutoff = facts["pickup"] if facts.get("verified") else data["van"]
    deadline = facts.get("branch_deadline", data["branch_deadline"])
    served = {}
    for name, (mobile, branch) in choices.items():
        if mobile == branch:
            raise ValueError("double booking")
        served[name] = [mobile <= cutoff, branch is not None and branch <= deadline]
    # Preserve access first, then meet the branch deadline and prefer its request.
    viable = [name for name, pair in served.items() if all(pair)]
    results[case] = dict(served=served, decision=viable[0] if viable else "preserve and escalate")
print(json.dumps(results, indent=2))
