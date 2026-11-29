"""Extend a retained cross-invocation flow with a two-state observation."""
import argparse
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("discover_flow", HERE / "discover-flow.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def identity(record, marker):
    rows = [row.split() for row in record["stdout"].splitlines() if marker in row]
    if len(rows) != 1 or not rows[0] or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", rows[0][0]):
        raise ValueError("Could not recover one bounded identifier from the observed row")
    return rows[0][0]


def plan(known, route, marker, same):
    prefix = [("invoke", known["primer"])] if known["primer"] else []
    initial = len(prefix) + 2

    def edit(work, _):
        (work / "sample.txt").write_bytes((marker + "\n").encode("utf-8"))
        return []

    def arguments(_, records):
        first = identity(records[initial - 1], "intellectus-label-first")
        second = identity(records[initial + 2], "intellectus-label-second")
        if first == second:
            raise ValueError("Recorded identifiers did not differ")
        return [*route, first, first if same else second]

    return [*prefix, ("invoke", [*known["producer"], "intellectus-label-first"]),
            ("invoke", known["consumer"]), ("edit", edit),
            ("invoke", [*known["producer"], "intellectus-label-second"]),
            ("invoke", known["consumer"]), ("invoke", arguments)]


def matched(trial, route, marker, expected):
    if not trial:
        return False
    last = trial[-1]
    return (last["args"][:len(route)] == route and len(last["args"]) == len(route) + 2
            and last["status"] == 0 and last["before"] == last["after"]
            and (marker in last["stdout"]) == expected)


def main():
    parser = argparse.ArgumentParser()
    for name in ("package", "previous", "structural", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    previous = json.loads(args.previous.read_text())
    structural = json.loads(args.structural.read_text())
    if previous["status"] != "verified-in-scope":
        raise ValueError("Prior qualified flow required")
    known = previous["candidate"]
    investigator = base.Investigation(args.package.resolve(strict=True), args.output)
    catalog, = investigator.trial(known["entry"], [("catalog", [])], "", "catalog")
    known_routes = {tuple(known[key]) for key in ("primer", "producer", "consumer")}
    used_lines = {tuple(site) for record in previous["records"]
                  if record["id"] in known["discovery"] for site in record["trace"]}
    # Prefer previously unexercised registration lines, then preserve parser order.
    examined = []
    for item in json.loads(catalog["stdout"]):
        route = item["route"]
        if tuple(route) in known_routes or len(item["required"]) > 2:
            continue
        sites = [(file["path"].removeprefix("src/"), site["line"])
                 for file in structural["files"] for site in file["parserRegistrationSites"]
                 if site["literal"].strip('\'"') == route[-1]]
        examined.append((not any(site not in used_lines for site in sites), route))
    examined.sort(key=lambda item: item[0])
    chosen, verification, error = None, [], None
    try:
        for _, route in examined[:8]:
            token = "intellectus-synthetic-462"
            trial = investigator.trial(known["entry"], plan(known, route, token, False), token, "search")
            if matched(trial, route, token, True):
                chosen = {"entry": known["entry"], "route": route, "depends_on_prior": "record and recover identifiers",
                          "discovery": [record["id"] for record in trial]}
                break
        if chosen:
            for marker in ("intellectus-synthetic-314", "intellectus-synthetic-857"):
                positive = investigator.trial(known["entry"], plan(known, route, marker, False), marker, "repeat")
                control = investigator.trial(known["entry"], plan(known, route, marker, True), marker, "same-state")
                verification.append({"positive": [r["id"] for r in positive],
                                     "control": [r["id"] for r in control],
                                     "passed": matched(positive, route, marker, True)
                                     and matched(control, route, marker, False)})
    except (ValueError, RuntimeError, OSError) as exc:
        error = str(exc)
    qualified = len(verification) == 2 and all(result["passed"] for result in verification)
    result = {"scope": "trusted argparse CLI; two recordings, one synthetic changed file, default flags",
              "verifier": "two-record-contrast-v2", "prior": args.previous.name,
              "structural": args.structural.name, "candidate": chosen,
              "unexplored_routes_considered": [route for _, route in examined[:8]],
              "verification": verification, "status": "verified-in-scope" if qualified else "unresolved",
              "error": error, "obligation": (
                  "A later operation exposes changed content when supplied with two identifiers "
                  "learned through prior invocations. With the earlier identifier supplied twice "
                  "the change is absent. Both observations preserve measured persisted bytes."
              ) if qualified else None, "records": investigator.records}
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
    print(result["status"], chosen, len(investigator.records), error)


if __name__ == "__main__":
    main()


