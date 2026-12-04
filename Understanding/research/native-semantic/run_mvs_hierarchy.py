"""Reproduce source-only flow acquisition; compare direct vs hierarchical composition.
Raw SSE, requests and responses are immutable per newly created run.
"""
import argparse,hashlib,json,time,urllib.request
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("baseline",type=Path)
    ap.add_argument("run",type=Path)
    a=ap.parse_args()
    a.run.mkdir(parents=True,exist_ok=False)
    baseline=a.baseline.resolve()
    def save(p,data):p.write_text(json.dumps(data,indent=2,ensure_ascii=False))
    health=json.load(urllib.request.urlopen("http://127.0.0.1:8000/health",timeout=5))
    if health["scheduler"]["active"]:raise RuntimeError("Colibri is busy")
    original=json.loads((baseline/"01-Individual-Flows/Request.json").read_text())
    original_flow=(baseline/"01-Individual-Flows/Response.txt").read_text()
    prior_mission=(baseline/"02-Mission-Composition/Response.txt").read_text()
    save(a.run/"Freeze.json",{"protocol":"source repeat, hierarchical flow-to-capability-to-mission composition",
         "baseline":str(baseline),"baseline_freeze_sha256":hashlib.sha256((baseline/"Freeze.json").read_bytes()).hexdigest(),
         "baseline_flow_sha256":hashlib.sha256(original_flow.encode()).hexdigest(),
         "baseline_mission_sha256":hashlib.sha256(prior_mission.encode()).hexdigest(),
         "source_request_sha256":hashlib.sha256((baseline/"01-Individual-Flows/Request.json").read_bytes()).hexdigest(),
         "server_health":health,"operator":"assistant","treatments":"B hierarchy; C hierarchy with independently verified facts; A frozen direct baseline; if repeated flow differs, rerun A for matching"})
    def inference(name,request):
        folder=a.run/name;folder.mkdir()
        save(folder/"Request.json",request)
        req=urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",data=json.dumps(request).encode(),headers={"Content-Type":"application/json"})
        answer=[];reason=[];usage=None;finish=None;done=False;error=None;start=time.monotonic()
        print(name,"started",flush=True)
        try:
            with (folder/"Raw.sse").open("xb") as stream,urllib.request.urlopen(req,timeout=86400) as response:
                for line in response:
                    stream.write(line);stream.flush()
                    if not line.startswith(b"data:"):continue
                    p=line[5:].strip()
                    if p==b"[DONE]":done=True;break
                    if not p:continue
                    e=json.loads(p);usage=e.get("usage") or usage
                    for c in e.get("choices",[]):
                        d=c.get("delta",{})
                        if d.get("content"):answer.append(d["content"])
                        if d.get("reasoning_content"):reason.append(d["reasoning_content"])
                        finish=c.get("finish_reason") or finish
        except Exception as e:error=repr(e)
        text="".join(answer)
        (folder/"Response.txt").write_text(text)
        (folder/"Reasoning.txt").write_text("".join(reason))
        result={"stage":name,"seconds":time.monotonic()-start,"usage":usage,"finish_reason":finish,"stream_completed":done,"transport_error":error}
        save(folder/"Operational-Results.json",result);print(json.dumps(result),flush=True)
        if error or not done or finish!="stop" or not text.strip():raise RuntimeError("stage did not complete")
        return text
    def request(prompt):
        d=dict(original);d["messages"]=[{"role":"user","content":prompt}];return d
    repeated=inference("01-Individual-Flows",original)
    identical=repeated==original_flow
    save(a.run/"Flow-Replication.json",{"identical":identical,"sha256":hashlib.sha256(repeated.encode()).hexdigest()})
    if not identical:
        prior=json.loads((baseline/"02-Mission-Composition/Request.json").read_text())
        text=prior["messages"][0]["content"]
        marker="INDIVIDUAL FLOW DESCRIPTIONS:\n"
        assert text.split(marker,1)[1]==original_flow
        prior["messages"]=[{"role":"user","content":text.split(marker,1)[0]+marker+repeated}]
        inference("02A-Direct-Composition",prior)
    cap_prompt="""You are given only individually acquired application-flow descriptions. Discover higher-level functional capabilities by finding shared purpose and temporal/causal relationships. Do not write the overall mission yet. Do not assume facts beyond the flow descriptions. Return ONE JSON object with a capabilities array; each capability has a unique id (short string), name, explanation, flows (array of exact flow headings from the descriptions), and relationships (array of plain-language hypotheses with named source and target flows). Make sure every flow is represented; overlapping membership is allowed. Clearly distinguish hypotheses from established input facts; do not claim independent verification. Avoid technical implementation details. No code or Markdown fences.\n\nINDIVIDUAL FLOW DESCRIPTIONS:\n"""+repeated
    caps=inference("02B-Capability-Discovery",request(cap_prompt))
    # No repair of model output. Both subsequent treatments receive the identical raw bytes.
    try:
        parsed=json.loads(caps)
        save(a.run/"Capability-Exchange.json",parsed)
    except ValueError as e:save(a.run/"Capability-Serialization.json",{"valid_json":False,"error":str(e)})
    mission_prompt="""Aggregate these independently discovered functional capabilities into a coherent natural-language description of what the application accomplishes. The only application-specific knowledge is the flow descriptions and capability hypotheses below. Explain the functional mission, how ALL capabilities work together over time, state changes, dependencies, success and failure conditions, and a short example lifecycle if supported. Preserve the exact conditions and outcomes of individual flows; if a capability is inconsistent with a flow, do not override the flow. Do not claim verification. Include a short limitation statement. Do not generate JSON or code.\n\nCAPABILITY HYPOTHESES:\n"""+caps+"\n\nINDIVIDUAL FLOW DESCRIPTIONS:\n"+repeated
    inference("03B-Hierarchical-Mission",request(mission_prompt))
    # Verification input is prepared from separately observed benign functional checks,
    # not used during source acquisition or capability discovery.
    evidence="""Independently observed within a bounded disposable workflow: initialization establishes an empty repository; creating checkpoints one and two advances recorded history; status reports working-tree changes; default comparison of the current revision to itself reports no differences; explicit comparison of revisions one and two reports a difference; ordinary verification of the second recorded revision succeeds; restoration of an earlier revision is refused when unsaved changes are present, and the rejected operation preserves that working file; after the working state is clean, restoration of revision one restores its recorded file content while leaving the latest recorded revision at two. These are scoped observations, not guarantees for all inputs. Separately, frozen-source revision-pair reference checks establish that a single revision argument selects that revision and the preceding revision; revision one has no predecessor and is rejected. Use these independent facts to constrain synthesis; do not invent additional verified assertions."""
    (a.run/"Evidence-Constraint.txt").write_text(evidence)
    constrained=mission_prompt+"\n\nINDEPENDENT EVIDENCE (scope limited):\n"+evidence+"\nCheck the final description against these observations. If a hypothesis contradicts an observation, preserve the observation and mark the hypothesis contradicted rather than promoting it. Do not overstate guarantees."
    inference("03C-Evidence-Constrained-Mission",request(constrained))
    print("All stages finished:",a.run,flush=True)
if __name__=="__main__":main()
