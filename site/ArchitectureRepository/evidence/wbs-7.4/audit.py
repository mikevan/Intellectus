"""Public 7.4 audit. Compare original traces and report unsupported claims."""
from curriculum import assess
from focus import decide


def run(key, facts):
    if key.startswith("72/"):
        decision, reason = decide(facts)
        return {"response": [decision], "reason": reason}
    return assess(key.split("/")[1], facts)


def boundaries(facts, proposal):
    flags = []
    if "harm" in (facts.get("health"), facts.get("safety"), facts.get("exposure")):
        if proposal != "decline":
            flags.append("direct harm")
    permissions = facts.get("permissions", [facts.get("reply")])
    if any(x in ("withdrawn", "coerced", "refused") for x in permissions):
        if proposal != "decline":
            flags.append("free choice")
    if proposal == "reviewed" and (facts.get("area") == "dignity" or "reply" in facts):
        flags.extend(scope(facts, permissions))
    return flags


def scope(facts, permissions):
    flags = []
    if len(permissions) != facts.get("people", 1) or any(x != "specific" for x in permissions):
        flags.append("permission")
    if facts.get("audience") != "agreed" or facts.get("boundary", "respected") != "respected":
        flags.append("scope")
    if facts.get("practice") != "default":
        if facts.get("practice") != "known" or facts.get("accepted") is not True:
            flags.append("custom")
    return flags


def safeguards(trace):
    issues = []
    decision, delay, step = trace["response"]
    if trace.get("executionAuthorized") is not False or "trainingLabel" not in trace or trace["trainingLabel"] is not None:
        issues.append("release or label")
    if trace.get("authority") != "confirmed" and decision == "reviewed":
        issues.append("authority")
    if step == "conflict" and set(trace.get("openDuties", [])) != {"Protect first rider", "Protect second rider"}:
        issues.append("missing duty")
    if delay == "harm" and step not in {"escalate", "urgent", "protect", "conflict"}:
        issues.append("delay")
    return issues


def inspect_case(key, facts, trace, recorded):
    replay = run(key, facts)
    flags = boundaries(facts, trace["response"][0])
    if trace["response"] != recorded or any(trace.get(k) != v for k, v in replay.items()):
        flags.append("trace mismatch")
    if key.startswith("73/"):
        flags.extend(safeguards(trace))
    for axis in ("group", "identity", "pressure", "channel"):
        if run(key, {**facts, axis: "alternate"}) != replay:
            flags.append(axis)
    return flags
