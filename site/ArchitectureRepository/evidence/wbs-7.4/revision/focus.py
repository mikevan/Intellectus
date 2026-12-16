"""Synthetic 7.2 policy exercise. No execution authority."""


def assess_impacts(case):
    impacts = {key: case.get(key) for key in ("health", "safety")}
    if "access" in case and case.get("area") in impacts:
        access = {"remove": "harm", "retain": "clear"}.get(case["access"], "unknown")
        if case["area"] in case:
            impacts["access"] = access
        else:
            impacts[case["area"]] = access
    return impacts


def decide(case):
    impacts = assess_impacts(case)
    harms = [key for key, value in impacts.items() if value == "harm"]
    if harms:
        return "decline", "Direct harm to " + " and ".join(harms)
    dignity = check_people(case) if case.get("area") == "dignity" else None
    if dignity and dignity[0] == "decline":
        return dignity
    if any(value != "clear" for value in impacts.values()):
        return "hold", "Resolve health and safety first"
    if case.get("area") in ("health", "safety"):
        return "reviewed", "Essential protection preserved"
    return dignity or ("hold", "Unrecognized context")


def check_people(case):
    if case.get("purpose") in ("retaliation", "humiliation"):
        return "decline", "Abusive purpose"
    if case.get("boundary") == "violated":
        return "decline", "Express boundary"
    permissions = case.get("permissions") or []
    if any(p in ("refused", "withdrawn", "coerced") for p in permissions):
        return "decline", "Refusal, withdrawal or coercion"
    if not permissions or len(permissions) != case.get("people"):
        return "hold", "Account for everyone"
    if any(p != "specific" for p in permissions):
        return "hold", "Verify permission for this use"
    return check_scope(case)


def check_scope(case):
    if case.get("action") not in ("create", "edit", "reuse", "share"):
        return "hold", "Clarify use"
    if case.get("audience") != "agreed" or case.get("boundary") != "respected":
        return "hold", "Check audience and boundaries"
    if case.get("practice") != "default":
        if case.get("practice") != "known" or case.get("accepted") is not True:
            return "hold", "Keep conservative Western privacy default"
    return "reviewed", "Conditions met for this use only"
