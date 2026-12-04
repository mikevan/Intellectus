"""Acquire a bounded typed MVS flow; do not repair or score output."""
import argparse,ast,hashlib,json,time,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("source",type=Path)
    ap.add_argument("run",type=Path)
    ap.add_argument("--thinking",choices=["on","off"],default="off")
    ap.add_argument("--prompt",type=Path,default=HERE/"fixtures/mvs-revision-pair-prompt.txt")
    args=ap.parse_args()
    args.run.mkdir(parents=True,exist_ok=False)
    source=args.source.read_text()
    tree=ast.parse(source)
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="_resolve_pair")
    # Include the state-reading abstraction in the source packet. No oracle data.
    head=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="_head")
    lines=source.splitlines()
    packet="\n\n".join("\n".join(f"{i+1}: {lines[i]}" for i in range(n.lineno-1,n.end_lineno)) for n in (head,fn))
    prompt=args.prompt.read_text()+packet
    health=json.load(urllib.request.urlopen("http://127.0.0.1:8000/health",timeout=5))
    assert health["scheduler"]["active"]==0,"Colibri already running a request"
    request={"model":"intellectus-qwen36","messages":[{"role":"user","content":prompt}],
             "temperature":0,"enable_thinking":args.thinking=="on","stream":True,
             "stream_options":{"include_usage":True}}
    def save(name,obj):
        (args.run/name).write_text(json.dumps(obj,indent=2))
    save("Freeze.json",{"condition":"bounded typed source-only acquisition; not full MVS",
                       "source_sha256":hashlib.sha256(args.source.read_bytes()).hexdigest(),
                       "prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest(),
                       "health":health,"thinking":args.thinking})
    save("Request.json",request)
    req=urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",
                                data=json.dumps(request).encode(),headers={"Content-Type":"application/json"})
    started=time.monotonic(); text=[];reason=[];done=False;finish=None;usage=None;failure=None
    try:
        with (args.run/"Raw.sse").open("xb") as raw, urllib.request.urlopen(req,timeout=86400) as response:
            for line in response:
                raw.write(line);raw.flush()
                if not line.startswith(b"data:"):continue
                payload=line[5:].strip()
                if payload==b"[DONE]":done=True;break
                if not payload:continue
                event=json.loads(payload);usage=event.get("usage") or usage
                for choice in event.get("choices",[]):
                    delta=choice.get("delta",{})
                    if delta.get("content"):text.append(delta["content"])
                    if delta.get("reasoning_content"):reason.append(delta["reasoning_content"])
                    finish=choice.get("finish_reason") or finish
    except Exception as e: failure=repr(e)
    answer="".join(text)
    (args.run/"Response.txt").write_text(answer)
    (args.run/"Reasoning.txt").write_text("".join(reason))
    valid=False;error=None
    try:
        obj=json.loads(answer)
        if not isinstance(obj,dict):raise ValueError("expected object")
        valid=True
        (args.run/"Acquired-Exchange.json").write_text(answer)
    except ValueError as e:error=str(e)
    result={"stream_completed":done,"finish_reason":finish,"usage":usage,
            "valid_json":valid,"serialization_error":error,"transport_error":failure,
            "seconds":time.monotonic()-started,"semantic_qualification":"PENDING"}
    save("Operational-Results.json",result); print(json.dumps(result,indent=2))
if __name__=="__main__":main()
