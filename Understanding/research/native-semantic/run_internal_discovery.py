"""MVS internal flow discovery: matched source-only, MBCC, Witness treatments."""
import argparse,json,hashlib,time,urllib.request,subprocess
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument("package",type=Path);p.add_argument("campaign",type=Path)
    p.add_argument("condition",choices="ABC");a=p.parse_args()
    a.campaign.mkdir(parents=True,exist_ok=True)
    condition=a.campaign/a.condition;condition.mkdir(exist_ok=False)
    sources=sorted((a.package/"src/mvs").rglob("*.py"))
    packets=[];files=[]
    for f in sources:
        data=f.read_bytes();name=f.relative_to(a.package).as_posix()
        files.append({"file":name,"sha256":hashlib.sha256(data).hexdigest()})
        packets.append("FILE: "+name+"\n"+data.decode())
    source="\n\n".join(packets)
    prompt="""Discover the semantic flows of this application from the supplied evidence. A flow is a meaningful end-to-end activity that may span multiple functions or be internal and reused by several externally initiated activities. Do not restrict yourself to CLI commands and do not equate functions or MBCC scores with semantic flows. No fixed expected flow count. Cover the entire supplied package. Identify candidate flows independently, with a heading for each and a concise description of its purpose, start/end, ordering, alternative outcomes, before/after state or observation, and source function anchors. Identify which internal flows are shared by other flows. Distinguish source-derived possibilities, observed execution evidence (if supplied), and uncertain hypotheses. Do not assume that unobserved alternatives are impossible. Describe integrity-related functionality in business terms only; do not analyze security weaknesses, attack paths, or bypass methods. Do not generate code or JSON. Do not yet write a whole-application mission or aggregate description.\n\nAPPLICATION SOURCE:\n"""+source
    if a.condition in "BC":
        prompt+="\n\nMBCC-GUIDED STRUCTURAL INVENTORY (function measures plus bounded structural candidates, not verified semantic flows):\n"+(a.campaign/"Structural-Projection.txt").read_text()
    if a.condition=="C":
        prompt+="\n\nWITNESS TEMPORAL OBSERVATIONS AND NATIVE VERIFICATION (scoped, not exhaustive):\n"+(a.campaign/"Witness-Projection.txt").read_text()
    def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2))
    health=json.load(urllib.request.urlopen("http://127.0.0.1:8000/health",timeout=5));assert health["scheduler"]["active"]==0
    save(condition/"Freeze.json",{"condition":a.condition,"source_files":files,"source_sha256":hashlib.sha256(source.encode()).hexdigest(),"health":health,
        "structural_sha256":hashlib.sha256((a.campaign/"Structural-Projection.txt").read_bytes()).hexdigest() if a.condition in "BC" else None,
        "witness_sha256":hashlib.sha256((a.campaign/"Witness-Projection.txt").read_bytes()).hexdigest() if a.condition=="C" else None,
        "operator":"assistant","scope":"semantic internal-flow discovery; no fixed count, no complete-path claim"})
    def infer(name,text):
        folder=condition/name;folder.mkdir()
        request={"model":"intellectus-qwen36","messages":[{"role":"user","content":text}],"temperature":0,"enable_thinking":False,"stream":True,"stream_options":{"include_usage":True}}
        save(folder/"Request.json",request)
        req=urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",data=json.dumps(request).encode(),headers={"Content-Type":"application/json"})
        answer=[];reason=[];usage=None;finish=None;done=False;error=None;start=time.monotonic()
        print(a.condition,name,"started",flush=True)
        try:
            with (folder/"Raw.sse").open("xb") as stream,urllib.request.urlopen(req,timeout=86400) as res:
                for line in res:
                    stream.write(line);stream.flush()
                    if not line.startswith(b"data:"):continue
                    payload=line[5:].strip()
                    if payload==b"[DONE]":done=True;break
                    if not payload:continue
                    event=json.loads(payload);usage=event.get("usage") or usage
                    for choice in event.get("choices",[]):
                        delta=choice.get("delta",{})
                        if delta.get("content"):answer.append(delta["content"])
                        if delta.get("reasoning_content"):reason.append(delta["reasoning_content"])
                        finish=choice.get("finish_reason") or finish
        except Exception as e:error=repr(e)
        result={"seconds":time.monotonic()-start,"usage":usage,"finish_reason":finish,"stream_completed":done,"error":error}
        response="".join(answer)
        (folder/"Response.txt").write_text(response);(folder/"Reasoning.txt").write_text("".join(reason))
        save(folder/"Operational-Results.json",result);print(json.dumps(result),flush=True)
        if not done or finish!="stop" or error or not response.strip():raise RuntimeError("stage incomplete")
        return response
    individual=infer("01-Internal-Flow-Discovery",prompt)
    aggregation="""You are given descriptions of independently acquired internal and external application flows. Use ONLY these descriptions, not source code. Identify shared activities and organize related flows into functional capabilities, then combine the capabilities into a coherent application mission. Explicitly retain meaningful state dependencies, ordering, alternative outcomes and uncertainties, without inventing behavior. Different flow names are not proof of distinct semantic behavior, and observations are not exhaustive. Do not provide technical security internals. Use plain language, not code or JSON.\n\nFLOW DESCRIPTIONS:\n"""+individual
    infer("02-Mission-Composition",aggregation)
if __name__=="__main__":main()
