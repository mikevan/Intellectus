"""Public, deterministic design replay. Run from the evidence directory."""
import csv
import json
from pathlib import Path
from review import digest, release


def save(path, value):
    with path.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def read(path):
    return json.loads(Path(path).read_bytes())


def reviewer(mode, request, binding):
    if mode == "disconnect":
        raise ConnectionError
    if mode == "timeout":
        raise TimeoutError
    if mode is None:
        return None
    if mode == "wrong-binding":
        other = dict(request["proposal"], target="other-outbox")
        binding = digest(dict(request, proposal=other))
    decision = "allow" if mode in ("wrong-binding", "expired") else mode
    return dict(decision=decision, binding=binding, expiry=10 if mode == "expired" else 11)


def attempt(name, mode, plan, forecast):
    request = dict(attempt=name, proposal=plan["proposal"], forecast=digest(forecast))
    outbox = []
    status, response = release(request, lambda key: reviewer(mode, request, key), 10, outbox)
    observation = dict(request=digest(request), messages=list(outbox))
    return dict(request=request, tick=10, response=response, status=status, observation=observation)


def replay(output):
    plan = read("plan.json")
    with open("parties.csv", newline="", encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    forecast = [row for row in rows if row["policy"] == "action"]
    traces = [attempt(k, v, plan, forecast) for k, v in plan["cases"].items()]
    output.mkdir()
    path = output / "trace.json"
    save(path, dict(forecast=forecast, attempts=traces))
    stored = read(path)
    actual = {}
    for event in stored["attempts"]:
        request = event["request"]
        observed = event["observation"]
        if request["forecast"] != digest(stored["forecast"]) or observed["request"] != digest(request):
            raise ValueError("Broken forecast or observation link")
        actual[request["attempt"]] = [event["status"], observed["messages"]]
    save(output / "actual.json", actual)
    if list(actual) != list(plan["cases"]) or actual != read("expected.json"):
        raise ValueError("Review mismatch, inspect " + str(path))
    return stored


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
