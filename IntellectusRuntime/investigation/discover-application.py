"""Search for an identifier-dependent effect on live bytes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("contrast", HERE / "discover-contrast.py")
contrast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contrast)
RUN = HERE.parents[1] / "site/ArchitectureRepository/research/Application-Mission"
PREVIOUS = RUN / "Autonomous-02"
FIRST = RUN / "Autonomous-01"
DEST = RUN / "Autonomous-03"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def plan(known, route, sample, target, include_second=True):
    prefix = [("invoke", known["primer"])] if known["primer"] else []
    start = len(prefix)

    def set_content(value):
        def edit(work, _):
            (work / "sample.txt").write_text(value, encoding="utf-8")
            return []
        return edit

    def select(_, records):
        offset = 2 if target == "earlier" else 5
        label = "intellectus-label-first" if target == "earlier" else "intellectus-label-second"
        return [*route, contrast.identity(records[start + offset], label)]

    return [*prefix, ("edit", set_content(sample[0])),
            ("invoke", [*known["producer"], "intellectus-label-first"]),
            ("invoke", known["consumer"]), ("edit", set_content(sample[1])),
            *([("invoke", [*known["producer"], "intellectus-label-second"]),
               ("invoke", known["consumer"])] if include_second else []),
            ("invoke", select), ("invoke", known["consumer"])]


def selected(trial, route):
    return next((record for record in reversed(trial) if record["mode"] == "invoke"
                 and record["args"][:-1] == route), None)


def checks(trial, route, sample, target):
    action = selected(trial, route)
    if not action or len(trial) < 2:
        return False
    history = trial[-1]
    return (history["id"] == action["id"] + 1 and history["status"] == 0
            and all(label in history["stdout"] for label in ("intellectus-label-first", "intellectus-label-second"))
            and action["status"] == 0 and action["before"].get("sample.txt") == digest(sample[1])
            and action["after"].get("sample.txt") == digest(sample[0 if target == "earlier" else 1]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("subject", choices=("KeepSafe", "MVS"))
    parser.add_argument("package", type=Path)
    arguments = parser.parse_args()
    subject = arguments.subject
    artifact = DEST / f"{subject}-Apply.json"
    prior = json.loads((FIRST / f"{subject}-Flow-V2.json").read_text())
    comparison = json.loads((PREVIOUS / f"{subject}-Contrast-V2.json").read_text())
    if any(record["status"] != "verified-in-scope" for record in (prior, comparison)):
        raise ValueError("Qualified prerequisites required")
    known = prior["candidate"]
    engine = contrast.base.Investigation(arguments.package.resolve(strict=True), artifact)
    catalog, = engine.trial(known["entry"], [("catalog", [])], "", "catalog")
    known_routes = {tuple(known[key]) for key in ("primer", "producer", "consumer")}
    known_routes.add(tuple(comparison["candidate"]["route"]))
    # Prefer required positional inputs, then optional-input or no-input routes.
    routes = sorted((record for record in json.loads(catalog["stdout"])
                     if tuple(record["route"]) not in known_routes and len(record["required"]) <= 1),
                    key=lambda record: -len(record["required"]))
    candidate, verification, boundary, error = None, [], None, None
    try:
        sample = ("investigation earlier 13", "investigation later 42")
        for record in routes[:7]:
            trial = engine.trial(known["entry"], plan(known, record["route"], sample, "earlier"),
                                 "", "search")
            if checks(trial, record["route"], sample, "earlier"):
                candidate = {"entry": known["entry"], "route": record["route"],
                             "discovery": [r["id"] for r in trial]}
                break
        if candidate:
            route = candidate["route"]
            for sample in [("violet 629", "maroon 273"), ("green 968", "blue 104")]:
                earlier = engine.trial(known["entry"], plan(known, route, sample, "earlier"),
                                       "", "earlier")
                later = engine.trial(known["entry"], plan(known, route, sample, "later"), "", "later")
                verification.append({"positive": [r["id"] for r in earlier], "control": [r["id"] for r in later],
                                     "passed": checks(earlier, route, sample, "earlier")
                                     and checks(later, route, sample, "later")})
            trial = engine.trial(known["entry"],
                                 plan(known, route, ("earlier 719", "live 806"), "earlier", False),
                                 "", "omit-second-recording")
            action = selected(trial, route)
            boundary = {"records": [r["id"] for r in trial], "status": action["status"],
                        "changed_user_bytes": action["before"].get("sample.txt") != action["after"].get("sample.txt"),
                        "stderr": action["stderr"]}
    except (ValueError, RuntimeError, OSError) as exc:
        error = str(exc)
    qualified = len(verification) == 2 and all(check["passed"] for check in verification)
    result = {"scope": "default options; fresh one-file synthetic workspace; two recorded states",
              "verifier": "target-dependent-live-bytes-v1", "candidate": candidate,
              "attemptable_routes": [row["route"] for row in routes],
              "status": "verified-in-scope" if qualified else "unresolved",
              "obligation": ("Selecting a recorded identifier changes the live file to the selected "
                             "earlier bytes or retains the selected later bytes. Both record labels "
                             "remain observable after either selection.") if qualified else None,
              "relates_to": ["F1 supplies persistent identifiers", "F2 observes recorded differences without applying them"],
              "second_recording_omitted": boundary, "verification": verification, "error": error,
              "records": engine.records}
    with artifact.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(subject, result["status"], candidate, boundary, error)


if __name__ == "__main__":
    main()

