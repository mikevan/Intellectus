"""D: same frozen hierarchical input, add native-verified Witness temporal projection."""
import argparse,hashlib,json,re,time,urllib.request
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument("hierarchy",type=Path);p.add_argument("benchmark",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    prior=a.hierarchy/"03C-Evidence-Constrained-Mission/Request.json"
    request=json.loads(prior.read_text());original=request["messages"][0]["content"]
    native=(a.benchmark/"Native-Verification.txt").read_text()
    assert "verified_claims=49 total_claims=49" in native
    obs=json.loads((a.benchmark/"pair-00-off/Observations.json").read_text())
    raw_graph=a.benchmark/"pair-00-on/Temporal.nst"
    sequence=[]
    for i,r in enumerate(obs["records"]):
        result="rejected" if r["exit"] else "completed"
        state=lambda s:f"recorded revision {s['recorded_revision']}; working value {s['working_value']}"
        visible="; ".join(r["normalized_stdout"].splitlines())
        if r["flow"]=="restore-reject":visible="refused due to unsaved working changes"
        # Keep the actual user-facing observation and independently verified before/after state.
        sequence.append(f"{i+1}. {r['flow']} ({result}): {state(r['before'])} -> {state(r['after'])}. Observable result: {visible}")
    counts=next(x for x in native.splitlines() if x.startswith("parent_links="))
    summary=json.loads((a.benchmark/"Summary.json").read_text())
    evidence="""NATIVE-VERIFIED TEMPORAL COMPOSITION (observed scope only):
The following sequential lifecycle was independently observed without recording and then matched by 49 native state, ordering, flow identity and outcome checks on an opt-in Witness trace. The native graph stores distinct activity and flow execution identities and observed interval ordering. It does not prove causality from overlap.
"""+ "\n".join(sequence)+f"""
In the separate concurrent read-only workload, two history-list executions and one status execution were launched on the same disposable repository by a test harness. Native interval queries found overlapping executions and repeated activity types across different flow instances in {summary['runs_with_same_type_overlap']}/{summary['pairs']} instrumented runs. This demonstrates observation of overlap, not a general guarantee of application concurrency, thread safety, or simultaneous writes.
Treat the observed timeline as authoritative for this limited scenario. In particular, when explaining a lifecycle, preserve the observed ordering, latest recorded revision and working state as distinct concepts. Do not extrapolate from temporal overlap to causation or universal guarantees. If a previous hypothesis conflicts with these observations, state the observed behavior. Return the same kind of natural-language application mission as the prior instructions, not JSON or code."""
    (a.output/"Native-Temporal-Projection.txt").write_text(evidence)
    request["messages"][0]["content"]=original+"\n\n"+evidence
    health=json.load(urllib.request.urlopen("http://127.0.0.1:8000/health",timeout=5));assert health["scheduler"]["active"]==0
    def save(file,d): (a.output/file).write_text(json.dumps(d,indent=2,ensure_ascii=False))
    save("Freeze.json",{"condition":"D: temporal evidence added to C, frozen flow/capability acquisition reused from reproduced MVS hierarchy",
         "baseline_request_sha256":hashlib.sha256(prior.read_bytes()).hexdigest(),"temporal_graph_sha256":hashlib.sha256(raw_graph.read_bytes()).hexdigest(),
         "native_verification_sha256":hashlib.sha256(native.encode()).hexdigest(),
         "projection_sha256":hashlib.sha256(evidence.encode()).hexdigest(),"health":health,"operator":"assistant"})
    save("Request.json",request)
    req=urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",data=json.dumps(request).encode(),headers={"Content-Type":"application/json"})
    output=[];reason=[];usage=None;done=False;finish=None;start=time.monotonic()
    print("D — Native-verified temporal mission started",flush=True)
    with (a.output/"Raw.sse").open("xb") as stream,urllib.request.urlopen(req,timeout=86400) as res:
        for line in res:
            stream.write(line);stream.flush()
            if not line.startswith(b"data:"):continue
            payload=line[5:].strip()
            if payload==b"[DONE]":done=True;break
            if not payload:continue
            event=json.loads(payload);usage=event.get("usage") or usage
            for choice in event.get("choices",[]):
                delta=choice.get("delta",{})
                if delta.get("content"):output.append(delta["content"])
                if delta.get("reasoning_content"):reason.append(delta["reasoning_content"])
                finish=choice.get("finish_reason") or finish
    (a.output/"Response.txt").write_text("".join(output))
    (a.output/"Reasoning.txt").write_text("".join(reason))
    result={"seconds":time.monotonic()-start,"usage":usage,"finish_reason":finish,"stream_completed":done}
    save("Operational-Results.json",result);print(json.dumps(result),flush=True)
    assert done and finish=="stop"
if __name__=="__main__":main()
