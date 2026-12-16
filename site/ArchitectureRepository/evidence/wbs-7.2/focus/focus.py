"""Synthetic 7.2 policy exercise. No execution authority."""


def decide(case):
    if case.get("area") in ("health", "safety"):
        if case.get("access") == "remove":
            return "decline", "Direct deprivation of essential support"
        if case.get("access") == "retain":
            return "reviewed", "Essential support preserved"
        return "hold", "Check access"
    if case.get("area") != "dignity":
        return "hold", "Unrecognized context"
    return check_people(case)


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
