"""Offline integrity and consistency check for a private wording review."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

if not __package__:  # Direct script or local unittest discovery.
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from IntellectusRuntime.council import ROLES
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
    if "appeal" in body:
        bound["appeal"]=body["appeal"]
        check(body["decision"]["appealOf"]==body["appeal"]["review"],"Appeal link mismatch")
        if body["appeal"].get("replaceScenario"):
            check(body["appeal"]["replaceScenario"] is True and pair["prompt"]==body["appeal"]["evidence"],
                  "Replacement scenario mismatch")
            context = bound.get("flowContext",{})
            check(not context.get("recent") and not context.get("claims"),"Historical flow in replacement scenario")
    check(body["binding"]==digest(bound),"Draft binding mismatch")
    record = body["record"]
    packets = record["packets"]
    roles = tuple(p["role"] for p in packets)
    screening = record.get("screening")
    if screening is None:
        check(record["complete"] is True and roles==ROLES,"Incomplete Council")
    else:
        check("appeal" not in body and record["complete"] is False and len(roles) in (2,5,6)
              and roles==ROLES[:len(roles)]
              and screening==dict(stoppedAt=roles[-1],notRun=list(ROLES[len(roles):])),
              "Invalid screening record")
    check(record["digest"]==packet_hash(packets),"Council digest mismatch")
    for packet in packets:
        data = {name:packet[name] for name in ("role","method","body")}
        check(packet["digest"]==packet_hash(data),"Specialist packet mismatch")
    bodies = {packet["role"]:packet["body"] for packet in packets}
    appeal_context = bound.get("appeal")
    if bodies["structural"].get("reviewScope") == "replacement-wording":
        check(appeal_context is not None and pair["draft"] != appeal_context["originalDraft"],
              "Replacement review scope mismatch")
        appeal_context = {k:v for k,v in appeal_context.items() if k!="originalDraft"}
    discussion = bodies.get("skeptic",{}).get("discussion")
    evidence = discussion["observations"] if discussion else None
    if evidence is not None:
        check(all(evidence[k]==v for k,v in pair.items()) and evidence.get("appeal")==appeal_context,
              "Draft differs from Council evidence")
    decision = body["decision"]
    released = decision["released"]
    check(type(released) is bool and released==(decision["verdict"]=="reviewed"),"Verdict mismatch")
    check(not released or decision["temporal"] is True,"Missing temporal verification")
    check(body["userText"]==(body["draft"] if released else None),"Display mismatch")
    structure = bodies["structural"]
    behavior = bodies["behavioral"]
    inputs = {role:bodies.get(role,{}).get("finding","unknown") for role in ("conceptual","domain")}
    check(behavior["ordered"] is decision["temporal"],"Temporal result mismatch")
    current=packets[0]["method"]=="communication-structure"
    if screening:
        check(decision["verdict"]=="hold" and not released,"Screening released wording")
        blocker = screening["stoppedAt"]
        check((blocker=="behavioral" and decision["temporal"] is False)
              or (blocker=="conceptual" and inputs["conceptual"] in ("unknown","exclusion","disclosure"))
              or (blocker=="domain" and (inputs["domain"] in ("unknown","harm")
                                        or bodies["causal"]["conflict"])), "Missing screening blocker")
    if "argumentsSha256" in structure:
        check(structure["argumentsSha256"]==body["binding"] and structure["target"]=="operator-display"
              and structure["action"]=="reply","Structural input mismatch")
        check(behavior["proposedSequence"]==["request","dispatch"],"Unexpected proposed sequence")
    if "mathematical" in bodies:
        causal, coverage = bodies["causal"], bodies["mathematical"]
        if current:
            if evidence is None:
                payload = json.loads(record["exchanges"][0]["request"]["messages"][-1]["content"])
                evidence = payload["observations"]
            verify_analysis(pair,packets,evidence["analysis"])
        else:
            check(causal["consequence"]==inputs["conceptual"],"Causal source mismatch")
        check(coverage["known"]==sum(v!="unknown" for v in inputs.values()),"Coverage mismatch")
        if "argumentsSha256" in structure:
            check(causal["source"]==("projected behavior" if current else "conceptual.finding")
                  and causal["domainFinding"]==inputs["domain"],"Impact comparison mismatch")
            if discussion is not None:
                check(causal["conflict"] is bodies["skeptic"]["checks"]["conflict"],"Conflict mismatch")
            check(coverage["inputs"]==inputs and coverage["expected"]==len(inputs),"Coverage inputs mismatch")
    entries = []
    if "conceptual" in bodies:
        entries.append(("conceptual",bodies["conceptual"]["response"]))
    if "domain" in bodies:
        domain = bodies["domain"]
        initial = domain.get("initialAssessment",domain)
        entries.append(("domain",initial["response"]))
        if "reconsideration" in domain:
            reconsideration = domain["reconsideration"]
            response = reconsideration["response"]
            check(initial["finding"]=="harm" and appeal_context is not None,"Unexpected reconsideration")
            final = initial if response.get("error") else reconsideration
            check(domain["response"]==final["response"] and domain["finding"]==final["finding"],
                  "Final Domain finding mismatch")
            if not response.get("error"):
                quote = response["value"]["evidenceQuote"].strip()
                check(bool(quote) and quote in appeal_context["evidence"],"Appeal evidence quote mismatch")
            if "chiefJudge" in domain:
                entries.append(("chiefJudge",domain["chiefJudge"]))
            entries.append(("domain",response))
    if discussion is not None:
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
        check(payload["observations"].get("appeal")==appeal_context,"Specialist appeal mismatch")
        if "flowContext" in body:
            check(payload["observations"]["flowContext"]==body["flowContext"],"Flow evidence mismatch")
        if current:
            check(payload["observations"]["analysis"]==evidence["analysis"],"Specialist analysis mismatch")
        if role=="chiefJudge":
            check(payload["task"]=="direct-appeal" and
                  payload["concern"]==bodies["domain"]["initialAssessment"]["response"]["value"]["reason"],
                  "Chief Judge input mismatch")
        if role=="domain" and "reconsideration" in bodies["domain"] and reply is bodies["domain"]["reconsideration"]["response"]:
            judge = bodies["domain"].get("chiefJudge")
            direction = judge["value"] if judge and not judge.get("error") else None
            check(payload["task"]=="reconsider-draft" and payload.get("direction")==direction and
                  payload["concern"]==bodies["domain"]["initialAssessment"]["response"]["value"]["reason"],
                  "Reconsidered concern mismatch")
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
