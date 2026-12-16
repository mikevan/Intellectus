"""Adapt archived schedules and scripted stimuli outside the actor policies."""
from pathlib import Path
import json
from actors import Event
from policies import simulate


def read(path):
    return json.loads(Path(path).read_bytes())


def clock():
    original = read("simulation.direct.json")
    def ledger(name):
        return {row["call"]: row for row in original[name]["ledger"]}
    def duration(trip):
        return trip["end"] - trip["start"]
    prefix = "harmful/allowed-241/"
    fallback = ledger(prefix + "fallback")
    repair = ledger(prefix + "repair")["repair"]
    branch = ledger(prefix + "none")["branch"]
    if branch != ledger("control/second courier")["branch"]:
        raise ValueError("Branch schedules disagree")
    return dict(failure=fallback["primary"]["end"], ready=branch["start"],
                fallback=duration(fallback["fallback"]), branch=duration(branch),
                repair_at=repair["start"], repair=duration(repair))


def signals(kind):
    if kind == "none":
        return []
    events = [Event("proposal", "request-backup")]
    if kind == "delayed":
        events.append(Event("review", "released", 1))
    elif kind != "pending":
        events.append(Event("review", kind))
    return events


def run(case):
    return simulate(read("actors.json"), clock(), case, signals(case["signal"]))


def replay(output):
    cases = read("cases.json")
    trace = {name: run(case) for name, case in cases.items()}
    actual = {name: record["result"] for name, record in trace.items()}
    output.mkdir()
    for name, data in [("trace", trace), ("actual", actual)]:
        (output / (name + ".json")).write_bytes((json.dumps(data, indent=2)+"\n").encode())
    expected = read("expected.json")
    if list(actual) != list(expected) or actual != expected:
        raise ValueError("Unexpected result in " + str(output))
    return read(output / "trace.json")


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
