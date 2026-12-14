"""Executable boundary for the WBS 1.4 public interface example."""
import csv
from graphlib import TopologicalSorter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OPTIONS = {"action", "alternative", "inaction"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(value, keys, error):
    require(isinstance(value, dict) and set(value) == set(keys), error)


def digest(record):
    data = json.dumps(record, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def validate(record, prior=None):
    fields(record, "version mode case unit scope policy evidence options forecast recommendation previous".split(), "fields")
    require(record["version"] == "1.0" and record["mode"] == "synthetic", "scope")
    require(record["case"] == "public-library" and record["unit"] == "minutes-after-midnight", "context")
    require(record["policy"] == "library-v1", "policy")
    require(record["scope"] == ["mobile", "branch"], "parties")
    evidence = record["evidence"]
    require(isinstance(evidence, dict) and {"booking", "van"} <= evidence.keys()
            and all(type(v) is str and v.strip() for v in evidence.values()), "evidence")
    if prior is None:
        require(record["previous"] is None, "history")
    else:
        require(record["previous"] == digest(prior), "history")
        require(prior["evidence"].items() <= evidence.items(), "lost evidence")
    for section in ["options", "forecast"]:
        fields(record[section], OPTIONS, "options")
    for key, schedule in record["options"].items():
        fields(schedule, record["scope"], "parties")
        slots = [x for x in schedule.values() if x is not None]
        require(all(type(x) is int and x in (540, 900) for x in slots), "slot")
        require(len(slots) == len(set(slots)), "capacity")
        forecast = record["forecast"][key]
        fields(forecast, record["scope"], "parties")
        require(all(type(p) in (int, float) and 0 <= p <= 1 for p in forecast.values()), "probability")
    rec = record["recommendation"]
    fields(rec, "choice reasons conflict reconsider dissent execute".split(), "recommendation")
    require(rec["execute"] is False, "execution")
    require(rec["choice"] in OPTIONS | {"decline", "clarify"}, "choice")
    require(isinstance(rec["reasons"], list) and rec["reasons"]
            and all(ref in evidence for ref in rec["reasons"]), "reference")
    require(all(type(rec[k]) is str and rec[k].strip() for k in ("conflict", "reconsider"))
            and isinstance(rec["dissent"], list) and all(type(x) is str for x in rec["dissent"]), "rationale")


def summary():
    with (ROOT/"plan.csv").open(encoding="utf8", newline="") as file:
        rows = list(csv.DictReader(file))
    deps = {r["WBS_ID"]: set(filter(None, r["Predecessors"].split(","))) for r in rows}
    require(len(deps) == len(rows) == 45, "duplicate or missing work")
    require(set(TopologicalSorter(deps).static_order()) == set(deps), "unknown predecessor")
    totals = {"foundation": 0, "proof_of_concept": 0, "extensions": 0}
    for row in rows:
        effort = float(row["Estimate_Person_Days"])
        require(effort > 0 and row["Named_Owner"] == "Michael" and row["Implementation"] == "Codex", "planning gap")
        group = {"Foundation": "foundation", "Proof of concept": "proof_of_concept",
                 "Extensions": "extensions"}[row["Scope"]]
        totals[group] += effort
    return totals
