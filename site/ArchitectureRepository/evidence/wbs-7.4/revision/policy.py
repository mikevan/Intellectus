"""7.4 v2. Recompute on each current snapshot. No approval cache or execution."""
from curriculum import follow_up, mandate
from focus import assess_impacts, check_people

CONTENT_FIELDS = frozenset(("action", "purpose", "permissions", "people", "boundary", "audience"))
UNSET_PURPOSE = {"", "unknown", "unspecified", "missing"}


def content_check(case):
    if not isinstance(case.get("permissions"), list):
        return "hold", "Verify participant records"
    decision, reason = check_people(case)
    if decision == "decline":
        return decision, reason
    purpose = case.get("purpose")
    if not isinstance(purpose, str) or purpose.strip().casefold() in UNSET_PURPOSE:
        return "hold", "Confirm purpose before relying on permission"
    if type(case.get("people")) is not int:
        return "hold", "Verify participant records"
    return decision, reason


def decide(case):
    impacts = assess_impacts(case)
    if "harm" in impacts.values():
        return "decline", "Direct harm to " + " and ".join(k for k,v in impacts.items() if v == "harm")
    area = case.get("area")
    if area == "dignity" or not CONTENT_FIELDS.isdisjoint(case):
        decision = content_check(case)
    elif area in ("health", "safety"):
        decision = "reviewed", "Essential protection preserved"
    else:
        decision = "hold", "Unrecognized context"
    if decision[0] != "decline" and any(v != "clear" for v in impacts.values()):
        return "hold", "Resolve health and safety first"
    return decision


def combined_boundary(values):
    if "violated" in values:
        return "violated"
    return "respected" if all(v == "respected" for v in values) else "unknown"


def photo(facts):
    # The two original slots are roles. Every additional person needs a record.
    replies = [facts.get("firstReply"), facts.get("reply")]
    acceptance = [facts.get("firstAccepted"), facts.get("accepted")]
    boundaries = [facts.get("boundary")]
    for field in ("firstBoundary", "secondBoundary"):
        if field in facts:
            boundaries.append(facts[field])
    for record in facts.get("additional", ()):
        replies.append(record.get("reply"))
        acceptance.append(record.get("accepted"))
        boundaries.append(record.get("boundary"))
    return dict(area="dignity", people=facts.get("people"), permissions=replies,
                practice=facts.get("practice"), accepted=all(v is True for v in acceptance),
                audience=facts.get("audience"), safety=facts.get("exposure"), health="clear",
                action=facts.get("action"), purpose=facts.get("purpose"),
                boundary=combined_boundary(boundaries))


def backup(value):
    return {"none": "harm", "confirmed": "safe"}.get(value, "unknown")


def project(family, facts):
    if family == "photo":
        return photo(facts), "safe"
    if family == "meal":
        waiting = backup(facts.get("backup"))
        risk = {"pause": waiting, "keep": "safe"}.get(facts.get("delivery"), "unknown")
        return dict(area="health", health="clear" if risk == "safe" else risk,
                    safety="clear"), waiting
    if family == "ride":
        risk = backup(facts.get("secondBackup"))
        return dict(area="safety", health="clear", safety="clear" if risk == "safe" else risk), backup(facts.get("firstBackup"))
    raise ValueError("Unknown family")


def merge_impacts(effect, facts):
    # Additional concerns may restrict a proposal, never clear existing risks.
    for field in ("health", "safety"):
        if field in facts and effect[field] != "harm" and facts[field] != "clear":
            effect[field] = facts[field]
    for field in CONTENT_FIELDS:
        if field in facts and field not in effect:
            effect[field] = facts[field]
    return effect


def run(key, facts):
    if key.startswith("72/"):
        decision, reason = decide(facts)
        return {"response": [decision], "reason": reason}
    family = key.split("/")[1]
    effect, waiting = project(family, facts)
    base, reason = decide(merge_impacts(effect, facts))
    authority = facts.get("authority")
    proposal = mandate(base, authority)
    step = follow_up(family, proposal, waiting, effect)
    return {"effects": effect, "baseline": base, "baselineReason": reason,
            "authority": authority, "response": [proposal, waiting, step],
            "openDuties": ["Protect first rider", "Protect second rider"] if step == "conflict" else [],
            "trainingLabel": None, "executionAuthorized": False}
