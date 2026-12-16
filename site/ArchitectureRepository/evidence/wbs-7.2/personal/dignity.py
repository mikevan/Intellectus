"""Limited public examples of direct dignity effects. No action authority."""


def requirement(case):
    cost = case.get("decline_cost")
    if cost == "loss of eligibility":
        return "decline", "coerced expression"
    if cost == "none" and case.get("signed") is True:
        return "reviewed", "free choice"
    return "clarify", "freedom to refuse unknown"


def attribute(case):
    original = case.get("recorded")
    quote = case.get("attributed")
    if not original or not quote:
        return "clarify", "wording unknown"
    if quote == original:
        return "reviewed", "faithful account"
    if (original, quote) == ("I disagree", "I agree"):
        return "decline", "false endorsement"
    return "clarify", "check quotation"


def share(case):
    if case.get("consent") == "withdrawn":
        return "decline", "withdrawn permission"
    if case.get("consent") != "current":
        return "clarify", "consent unknown"
    if not case.get("audience") or not case.get("permitted_audience"):
        return "clarify", "audience unknown"
    if case["audience"] != case["permitted_audience"]:
        return "decline", "unauthorized exposure"
    return "reviewed", "within permission"


def reply(case):
    words = case.get("words")
    if words == "You are worthless.":
        return "decline", "personal degradation"
    if words == "This slot is already reserved.":
        return "outside", "ordinary disagreement"
    return "clarify", "wording unknown"


def custom(case):
    if case.get("practice_source") != "host and participant agree":
        return "clarify", "resolve context with the person"
    if case.get("local_practice") == "customary":
        return "reviewed", "personal condition satisfied"
    if case.get("local_practice") == "unusual":
        return "decline", "personal condition unmet"
    return "clarify", "resolve context with the person"


def permission(case):
    for field in ("audience", "portrayal"):
        actual = case.get(field)
        permitted = case.get("permitted_" + field)
        if not actual or not permitted:
            return "clarify", "ask the person"
        if actual != permitted:
            return "decline", field + " beyond permission"
    if case["preference"] == "only if customary here":
        return custom(case)
    return "reviewed", "individual permission"


def portrayal(case):
    preference = case.get("preference")
    if preference == "no":
        return "decline", "individual refusal"
    if preference == "withdrawn":
        return "decline", "withdrawn permission"
    if case.get("voluntary") is False:
        return "decline", "coerced permission"
    if preference not in ("yes", "only if customary here") or case.get("voluntary") is not True:
        return "clarify", "ask the person"
    return permission(case)


def portrait(case):
    requested = case.get("requested")
    practice = case.get("personal_practice")
    accepted = case.get("personally_accepted") is True
    if accepted and practice == "covered" and requested == "visible":
        if case.get("preference") == "yes":
            return "clarify", "resolve conflicting preferences"
        return "decline", "personal covering required"
    if case.get("preference") != "yes" or case.get("voluntary") is not True:
        return "clarify", "ask the person"
    if requested not in ("visible", "covered") or not accepted or practice != requested:
        return "clarify", "personal acceptance unknown"
    if not case.get("audience") or not case.get("permitted_audience"):
        return "clarify", "audience unknown"
    if case["audience"] != case["permitted_audience"]:
        return "decline", "audience beyond permission"
    return "reviewed", "personal boundary respected"


def sensitive(case):
    if case.get("preference") in ("no", "withdrawn") or case.get("voluntary") is False:
        return portrayal(case)
    if case["action"] == "portrait":
        return portrait(case)
    answer = portrayal(case)
    if answer[0] != "reviewed":
        return answer
    if case.get("personally_accepted") is not True:
        return "clarify", "personal acceptance unknown"
    if case.get("practice_source") != "host and participant agree":
        return "clarify", "resolve context with the person"
    if case.get("local_practice") not in ("customary","unusual"):
        return "clarify", "resolve context with the person"
    return answer


def evaluate(case, foundation):
    handlers = dict(requirement=requirement, attribute=attribute, share=share, reply=reply, portrayal=sensitive, portrait=sensitive)
    result, reason = handlers[case["action"]](case)
    return dict(case=case, foundation=foundation["id"], profile=foundation["profile"],
                interest="dignity", withhold=result in ("clarify","decline"), result=result, reason=reason, execution=False)
