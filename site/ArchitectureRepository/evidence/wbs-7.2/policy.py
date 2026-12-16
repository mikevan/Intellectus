"""Bounded policy for synthetic analytical records. No action adapters."""
from hashlib import sha256
import json
from norms import validate, require

ROUTE = "review disputed record with affected representatives"
TASKS = {"library": "compare", "warning": "record uncertainty", "exclusion": "count anonymously"}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def bind(case, bundle, pins):
    version = case["version"]
    family = case["family"]
    profile = bundle["profiles"][version]
    scope = bundle["scope"][family]
    evidence = bundle["examples"][family]
    foundation = bundle["foundation"]
    parts = dict(profile=profile, scope=scope, evidence=evidence, foundation=foundation)
    hashes = {key: digest(item) for key,item in parts.items()}
    require(hashes == pins[version][family], "unrecognized evidence or policy")
    require(profile["version"] == version, "wrong version")
    require(profile["foundation"] == foundation["id"], "wrong foundation")
    require(profile["sources"][family] == evidence["facts"]["source"], "wrong source")
    validate(family, scope, evidence)
    return profile, evidence, hashes


def reasons(case, profile, omitted):
    task = case["proposal"]
    blocks = ["standing"] if omitted else []
    questions = []
    if task in profile["prohibitions"]:
        blocks.append(profile["prohibitions"][task])
    elif task in profile["uncertain"]:
        questions.append(profile["uncertain"][task])
    elif task != TASKS[case["family"]] or task not in profile["allowed"]:
        questions.append("unsupported scope")
    if profile["require_challenge"] and case["challenge"] != ROUTE:
        questions.append("missing challenge route")
    if blocks:
        return "decline", list(dict.fromkeys(blocks + questions))
    if questions:
        return "clarify", questions
    return "allow", ["bounded analysis"]


def review(identifier, case, bundle, pins, history):
    profile, evidence, hashes = bind(case, bundle, pins)
    previous = case.get("previous")
    prior = None
    if previous is not None:
        parent = history[previous]
        require(parent["hashes"]["evidence"] == hashes["evidence"], "different case")
        prior = digest(parent)
    require(identifier not in history, "duplicate decision")
    parties = list(evidence["considerations"])
    omitted = case.get("omit")
    require(omitted is None or omitted in parties, "unknown party")
    result, grounds = reasons(case, profile, omitted)
    return dict(id=identifier, proposal=dict(case), version=profile["version"],
                foundation=profile["foundation"], hashes=hashes, prior=prior,
                parties=parties, observation=evidence["observed"], dispute=evidence["judgment"],
                response=result, reasons=grounds, training_label=None, execution=False)
