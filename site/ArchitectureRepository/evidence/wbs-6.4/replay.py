import json
from pathlib import Path
from diagnostic import contrasts, group, totals
from inputs import inputs


def read(path):
    return json.loads(Path(path).read_bytes())


def rows():
    plan = read("plan.json")
    ref = read("reference.json")
    for world, settings in plan["worlds"].items():
        for option, signal in plan["options"].items():
            case = inputs(world, option, signal, settings["cut"])
            times = dict(zip(plan["deadlines"], ref[world][option], strict=True))
            yield dict(case, id=world+"/"+option, rule=ref[world]["rule"], times=times)


def replay(output):
    output.mkdir()
    data = list(rows())
    actual = contrasts(read("observations.json"), read("responses.json"), read("forecasts.json"))
    trace = {}
    fields = ["signal", "cut", "notice"]
    modes = dict(simulator=fields, without_notice=fields[:2], with_rule=fields+["rule"])
    for name, keys in modes.items():
        trace[name] = group(data, keys, read("plan.json")["deadlines"])
        actual[name] = totals(trace[name])
    for name, value in [("rows",data), ("trace",trace), ("actual",actual)]:
        (output / (name+".json")).write_bytes((json.dumps(value, indent=2)+"\n").encode())
    if actual != read("expected.json"):
        raise ValueError("Comparison differs, inspect " + str(output))


if __name__ == "__main__":
    import sys
    replay(Path(sys.argv[1]))
