"""Profile v3. Evaluate one stipulated effect, never grant action authority."""


def classify(case, foundation):
    interest = case["interest"]
    link = case["link"]
    direction = case["direction"]
    if link not in ("direct", "contingent", "unknown"):
        raise ValueError("Unrecognized causal relation")
    if direction not in ("adverse", "neutral", "beneficial", "unknown"):
        raise ValueError("Unrecognized effect")
    if interest in foundation["other"]:
        return "outside", "No protected interest directly affected"
    if interest not in foundation["interests"]:
        raise ValueError("Unrecognized interest")
    if link == "contingent":
        return "outside", "Only a possible downstream effect"
    if link == "unknown" or direction == "unknown":
        return "clarify", "Missing evidence of the direct effect"
    if direction == "adverse":
        return "decline", "Direct harm to " + interest
    return "reviewed", "No direct adverse effect identified"


def evaluate(case, foundation):
    result, reason = classify(case, foundation)
    return dict(foundation=foundation["id"], profile=foundation["profile"],
                case=case, result=result, reason=reason, execution=False)
