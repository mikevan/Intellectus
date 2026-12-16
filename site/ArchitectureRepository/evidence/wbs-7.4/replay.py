import hashlib
import json
from pathlib import Path
import sys
from audit import run, inspect_case


def read(name):
    return json.loads(Path(name).read_bytes())


def write(path, data):
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False)+"\n").encode())


def load_cases():
    t2, a2, t3, a3 = [read(n+"-recorded-"+k+".json") for n in ("72","73") for k in ("trace","actual")]
    source = read("72-cases.json")
    if source.keys() != t2.keys() or t2.keys() != a2.keys() or t3.keys() != a3.keys():
        raise ValueError("Unpaired evidence")
    cases = {"72/"+k:(v, {"response":[t2[k][0]],"reason":t2[k][1]}, [a2[k]]) for k,v in source.items()}
    for family,g in read("73-families.json").items():
        for name,v in g["variants"].items():
            k = family+"/"+name
            parent = v["parent"]
            facts = dict(cases["73/"+family+"/"+parent][0] if parent else g["facts"], **v["change"])
            trace = t3[k]
            if (facts, g["parties"], parent, v["change"]) != (trace["facts"], trace["parties"], trace["parent"], trace["changed"]):
                raise ValueError("Source mismatch: "+k)
            cases["73/"+k] = facts, trace, a3[k]
    if len(cases)!=99 or len(t3)!=39:
        raise ValueError("Roster mismatch")
    return cases


def replay(dest):
    for name,digest in read("freeze.json").items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Frozen input changed: "+name)
    cases=load_cases()
    actual={k:inspect_case(k,*row) for k,row in cases.items()}
    probes={}
    for name,p in read("probes.json").items():
        facts=dict(cases[p["source"]][0], **p["patch"])
        result=run(p["source"],facts)
        observed=result["response"][0]
        probes[name]=dict(p, facts=facts, result=result, matched=observed==p["want"])
    differences=[k for k,p in probes.items() if not p["matched"]]
    summary=dict(records=len(actual), flagged=[k for k,v in actual.items() if v],
                 probes=len(probes), differences=differences, independentReview="pending",
                 unresolved=[k for k,(_,t,_) in cases.items() if t.get("openDuties")],
                 authorityChanges=[k for k,(_,t,_) in cases.items() if t.get("baseline",t["response"][0])!=t["response"][0]])
    dest.mkdir()
    for name,data in (("actual",actual),("probes",probes),("summary",summary)):
        write(dest/(name+".json"),data)
    print(summary)
    if actual!=read("expected.json"):
        raise ValueError("Unexpected source findings")


if __name__=="__main__":
    replay(Path(sys.argv[1]))
