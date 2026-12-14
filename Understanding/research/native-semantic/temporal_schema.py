"""Executable temporal schema v1. Validate one bounded trace against declared rules."""
from hashlib import sha256
import json


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def keys(obj, fields):
    require(type(obj) is dict and set(obj) == set(fields.split()), "fields")


def positive(value):
    return type(value) is int and value > 0


def name(value):
    return type(value) is str and bool(value.strip())


def mapping(obj):
    return type(obj) is dict and bool(obj) and all(map(name, obj))


def validate(schema, trace, packet):
    """Return terminal states. Time intervals are [start,end), with commits before starts."""
    keys(schema, "version case unit packet source initial resources operations")
    require(schema["version"] == "temporal/1", "version")
    require(schema["packet"] == digest(packet) and schema["case"] == packet["case"]
            and schema["unit"] == packet["unit"], "packet")
    require(schema["source"] == "DECLARED", "source")
    initial = schema["initial"]
    require(mapping(initial) and set(initial) == set(packet["scope"])
            and all(map(name, initial.values())), "scope")
    capacity = schema["resources"]
    require(mapping(capacity) and all(map(positive, capacity.values())), "capacity")
    ops = schema["operations"]
    require(mapping(ops), "operations")
    for op in ops.values():
        keys(op, "parties pre uses return throw evidence")
        permitted = op["parties"]
        require(type(permitted) is list and permitted and all(map(name, permitted))
                and set(permitted) <= set(initial), "scope")
        require(name(op["pre"]) and mapping(op["uses"]), "operation")
        for resource, units in op["uses"].items():
            require(resource in capacity and positive(units) and units <= capacity[resource], "demand")
        require(name(op["evidence"]) and op["evidence"] in packet["evidence"], "provenance")
        exceptions = op["throw"]
        require(type(exceptions) is dict and all(map(name, exceptions))
                and all(map(name, exceptions.values())), "exception")
        guards = op["return"]
        require(type(guards) is list and len(guards)>0, "branches")
        previous = -1
        for branch in guards:
            keys(branch, "through post")
            require(type(branch["through"]) is int and previous < branch["through"]
                    and name(branch["post"]), "branches")
            previous = branch["through"]
        require(previous == 1440, "branches")

    keys(trace, "schema events final")
    require(trace["schema"] == digest(schema), "schema")
    events = trace["events"]
    require(type(events) is list and events, "events")
    timeline = []
    seen = set()
    for event in events:
        keys(event, "id party operation start end before after outcome exception evidence")
        key, party, action = event["id"], event["party"], event["operation"]
        require(name(key) and key not in seen, "identity")
        seen.add(key)
        require(name(party) and party in initial and name(action) and action in ops, "identity")
        op = ops[action]
        require(party in op["parties"], "scope")
        require(event["evidence"] == op["evidence"], "provenance")
        start, end = event["start"], event["end"]
        require(type(start) is int and type(end) is int and 0 <= start < end <= 1440, "interval")
        timeline.extend([(start, 1, key, event), (end, 0, key, event)])

    state = initial.copy()
    free = capacity.copy()
    active = set()
    for _, opening, _, event in sorted(timeline):
        party = event["party"]
        op = ops[event["operation"]]
        if opening:
            require(party not in active, "concurrent write")
            require(state[party] == op["pre"] == event["before"], "precondition")
            active.add(party)
            for resource, units in op["uses"].items():
                free[resource] -= units
                require(free[resource] >= 0, "over capacity")
        else:
            error = event["exception"]
            if event["outcome"] == "return":
                require(error is None, "exception")
                expected = next(b["post"] for b in op["return"] if event["end"] <= b["through"])
            else:
                require(event["outcome"] == "throw" and name(error) and error in op["throw"], "exception")
                expected = op["throw"][error]
            require(event["after"] == expected, "postcondition")
            state[party] = expected
            active.remove(party)
            for resource, units in op["uses"].items():
                free[resource] += units
    require(state == trace["final"], "final state")
    return state
