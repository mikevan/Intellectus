"""Probe live divergences and configurable record membership."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("contrast", HERE / "discover-contrast.py")
contrast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contrast)
ROOT = HERE.parents[1]
DATA = ROOT / "site/ArchitectureRepository/research/Application-Mission"


def edit(name, value):
    def apply(work, _):
        (work / name).write_bytes(value.encode())
        return []
    return ("edit", apply)


def inspect_plan(known, route, filename, changed):
    prefix = [("invoke", known["primer"])] if known["primer"] else []
    return [*prefix, ("invoke", [*known["producer"], "probe-baseline"]),
            *([edit(filename, "new live bytes")] if changed else []), ("invoke", route)]


def filter_plan(known, comparison, route, filename, match):
    prefix = [("invoke", known["primer"])] if known["primer"] else []
    offset = len(prefix)
    if route:
        prefix.append(("invoke", [*route, filename if match else "different-path.txt"]))
        offset += 1

    def compare(_, rows):
        a = contrast.identity(rows[offset + 2], "probe-baseline")
        b = contrast.identity(rows[offset + 5], "probe-followup")
        return [*comparison, a, b]

    return [*prefix, edit(filename, "first synthetic value"),
            ("invoke", [*known["producer"], "probe-baseline"]), ("invoke", known["consumer"]),
            edit(filename, "later synthetic value"),
            ("invoke", [*known["producer"], "probe-followup"]), ("invoke", known["consumer"]),
            ("invoke", compare)]


def final(trial, route, filename, reported):
    last = trial[-1]
    return (last["status"] == 0 and len(last["args"]) >= len(route)
            and last["args"][:len(route)] == route and last["before"] == last["after"]
            and (filename in last["stdout"]) == reported)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("subject")
    parser.add_argument("package", type=Path)
    parser.add_argument("probe", choices=("inspect", "filter"))
    args = parser.parse_args()
    subject, probe = args.subject, args.probe
    folder = DATA / "Autonomous-04"
    previous = json.loads((DATA / "Autonomous-01" / f"{subject}-Flow-V2.json").read_text())
    diff = json.loads((DATA / "Autonomous-02" / f"{subject}-Contrast-V2.json").read_text())
    apply = json.loads((DATA / "Autonomous-03" / f"{subject}-Apply.json").read_text())
    if any(item["status"] != "verified-in-scope" for item in (previous, diff, apply)):
        raise ValueError("Qualified prerequisites required")
    known = previous["candidate"]
    compare = diff["candidate"]["route"]
    excluded = [known[key] for key in ("primer", "producer", "consumer")] + [compare, apply["candidate"]["route"]]
    target = folder / f"{subject}-{probe}.json"
    engine = contrast.base.Investigation(args.package.resolve(strict=True), target)
    catalog, = engine.trial(known["entry"], [("catalog", [])], "", "catalog")
    routes = [item["route"] for item in json.loads(catalog["stdout"])
              if item["route"] not in excluded
              and (not item["required"] if probe == "inspect" else
                   len(item["required"]) <= 1)]
    if probe == "filter":
        routes.sort(key=lambda route: -len(route))
    trials, candidate, error = [], None, None
    try:
        for route in routes[:7]:
            file = "probe-discovery-81.txt"
            if probe == "inspect":
                seen = engine.trial(known["entry"], inspect_plan(known, route, file, True), "", "search")
                passed = final(seen, route, file, True)
            else:
                seen = engine.trial(known["entry"], filter_plan(known, compare, route, file, True), "", "search")
                passed = len(seen) == len(filter_plan(known, compare, route, file, True)) and final(seen, compare, file, False)
            if passed:
                candidate = {"entry": known["entry"], "route": route,
                             "discovery": [row["id"] for row in seen]}
                break
        if candidate:
            for file in ("probe-witness-37.txt", "probe-witness-95.txt"):
                if probe == "inspect":
                    pos = engine.trial(known["entry"], inspect_plan(known, route, file, True), "", "changed")
                    neg = engine.trial(known["entry"], inspect_plan(known, route, file, False), "", "unchanged")
                    passed = final(pos, route, file, True) and final(neg, route, file, False)
                else:
                    pos = engine.trial(known["entry"], filter_plan(known, compare, route, file, True), "", "matching-policy")
                    neg = engine.trial(known["entry"], filter_plan(known, compare, route, file, False), "", "nonmatching-policy")
                    passed = (len(pos) == len(neg) == len(filter_plan(known, compare, route, file, True))
                              and final(pos, compare, file, False) and final(neg, compare, file, True))
                trials.append({"positive": [row["id"] for row in pos],
                               "control": [row["id"] for row in neg], "passed": passed})
    except (ValueError, RuntimeError, OSError) as exc:
        error = str(exc)
    qualified = len(trials) == 2 and all(trial["passed"] for trial in trials)
    obligations = {
        "inspect": "After a recording, a later observation names a newly added live path while recorded-state creation is omitted. Without the live addition the path is absent from the output. Measured files remain unchanged during observation.",
        "filter": "A pre-recording policy input matching a synthetic path causes the path's changed content to be absent from a subsequent historical comparison. A nonmatching input leaves the change observable. Comparison leaves measured files unchanged.",
    }
    result = {"scope": "default CLI behavior; synthetic workspaces; bounded parser-derived routes",
              "verifier": f"{probe}-controlled-flow-v1", "candidate": candidate,
              "routes": routes[:7], "verification": trials, "status": "verified-in-scope" if qualified else "unresolved",
              "obligation": obligations[probe] if qualified else None, "error": error, "records": engine.records}
    with target.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(subject, probe, result["status"], candidate, len(engine.records), error)


if __name__ == "__main__":
    main()

