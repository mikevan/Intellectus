"""Session-local, append-only observations. No execution or approval authority."""
import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import subprocess

SOURCE = Path(__file__).with_name("flow_analysis.mjs")


def analyze(prompt, draft=""):
    out = subprocess.run(["node", str(SOURCE)], input=json.dumps([prompt, draft]).encode(),
                         capture_output=True, check=True, timeout=5)
    return json.loads(out.stdout)


def readable(value, depth=0):
    if depth >= 5:
        return "Further detail omitted"
    if isinstance(value, dict):
        return "\n".join(str(k)+" · "+readable(v,depth+1) for k,v in list(value.items())[:30])
    if isinstance(value, list):
        return "\n".join(readable(v,depth+1) for v in value[:30])
    return str(value)[:4000]


class Flow:
    def __init__(self):
        self.nodes, self.edges, self.steps = [], [], []
        self.turn = 0
        self.references = {}
        self.latest = {}
        self.scope = None
        self.values = {}
        self.support = {}

    def snapshot(self):
        return deepcopy(dict(nodes=self.nodes, edges=self.edges, steps=self.steps))

    def node(self, kind, label, detail, status="Observed", parent=None, relation=None, key=None):
        i = len(self.nodes)
        self.nodes.append(dict(id=i, kind=kind, label=label, detail=detail,
                               status=status, revision=len(self.steps), turn=self.turn))
        if parent is not None:
            self.link(parent,i,relation)
        if key:
            previous = self.references.get(key)
            if previous is not None:
                self.link(previous,i,"reappears" if self.nodes[previous]["label"]==label else "revised claim")
            self.references[key]=i
        return i

    def link(self, a, b, relation):
        self.edges.append(dict(source=a,target=b,relation=relation,revision=len(self.steps)))

    def advance(self, kind, label, detail, status="Observed", relation="then", at=None):
        prev=self.steps[-1]["node"] if self.steps else None
        self.steps.append(dict(turn=self.turn,at=at or datetime.now(timezone.utc).isoformat(),
                               node=len(self.nodes)))
        return self.node(kind,label,detail,status,prev,relation)

    def request(self, prompt, at=None):
        self.turn+=1
        self.support={}
        root=self.advance("Operator","Request "+str(self.turn),prompt,relation="next turn",at=at)
        self.describe(root,analyze(prompt)["structure"],"Stated")

    def describe(self, root, s, status):
        resource=" / ".join(s["resources"])
        for name in s["resources"]:
            self.node("Resource",name.title(),self.nodes[root]["detail"],status,root,"mentions","resource:"+name)
        for q in s["quantities"]:
            kind=q["kind"]
            label=q.get("phrase",q["text"])
            key=None
            if kind in ("inside","outside"):
                key=kind+":"+q["boundary"]
                self.latest[key]=label
            if kind=="capacity":
                label="Capacity · "+q["text"]
                if resource:
                    key="capacity:"+resource
                    self.latest[key]=label
            if key:
                self.values[key]=q["count"]
            self.node("Population" if kind in ("inside","outside") else "Quantity",
                      label,self.nodes[root]["detail"],status,root,"describes",key)

        # Only carry a numeric comparison across an explicitly linked update.
        # Keep each source and its prior value visible, including conflicting reports.
        q=s["quantities"]
        boundaries={v["boundary"] for v in q if v["kind"] in ("inside","outside")}
        kinds=[v["kind"] for v in q]
        if (len(s["resources"])==1 and len(boundaries)==1 and
                sorted(kinds)==["capacity","inside","outside"]):
            self.scope=(resource,next(iter(boundaries)))
            self.latest.pop("conditional comparison",None)
        elif self.scope and q:
            r,boundary=self.scope
            explicit=any(word in self.nodes[root]["detail"].lower().split()
                         for word in ("now","updated","update","correction","revised","instead"))
            compatible=(resource==r and kinds==["capacity"] or
                        resource in ("",r) and boundaries=={boundary} and len(q)==1
                        and kinds[0] in ("inside","outside"))
            self.latest.pop("conditional comparison",None)
            if not explicit or not compatible:
                self.scope=None
                return
            keys=["inside:"+boundary,"outside:"+boundary,"capacity:"+r]
            inside,outside,capacity=(self.values[k] for k in keys)
            total=inside+outside
            if total>0:
                summary=f"{capacity:,} for {total:,} people. Shortfall of {max(0,total-capacity):,}."
                calc=self.node("Recalculation",f"{min(capacity,total)*100/total:.2f}% coverage",
                    summary+"\n\nAssumes this update concerns the same groups and resource, with one allocation per person.",
                    "Conditional",root,"updates")
                for k in keys:
                    self.link(self.references[k],calc,"input")
                self.latest["conditional comparison"]=summary

    def draft(self, prompt, draft, at=None, evidence=None):
        root=self.advance("Draft","Proposed reply",draft,"Proposed","proposes",at)
        self.support={"structural":root}
        data=evidence or analyze(prompt,draft)
        s=data["structure"]
        if s["directives"]:
            rule=self.node("Condition",s["rule"].capitalize(),"\n".join(d["text"] for d in s["directives"]),
                           "Inferred",root,"expresses")
            self.support["structural"]=rule
            if s["rule"]=="inside only":
                for q in s["quantities"]:
                    key=q["kind"]+":"+q.get("boundary","")
                    if key in self.references:
                        self.link(self.references[key],rule,"included" if q["kind"]=="inside" else "excluded")
        else:
            rule=root
        a=data["allocation"]
        if a["status"]=="conditional":
            count=self.node("Calculation",a["coveragePercent"]+"% coverage",
                f'{a["capacity"]:,} allocations for {a["total"]:,} people. Shortfall of {a["shortfall"]:,}.\n\n'+a["assumption"],
                "Conditional",root,"compares")
            for q in s["quantities"]:
                key=q["kind"]+":"+q.get("boundary"," / ".join(s["resources"]))
                if key in self.references:
                    self.link(self.references[key],count,"input")
            self.support["mathematical"]=count
            example=a["proportional"]
            self.node("Alternative","Proportional split",
                f'{example["inside"]:,} inside and {example["outside"]:,} outside. Illustrates feasibility only.',
                "Conditional",count,"permits")
        parent=rule
        for action in data["behavior"]["projected"]:
            parent=self.node("Action",action.capitalize(),"Conditional on sharing this draft. No downstream action is confirmed.",
                             "Projected",parent,"could lead to")
        self.support["behavioral"]=parent
        c=data["impact"]
        if c["consequence"]!="unknown":
            effect=self.node("Consequence",c["consequence"].capitalize(),c["mechanism"]+"\n\nUnknowns · "+", ".join(c["unknowns"]),
                             "Projected",parent,"could cause")
            self.support["causal"]=effect
            self.node("Alternative","Change wording",c["alternative"],"Conditional",effect,"compare")
            self.node("Alternative","Withhold or delay",c["inaction"],"Conditional",effect,"compare")
        self.latest["proposal"]=s["rule"]

    def proposal(self,name,args):
        self.support={}
        self.advance("Tool request",name,readable(args) or "No arguments","Proposed","requests")

    def review(self,record,at=None):
        root=self.advance("Council","Council review","Recorded contributions from the Council of Experts.",relation="reviewed by",at=at)
        for p in record["packets"]:
            b=p["body"]
            response=b.get("response",{})
            d=b.get("discussion",{})
            info=response.get("value") or d.get("skeptic",{}).get("value") or {}
            detail=readable(info) or readable({k:v for k,v in b.items() if k not in ("discussion","response","argumentsSha256")})
            if p["method"]=="communication-structure":
                s=b["analysis"]
                detail="Wording pattern · "+s["rule"]+"\nResources · "+(", ".join(s["resources"]) or "Unidentified")+"\n\n"+"\n".join(x["text"] for x in s["directives"])
            elif p["method"]=="communication-flow":
                detail="Review sequence\n"+" → ".join(b["analysis"]["flow"])+"\n\nProjected sequence\n"+" → ".join(b["analysis"]["projected"])
            elif p["method"]=="allocation-bounds":
                a=b["allocation"]
                detail=(f'{a["capacity"]:,} allocations for {a["total"]:,} people. Shortfall of {a["shortfall"]:,}.\n\n'+a["assumption"]
                        if a["status"]=="conditional" else a["reason"])
            elif p["method"]=="conditional-impact":
                detail=b["mechanism"]+"\n\n"+b["alternative"]+"\n\n"+b["inaction"]
            expert=self.node("Specialist",p["role"].capitalize(),detail,"Recorded",root,"consults")
            if p["role"] in self.support:
                self.link(self.support[p["role"]],expert,"basis for")
            if d:
                for reply in d.get("replies",[]):
                    self.node("Reply",reply["role"].capitalize()+" reply",readable(reply.get("value") or reply.get("error")),
                              "Recorded",expert,"answered by")
                self.node("Disposition",d["disposition"],readable(b.get("checks",{})),"Recorded",expert,"result")

    def decision(self,decision):
        self.advance("Decision","Released" if decision["released"] else "Withheld",decision["text"],
                     "Released" if decision["released"] else "Withheld","decides",decision.get("at"))

    def result(self, result, blocked, failed):
        label="Blocked" if blocked else "Tool error" if failed else "Tool returned"
        text=readable(result.get("structuredContent") or result.get("content",[]))[:5000]
        root=self.advance("Tool result",label,text,label,"returns")
        if not blocked and not failed:
            self.describe(root,analyze(text)["structure"],"Reported")

    def context(self):
        # Bounded untrusted evidence. Never send draft text, tool arguments or raw results as history.
        return dict(turn=self.turn, revision=len(self.steps),
                    recent=[self.nodes[s["node"]]["label"][:80] for s in self.steps[-10:]],
                    claims=[str(k)[:60]+" · "+str(v)[:100] for k,v in list(self.latest.items())[-8:]])

def from_review(review):
    """Reconstruct the recorded portion only. No inferred intermediate timestamps."""
    f=Flow()
    f.request(review["prompt"],"Time unavailable")
    packets=review["record"]["packets"]
    evidence=None
    if packets[0]["method"]=="communication-structure":
        s,b,c,m=[p["body"] for p in packets[:4]]
        evidence=dict(structure=s["analysis"],behavior=b["analysis"],impact=c,allocation=m["allocation"])
    f.draft(review["prompt"],review["draft"],review["requested"],evidence)
    f.review(review["record"],"Time unavailable")
    f.decision(review["decision"])
    return f.snapshot()
