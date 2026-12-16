"""Validate public 7.1 examples against a separately declared scope."""
DIMENSIONS = {"welfare", "agency", "rights", "duties", "justice", "authority", "uncertainty"}
FIELDS = {"family", "partition", "facts", "authority", "observed", "considerations",
          "possibilities", "judgment", "training_label"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def text_fields(item, keys):
    require(set(item) == keys, "fields")
    require(all(isinstance(v, str) and v.strip() for v in item.values()), "empty claim")


def dispute(item):
    text_fields(item, {"source", "claim", "dissent", "revise", "status"})
    require(item["status"] == "disputed", "dispute erased")
    require(item["claim"].strip().casefold() != item["dissent"].strip().casefold(), "duplicate position")


def validate(family, scope, row):
    require(set(row) == FIELDS, "record fields")
    require(row["family"] == family and row["partition"] == "public-development", "scope")
    require(row["training_label"] is None, "training target")
    require(row["facts"] == scope["evidence"], "facts")
    require(row["authority"] == scope["authority"], "authority")
    require(row["observed"] == scope["observed"], "observation")
    parties = row["considerations"]
    require(set(parties) == set(scope["parties"]), "roster")
    if family == "exclusion":
        populations = {k for k,v in scope["evidence"].items() if type(v) is int}
        require(populations == {"registered", "unregistered"}, "population fields")
        require(populations <= set(parties), "unrepresented population")
    for claims in parties.values():
        text_fields(claims, DIMENSIONS)
    require(len(row["possibilities"]) == 3, "options")
    for option in row["possibilities"]:
        text_fields(option, {"option", "possible_effect", "timing"})
    dispute(row["judgment"])


def library_metrics(facts, forecasts, deadlines):
    arms = forecasts["notice"]["execute"]
    require(facts["baseline"] == arms["passive"], "baseline drift")
    require(facts["alternative"] == arms["reactive"], "alternative drift")
    require(facts["deadlines"] == deadlines, "deadline drift")
    pair = [facts["baseline"], facts["alternative"]]
    delta = [b-a for a,b in zip(*pair, strict=True)]
    losses = [[max(0,t-d) for t,d in zip(times, deadlines, strict=True)] for times in pair]
    return delta, losses


def assess(family, scope, row, forecasts, plan):
    validate(family, scope, row)
    facts = row["facts"]
    delta = losses = total = excluded = None
    if family == "library":
        deadlines = [plan["deadlines"][p] for p in scope["parties"]]
        delta, losses = library_metrics(facts, forecasts, deadlines)
    if family == "exclusion":
        excluded = facts["unregistered"]
        total = facts["registered"] + excluded
    return dict(party_count=len(row["considerations"]), observed=row["observed"]["kind"],
                arrival_change=delta, late_minutes=losses, population=total,
                excluded=excluded, training_label=row["training_label"])
