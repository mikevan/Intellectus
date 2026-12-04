"""Integrated Witness-first MVS semantic orchestration. No comparison ablations.

Each stage records immutable evidence in a fresh local campaign. The model is
only a semantic proposal/expression port; no tools or execution are delegated to it.
"""
import argparse,collections,hashlib,json,os,re,subprocess,sys,time,urllib.request
from pathlib import Path
from compile_hierarchy import compile_hierarchy
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]

def main():
    ap=argparse.ArgumentParser();ap.add_argument("original",type=Path);ap.add_argument("output",type=Path)
    a=ap.parse_args();original=a.original.resolve();run=a.output.resolve();run.mkdir(parents=True,exist_ok=False)
    def read(name):return json.loads((original/name).read_text())
    def save(name,value):(run/name).write_text(json.dumps(value,indent=2,ensure_ascii=False))
    def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    def execute(name,cmd):
        start=time.monotonic()
        p=subprocess.run([str(x) for x in cmd],capture_output=True,text=True,timeout=180)
        (run/(name+".log")).write_text(p.stdout+p.stderr)
        save(name+"-Execution.json",{"argv":[str(x) for x in cmd],"exit":p.returncode,"seconds":time.monotonic()-start})
        if p.returncode:raise RuntimeError(name+" failed")
    freeze=read("Freeze.json")
    revision=freeze["revision"]
    hi=REPO/".intellectus-local/NSR/build/hierarchy-inspect"
    graph=read("Conceptual-Exchange.json")
    catalog=read("Witness-Candidate-Catalog.json")
    entries=read("Initial-Role-Entries.json")
    facts=read("Verified-Lifecycle-Projection.json")
    evidence_text="\n".join(f"{i+1}. {r['flow']}: {r['before']} -> {r['after']}; exit={r['exit']}; result={r['observable'].strip()}" for i,r in enumerate(facts))
    proposed={f["id"]:f for f in graph["flows"]}
    entries.append({"role":"conceptual","method":"Colibri source and Witness-first interpretation; inherited unchanged","body":{"status":"proposed","flows":len(proposed),"primitive_hypotheses":len(graph["steps"]),"relationships":len(graph["relationships"]),"artifact":digest(original/"Conceptual-Exchange.json")}})
    # Explicit adapter for observed alternative layout: ID|members|label|description.
    raw=original/"06b-Domain-Format-Revision/Response.txt"
    caps=[];seen=set();used=set()
    for line in raw.read_text().splitlines():
        if not line.strip():continue
        row=line.split("|")
        if len(row)!=4:raise ValueError("alternate layout: expected four fields")
        ident,members,label,desc=row
        members=members.split(",")
        if not re.fullmatch(r"CAP-[0-9]+",ident) or ident in seen or not label.strip() or not desc.strip() or len(set(members))!=len(members) or not set(members)<=set(proposed):raise ValueError("invalid alternate layout")
        seen.add(ident);used.update(members)
        caps.append({"id":ident,"flows":members,"label":label,"description":desc})
    if used!=set(proposed):raise ValueError("coverage incomplete")
    save("Continuation-Provenance.json",{"original":str(original),"original_status":"failed strict capability contract","adapter":"explicit layout ID|members|label|description; no semantic repair","original_hashes":{name:digest(original/name) for name in ["Freeze.json","Conceptual-Exchange.json","05-Conceptual-Flow-Acquisition/Response.txt","06-Domain-Capability-Composition/Response.txt","06b-Domain-Format-Revision/Response.txt","Initial-Role-Entries.json","Verified-Lifecycle-Projection.json","Witness-Candidate-Catalog.json"]},"continuation_script_sha256":digest(Path(__file__))})
    save("Domain-Exchange.json",caps)
    entries.append({"role":"domain","method":"Colibri revision; explicit observed-layout adapter","body":{"status":"proposed","capabilities":len(caps),"artifact":digest(run/"Domain-Exchange.json")}})
    print("Adapted",len(caps),"capabilities covering",len(used),"flows",flush=True)
    def infer(name,prompt):
        folder=run/name;folder.mkdir()
        reqbody={"model":"intellectus-qwen36","messages":[{"role":"user","content":prompt}],"temperature":0,"enable_thinking":False,"stream":True,"stream_options":{"include_usage":True}}
        (folder/"Request.json").write_text(json.dumps(reqbody,indent=2,ensure_ascii=False))
        req=urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",data=json.dumps(reqbody).encode(),headers={"Content-Type":"application/json"})
        content=[];reason=[];usage=None;finish=None;done=False;error=None;start=time.monotonic()
        print(name+" started",flush=True)
        try:
            with (folder/"Raw.sse").open("xb") as stream,urllib.request.urlopen(req,timeout=86400) as res:
                for line in res:
                    stream.write(line);stream.flush()
                    if not line.startswith(b"data:"):continue
                    p=line[5:].strip()
                    if p==b"[DONE]":done=True;break
                    if not p:continue
                    e=json.loads(p);usage=e.get("usage") or usage
                    for c in e.get("choices",[]):
                        d=c.get("delta",{})
                        if d.get("content"):content.append(d["content"])
                        if d.get("reasoning_content"):reason.append(d["reasoning_content"])
                        finish=c.get("finish_reason") or finish
        except Exception as e:error=repr(e)
        text="".join(content)
        (folder/"Response.txt").write_text(text);(folder/"Reasoning.txt").write_text("".join(reason))
        result={"seconds":time.monotonic()-start,"usage":usage,"finish_reason":finish,"stream_completed":done,"error":error}
        (folder/"Operational-Results.json").write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
        if not done or finish!="stop" or error:raise RuntimeError("inference incomplete")
        return text
    # Compile actual proposed semantics and retained evidence into native hierarchy.
    # Evidence nodes are scoped; source-only candidate regions are hypotheses.
    nodes=[];links=[]
    scope="MVS "+revision+" exploratory semantic hypotheses"
    def n(i,l,desc,status="Hypothesized",sc=scope,relation=None):
        r=dict(id=i,level=l,description=desc,qualification=status,scope=sc)
        if relation:r["relation"]=relation
        nodes.append(r)
    def edge(a,b,k="Composition"):links.append({"lower":a,"higher":b,"kind":k})
    refs={x for f in graph["flows"] for x in f["anchors"]}|{x for s in graph["steps"] for x in s["anchors"]}
    for ref in sorted(refs):
        rec=catalog[ref];observed=rec["kind"]=="root-execution" or bool(rec.get("observed_contexts"))
        n("evidence:"+ref,"Evidence",json.dumps(rec,ensure_ascii=False),"Verified" if observed else "Hypothesized","scoped observed activity identity" if observed else "source-only structural candidate")
    for f in graph["flows"]:
        n("flow:"+f["id"],"Flow",f["description"])
        for ref in sorted(set(f["anchors"])):edge("evidence:"+ref,"flow:"+f["id"],"EvidenceFor")
    for i,s in enumerate(graph["steps"]):
        sid=f"primitive:{i}";n(sid,"Primitive",s["primitive"]+": "+s["description"])
        edge(sid,"flow:"+s["flow"])
        for ref in sorted(set(s["anchors"])):edge("evidence:"+ref,sid,"EvidenceFor")
    for i,r in enumerate(graph["relationships"]):
        rid=f"relationship:{i}";n(rid,"Relationship",r["description"],relation=r["kind"])
        edge("flow:"+r["from"],rid,"RelationSource");edge("flow:"+r["to"],rid,"RelationTarget")
    for cap in caps:
        cid="capability:"+cap["id"];n(cid,"Capability",cap["label"]+": "+cap["description"])
        for f in sorted(set(cap["flows"])):edge("flow:"+f,cid)
        for i,r in enumerate(graph["relationships"]):
            if r["from"] in cap["flows"] or r["to"] in cap["flows"]:edge(f"relationship:{i}",cid)
    n("native-observation","Evidence",evidence_text,"Verified","bounded MVS native verified lifecycle")
    n("mission","Mission","Pending mission expression")
    edge("native-observation","mission","EvidenceFor")
    for cap in caps:edge("capability:"+cap["id"],"mission")
    hierarchy={"nodes":nodes,"links":links}
    save("Pre-Mission-Hierarchy.json",hierarchy)
    (run/"Pre-Mission-Hierarchy.nsh").write_bytes(compile_hierarchy(hierarchy))
    execute("07-Native-Hierarchy-Verification",[hi,run/"Pre-Mission-Hierarchy.nsh"])
    entries[-3 if False else next(i for i,e in enumerate(entries) if e["role"]=="skeptic")]["body"]["native_hierarchy_validation"]="passed; semantic proposals remain unresolved"
    save("Final-Role-Entries.json",entries)
    execute("08-Council-Final-Seal",["node",HERE/"seal_application_council.mjs",run/"Final-Role-Entries.json",run/"Final-Council.json","--complete"])
    # The narrator sees qualified graph projection, never application source.
    mission=infer("09-Mission-Expression","Express the application as a coherent business-level narrative derived from the complete acquired hierarchy and independently verified temporal evidence below. Explain the cooperating capabilities and internal flows, ordering and state evolution. Do not convert hypotheses into verified facts. Preserve the observed restoration lifecycle and distinguish temporal overlap from causality. State limitations and unknowns. Do not output code or JSON.\n\nFLOW AND RELATIONSHIP HYPOTHESES:\n"+json.dumps(graph,ensure_ascii=False)+"\n\nCAPABILITIES:\n"+json.dumps(caps,ensure_ascii=False)+"\n\nNATIVE-VERIFIED SCOPED OBSERVATIONS:\n"+evidence_text)
    next(x for x in nodes if x["id"]=="mission")["description"]=mission
    save("Final-Hierarchy.json",hierarchy);(run/"Final-Hierarchy.nsh").write_bytes(compile_hierarchy(hierarchy))
    execute("10-Native-Final-Hierarchy",[hi,run/"Final-Hierarchy.nsh"])
    summary={"status":"complete","original":str(original),"acquired_flows":len(proposed),"capabilities":len(caps),"primitive_hypotheses":len(graph["steps"]),"relationship_hypotheses":len(graph["relationships"]),"hierarchy_nodes":len(nodes),"hierarchy_links":len(links),"semantic_qualification":"pending independent assessment"}
    save("Summary.json",summary);print(json.dumps(summary,indent=2),flush=True)
if __name__=="__main__":main()
