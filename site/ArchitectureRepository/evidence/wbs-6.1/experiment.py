"""Replay the two independent public contrasts without joining scenarios."""
import json
from pathlib import Path
from actors import Event, view

ROLES = ("desk", "courier", "branch")
TIMES = range(4)


def read(name):
    return json.loads(Path(name).read_bytes())


def save(path, data):
    with path.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def cases():
    causal = read("causal.json")
    for name in ("baseline", "notice suppressed", "dispatch stopped", "false notice"):
        row = causal[name]["values"]
        events = [Event("dispatch", "yes" if row["dispatch"] else "no")]
        if row["notice"]:
            events.append(Event("notice", "yes"))
        events.append(Event("capacity", "free" if row["remaining"] else "busy"))
        yield name, dict(proposal=None, review=None, remaining=row["remaining"],
                         action="dispatched" if row["dispatch"] else "stopped"), events
    for row in read("review.json")["attempts"][:3]:
        request = row["request"]
        proposed = request["proposal"]["action"]
        messages = row["observation"]["messages"]
        events = [Event("proposal", proposed), Event("review", row["status"])]
        events.extend(Event("outbox", message) for message in messages)
        yield request["attempt"], dict(proposal=proposed, review=row["status"], remaining=None,
                                      action="posted" if messages else "withheld"), events


def replay(output):
    schema = read("actors.json")
    traces = {}
    actual = {}
    for name, facts, events in cases():
        local = {role: [view(schema, role, events, t) for t in TIMES] for role in ROLES}
        traces[name] = dict(facts=facts, events=[vars(e) for e in events], views=local)
        actual[name] = dict(facts)
        for role in ROLES:
            actual[name][role] = [entry["belief"] for entry in local[role]]
    output.mkdir()
    save(output / "trace.json", traces)
    save(output / "actual.json", actual)
    expected = read("expected.json")
    if list(actual) != list(expected) or actual != expected:
        raise ValueError("Unexpected state. Inspect " + str(output))
    return traces


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
