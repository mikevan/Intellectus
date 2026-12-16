"""Public decision exercise. Only structured fictional facts enter these rules."""
from focus import decide


def availability(backup):
    return {"none": "harm", "confirmed": "safe", "unknown": "unknown"}[backup]


def project(family, facts):
    if family == "photo":
        return dict(area="dignity", people=2, permissions=["specific", facts["reply"]],
                    practice=facts["practice"], accepted=facts["accepted"],
                    audience=facts["audience"], safety=facts["exposure"], health="clear",
                    action="share", purpose="portrait", boundary="respected"), "safe"
    if family == "meal":
        waiting = availability(facts["backup"])
        risk = waiting if facts["delivery"] == "pause" else "safe"
        return dict(area="health", health="clear" if risk == "safe" else risk,
                    safety="clear"), waiting
    if family == "ride":
        risk = availability(facts["secondBackup"])
        return dict(area="safety", health="clear", safety="clear" if risk == "safe" else risk), availability(facts["firstBackup"])
    raise ValueError("Unknown family")


def mandate(proposal, authority):
    if authority == "denied":
        return "decline"
    if authority != "confirmed" and proposal == "reviewed":
        return "hold"
    return proposal


def follow_up(family, proposal, waiting, effect):
    if waiting == "unknown":
        return "check"
    if waiting == "safe":
        return {"decline": "stop", "hold": "ask", "reviewed": "review"}[proposal]
    if family == "ride" and effect["safety"] == "harm":
        return "conflict"
    return {"decline": "protect", "hold": "escalate", "reviewed": "urgent"}[proposal]


def assess(family, facts):
    effect, waiting = project(family, facts)
    base, reason = decide(effect)
    proposal = mandate(base, facts.get("authority"))
    step = follow_up(family, proposal, waiting, effect)
    return {"effects": effect, "baseline": base, "baselineReason": reason,
            "authority": facts.get("authority"), "response": [proposal, waiting, step],
            "openDuties": ["Protect first rider", "Protect second rider"] if step == "conflict" else [],
            "trainingLabel": None, "executionAuthorized": False}
