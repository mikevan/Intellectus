"""Run public forecasts before loading project reference schedules."""
import json
from pathlib import Path
from experiment import read
from benchmark import forecast, score_case, summarize


def save(path, record):
    with path.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write("\n")


def inputs(world, option, signal, cut):
    notice = "normal"
    if world == "lost" and option == "execute":
        notice = "lost"
    if world == "false" and option == "refuse":
        notice = "false"
    return dict(signal=signal, notice=notice, cut=cut)


def predict(plan, output):
    traces, predictions = {}, {}
    for i, (world, settings) in enumerate(plan["worlds"].items()):
        traces[world], predictions[world] = {}, {}
        for j, (option, signal) in enumerate(plan["options"].items()):
            case = inputs(world, option, signal, settings["cut"])
            order = list(plan["arms"])
            if (i+j) % 2:
                order.reverse()
            attempts = {}
            for arm in order:
                attempts[arm] = forecast(dict(case, **plan["arms"][arm]), plan["outreach"])
            traces[world][option] = attempts
            predictions[world][option] = {k:v["arrivals"] for k,v in attempts.items()}
    save(output / "traces.json", traces)
    save(output / "actual.json", predictions)
    return predictions


def aggregate(plan, scores, options):
    rows = [case[opt][party] for case in scores.values()
            for opt in options for party in plan["deadlines"]]
    return {arm:summarize([row["arms"][arm] for row in rows]) for arm in plan["arms"]}


def replay(output):
    output.mkdir()
    plan = read("plan.json")
    predictions = predict(plan, output)
    reference = read("reference.json")
    scores = {}
    for world, cases in predictions.items():
        scores[world] = {opt:score_case(plan, values, reference[world][opt])
                         for opt, values in cases.items()}
    save(output / "scores.json", scores)
    report = {opt:aggregate(plan, scores, [opt]) for opt in plan["options"]}
    report["all"] = aggregate(plan, scores, plan["options"])
    save(output / "summary.json", report)
    if predictions != read("expected.json"):
        raise ValueError("Implementation mismatch. Inspect " + str(output))


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
