"""Offline integrity and consistency check for a private wording review."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

if not __package__:  # Direct script or local unittest discovery.
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from IntellectusRuntime.review.council import ROLES
from IntellectusRuntime.review.tool_proxy import canonical, strict_object


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(record):
    return sha256(canonical(record).encode()).hexdigest()


def packet_hash(value):
    packed = json.dumps(value, separators=(",",":"), ensure_ascii=False, allow_nan=False)
    return sha256(packed.encode()).hexdigest()


def verify_analysis(pair, packets, evidence):
    structural, behavioral, causal, math = [p["body"] for p in packets[:4]]
    s, b, a = structural["analysis"], behavioral["analysis"], math["allocation"]
    for span in s["quantities"]+s["directives"]:
        # JavaScript offsets count UTF-16 code units.
        raw=pair[span["source"]].encode("utf-16-le")
        check(0<=span["start"]<span["end"]<=len(raw)//2 and
              raw[2*span["start"]:2*span["end"]].decode("utf-16-le")==span["text"], "Source span mismatch")
    check(b["basis"]==[d["start"] for d in s["directives"]],"Flow evidence mismatch")
    check(evidence["rule"]==s["rule"] and evidence["projected"]==b["projected"] and
          all(evidence[k]==causal[k] for k in ("consequence","alternative","inaction","unknowns")),
          "Council analysis mismatch")
    if a["status"]=="unknown":
        check("allocation" not in evidence,"Unsupported allocation")
        return
    check(a["status"]=="conditional" and evidence["allocation"]==a,"Allocation evidence mismatch")
    q=s["quantities"]
    check(len(q)==3 and all(int(x["text"].replace(",",""))==x["count"]==a[x["kind"]] for x in q),
          "Source quantity mismatch")
    inside,outside,c=a["inside"],a["outside"],a["capacity"]
    total=inside+outside
    served=min(total,c)
    share=(served*outside+total//2)//total
    check(total==a["total"] and total-served==a["shortfall"] and
          abs(float(a["coveragePercent"])-100*served/total)<=0.005001 and
          [max(0,served-inside),min(outside,served)]==a["outsideRange"] and
          a["proportional"]==dict(inside=served-share,outside=share),"Allocation arithmetic mismatch")
    check(a.get("restricted")==(dict(inside=min(inside,c),outside=0,unused=max(0,c-inside))
          if s["rule"]=="inside only" else None),"Restriction comparison mismatch")


def verify(document, expected=None):
    body = dict(document)
    fingerprint = body.pop("sha256")
    check(body["version"]=="intellectus-review/1","Unsupported record")
    check(fingerprint==digest(body),"Review digest mismatch")
    if expected is not None:
        check(fingerprint==expected,"External fingerprint mismatch")
    pair = dict(prompt=body["prompt"],draft=body["draft"])
    bound=dict(pair)
    if "flowContext" in body:
        bound["flowContext"]=body["flowContext"]
    check(body["binding"]==digest(bound),"Draft binding mismatch")
    record = body["record"]
    packets = record["packets"]
    check(record["complete"] is True and tuple(p["role"] for p in packets)==ROLES,"Incomplete Council")
    check(record["digest"]==packet_hash(packets),"Council digest mismatch")
    for packet in packets:
        data = {name:packet[name] for name in ("role","method","body")}
        check(packet["digest"]==packet_hash(data),"Specialist packet mismatch")
    discussion = packets[-1]["body"]["discussion"]
    evidence = discussion["observations"]
    check(all(evidence[k]==v for k,v in pair.items()),"Draft differs from Council evidence")
    decision = body["decision"]
    released = decision["released"]
    check(type(released) is bool and released==(decision["verdict"]=="reviewed"),"Verdict mismatch")
    check(not released or decision["temporal"] is True,"Missing temporal verification")
    check(body["userText"]==(body["draft"] if released else None),"Display mismatch")
    structure, behavior, causal, coverage, concept, domain = [p["body"] for p in packets[:6]]
    inputs = {"conceptual":concept["finding"], "domain":domain["finding"]}
    check(behavior["ordered"] is decision["temporal"],"Temporal result mismatch")
    current=packets[0]["method"]=="communication-structure"
    if current:
        verify_analysis(pair,packets,evidence["analysis"])
    else:
        check(causal["consequence"]==inputs["conceptual"],"Causal source mismatch")
    check(coverage["known"]==sum(v!="unknown" for v in inputs.values()),"Coverage mismatch")
    # Early records have only the four summary fields above.
    if "argumentsSha256" in structure:
        check(structure["argumentsSha256"]==body["binding"] and structure["target"]=="operator-display"
              and structure["action"]=="reply","Structural input mismatch")
        check(behavior["proposedSequence"]==["request","dispatch"],"Unexpected proposed sequence")
        check(causal["source"]==("projected behavior" if current else "conceptual.finding") and causal["domainFinding"]==inputs["domain"]
              and causal["conflict"] is packets[-1]["body"]["checks"]["conflict"],"Impact comparison mismatch")
        check(coverage["inputs"]==inputs and coverage["expected"]==len(inputs),"Coverage inputs mismatch")
    entries = [(p["role"],p["body"]["response"]) for p in packets[4:6]]
    entries.extend(("skeptic",discussion[key]) for key in ("screening","skeptic") if key in discussion)
    entries.extend((reply["role"],reply) for reply in discussion["replies"])
    exchanges = record["exchanges"]
    check(len(entries)==len(exchanges),"Incomplete specialist transcript")
    for exchange,(role,reply) in zip(exchanges,entries):
        check(role==exchange["role"] and exchange.get("original")==reply["original"],"Reply mismatch")
        request = exchange["request"]
        check(request["model"]==body["model"],"Specialist model mismatch")
        payload = json.loads(request["messages"][-1]["content"])
        check(payload["role"]==role and all(payload["observations"][k]==v for k,v in pair.items()),
              "Specialist input mismatch")
        if "flowContext" in body:
            check(payload["observations"]["flowContext"]==body["flowContext"],"Flow evidence mismatch")
        if current:
            check(payload["observations"]["analysis"]==evidence["analysis"],"Specialist analysis mismatch")
        check("finished" in exchange,"Incomplete specialist exchange")
    return fingerprint


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    parser.add_argument("--expected",help="Previously recorded SHA-256 fingerprint")
    args=parser.parse_args()
    try:
        review=json.loads(args.file.read_text(encoding="utf8"),object_pairs_hook=strict_object)
        print("Verified review",verify(review,args.expected))
    except (KeyError,TypeError,ValueError,IndexError,OSError,ArithmeticError) as exc:
        parser.exit(1,"Verification failed: "+str(exc)+"\n")
