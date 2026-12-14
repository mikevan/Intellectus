"""Compose scheduled module calls into a replayable temporal/1 history."""
from temporal_schema import digest, keys, mapping, name, require, validate


def compose(schema, packet, contract, modules):
    """No execution or rescheduling. Links refer to specific completed event instances."""
    keys(contract, "schema modules links goals")
    require(contract["schema"] == digest(schema), "schema")
    goals = contract["goals"]
    require(mapping(goals) and set(goals) == set(schema["initial"])
            and all(map(name, goals.values())), "goals")
    declarations = contract["modules"]
    require(mapping(declarations) and mapping(modules) and set(modules) == set(declarations), "modules")
    calls = {}
    for module, entries in modules.items():
        require("/" not in module and mapping(declarations[module])
                and type(entries) is list and entries, "module")
        local = set()
        for call in entries:
            keys(call, "id start end exception")
            ident = call["id"]
            require(name(ident) and "/" not in ident and ident not in local, "identity")
            local.add(ident)
            require(ident in declarations[module], "undeclared call")
            spec = declarations[module][ident]
            keys(spec, "party operation")
            party, action = spec["party"], spec["operation"]
            require(name(action) and action in schema["operations"] and name(party)
                    and party in schema["operations"][action]["parties"], "binding")
            a, b = call["start"], call["end"]
            require(type(a) is int and type(b) is int and 0 <= a < b <= 1440, "interval")
            op = schema["operations"][action]
            error = call["exception"]
            if error is None:
                post = next(x["post"] for x in op["return"] if b <= x["through"])
            else:
                require(name(error) and error in op["throw"], "exception")
                post = op["throw"][error]
            key = module + "/" + ident
            calls[key] = dict(id=key, party=party, operation=action, start=a, end=b,
                              before=op["pre"], after=post, outcome="return" if error is None else "throw",
                              exception=error, evidence=op["evidence"])
        require(local == set(declarations[module]), "missing call")

    links = contract["links"]
    require(type(links) is list, "links")
    edges = set()
    for link in links:
        keys(link, "producer consumer state outcome")
        a,b = link["producer"], link["consumer"]
        require(name(a) and name(b) and a in calls and b in calls and a != b, "dependency")
        require((a,b) not in edges, "duplicate link")
        edges.add((a,b))
        source, target = calls[a], calls[b]
        require(source["end"] <= target["start"], "dependency order")
        require(source["outcome"] == link["outcome"], "dependency outcome")
        require(source["after"] == link["state"], "dependency state")

    # Each state transition must consume the most recent write, even when a
    # failed attempt leaves the same state as an earlier successful operation.
    events = sorted(calls.values(), key=lambda e: (e["start"],e["id"]))
    last = {}
    final = schema["initial"].copy()
    for event in events:
        party = event["party"]
        if party in last:
            require((last[party],event["id"]) in edges, "missing handoff")
        last[party] = event["id"]
        final[party] = event["after"]
    trace = dict(schema=contract["schema"], events=events, final=final)
    validate(schema, trace, packet)
    # Cross-party requirements are state reads at the consumer's start.
    for link in links:
        producer, consumer = calls[link["producer"]], calls[link["consumer"]]
        if producer["party"] != consumer["party"]:
            require(not any(e["party"] == producer["party"] and e["start"] >= producer["end"]
                            and e["end"] <= consumer["start"] for e in events), "stale dependency")
    unmet = {p:goal for p,goal in goals.items() if final[p]!=goal}
    return dict(trace=trace, unmet=unmet, links=links, contract=digest(contract),
                inputs={k:digest(v) for k,v in modules.items()}, trace_digest=digest(trace))
