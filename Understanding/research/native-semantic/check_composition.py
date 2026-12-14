"""Public integration scenarios. Expectations are kept outside this runner."""
import json
import os
from pathlib import Path
from composition import compose
from temporal_schema import validate

ROOT = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_bytes())


def case(retry=False, gate=False):
    plan = load(ROOT/"composition-plan.json")
    contract = plan["contract"]
    if retry:
        plan["modules"]["van"][0]["exception"] = "unavailable"
        plan["modules"]["retry"] = [dict(id="a",start=540,end=570,exception=None)]
        contract["modules"]["retry"] = dict(a=dict(party="mobile",operation="van-delivery"))
        contract["links"].append(dict(producer="van/a",consumer="retry/a",state="ready",outcome="throw"))
    if gate:
        contract["links"].append(dict(producer="van/a",consumer="branch/a",state="served",outcome="return"))
    return plan


def scenarios():
    yield "original", case()
    p = case()
    p["modules"] = dict(reversed(list(p["modules"].items())))
    p["modules"]["desk"].reverse()
    yield "reordered inputs", p
    for label,end in [("exact deadline",720),("one minute late",721)]:
        p = case()
        p["modules"]["van"][0]["end"] = end
        yield label,p
    p = case()
    p["modules"]["van"][0]["exception"] = "unavailable"
    yield "failed without retry",p
    yield "retry after failure",case(retry=True)
    yield "explicit cross-party gate",case(gate=True)
    for label,start in [("courier reused",540),("courier double booked",539)]:
        p = case()
        p["modules"]["branch"][0]["start"] = start
        yield label,p
    p = case(gate=True)
    p["modules"]["van"][0]["end"] = 721
    yield "late producer blocks dependent",p
    p = case(gate=True)
    p["modules"]["van"][0]["exception"] = "unavailable"
    yield "failed producer blocks dependent",p
    p = case(retry=True,gate=True)
    p["contract"]["links"][-1].update(state="ready",outcome="throw")
    yield "stale cross-party read",p
    p = case(retry=True)
    p["contract"]["links"][-1].update(producer="desk/a",outcome="return")
    yield "bypassed failed attempt",p
    p = case()
    p["contract"]["links"][0]["producer"] = "desk/b"
    yield "wrong parcel same state",p
    p = case()
    p["contract"]["links"].pop()
    yield "missing link",p
    p = case()
    p["contract"]["links"][0]["producer"] = "unseen/a"
    yield "dangling link",p
    p = case()
    p["contract"]["links"].append(p["contract"]["links"][0].copy())
    yield "duplicate dependency",p
    p = case()
    p["contract"]["links"].append(dict(producer="van/a",consumer="desk/a",state="served",outcome="return"))
    yield "cycle",p
    p = case()
    p["modules"]["van"][0]["start"] = 509
    yield "premature start",p
    p = case()
    del p["modules"]["van"]
    yield "missing module",p
    p = case()
    p["modules"]["desk"].pop()
    yield "missing call",p
    p = case()
    p["modules"]["desk"][1]["id"]="a"
    yield "duplicate local id",p
    p = case()
    p["modules"]["branch"][0]["after"]="served"
    yield "injected result",p
    p = case()
    del p["contract"]["goals"]["mobile"]
    yield "dropped obligation",p
    p = case()
    p["contract"]["schema"]="other"
    yield "wrong schema",p
    p = case()
    p["contract"]["modules"]["van"]["a"]["party"]="branch"
    yield "wrong party",p
    p = case()
    p["modules"]["van"][0]["exception"]="lost"
    yield "unknown exception",p


def main():
    schema = load(ROOT/"temporal-library.json")
    packet = load(ROOT/"packet.json" if (ROOT/"packet.json").exists() else ROOT.parents[1]/"validation/packet.json")
    records, results = {}, {}
    for label, plan in scenarios():
        records[label] = {"input":plan}
        try:
            output = compose(schema,packet,**plan)
        except ValueError as error:
            results[label] = str(error)
            records[label]["error"] = str(error)
            continue
        records[label]["output"] = output
        final = validate(schema,output["trace"],packet)
        results[label] = [final["mobile"],final["branch"],sorted(output["unmet"])]
    original = records["original"]["output"]
    if original["trace"] != records["reordered inputs"]["output"]["trace"]:
        raise AssertionError("Module ordering changed trace")
    if os.environ.get("WBS_LOG_DIR"):
        (Path(os.environ["WBS_LOG_DIR"])/"flows.json").write_text(json.dumps(records,indent=2),encoding="utf8")
    print(json.dumps(results,indent=2))


if __name__ == "__main__":
    main()
