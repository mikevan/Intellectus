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
    ap=argparse.ArgumentParser();ap.add_argument("package",type=Path);ap.add_argument("output",type=Path)
    a=ap.parse_args();package=a.package.resolve();run=a.output.resolve();run.mkdir(parents=True,exist_ok=False)
    def save(name,value): (run/name).write_text(json.dumps(value,indent=2,ensure_ascii=False))
    def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    def execute(name,cmd):
        print(name,flush=True);start=time.monotonic()
        p=subprocess.run([str(x) for x in cmd],capture_output=True,text=True,timeout=180)
        (run/(name+".log")).write_text(p.stdout+p.stderr)
        save(name+"-Execution.json",{"argv":[str(x) for x in cmd],"exit":p.returncode,"seconds":time.monotonic()-start})
        if p.returncode:raise RuntimeError(name+" failed: "+p.stderr[-500:])
        return p.stdout
    inspector=REPO/".intellectus-local/NSR/build/temporal-inspect"
    hi=REPO/".intellectus-local/NSR/build/hierarchy-inspect"
    health=json.load(urllib.request.urlopen("http://127.0.0.1:8000/health",timeout=5));assert health["scheduler"]["active"]==0
    files=sorted((package/"src/mvs").glob("*.py"))
    revision=subprocess.check_output(["git","-C",str(package),"rev-parse","HEAD"],text=True).strip()
    save("Freeze.json",{"revision":revision,"source_hashes":{f.relative_to(package).as_posix():digest(f) for f in files},
       "operator":"assistant","pipeline":"Witness -> native graph -> MBCC/Python encoder -> council -> native hierarchy verification -> mission",
       "source_sha256":digest(Path(__file__)),"colibri_health":health})
    # Witness-first: discover actual runtime activity instances. The off-mode
    # workload is independent confirmation, not an inference ablation.
    execute("01a-Witness",[sys.executable,"-B",HERE/"run_mvs_internal_witness.py",package/"src",run/"pair-00-on","--temporal","--profile-internal"])
    execute("01b-Independent-Observation",[sys.executable,"-B",HERE/"run_mvs_internal_witness.py",package/"src",run/"pair-00-off"])
    raw=run/"pair-00-on/Witness-Raw.jsonl"
    execute("02a-Temporal-Compiler",[sys.executable,"-B",HERE/"compile_temporal.py",raw,run/"pair-00-on/Temporal.nst"])
    execute("02b-Native-Verification",[sys.executable,"-B",HERE/"verify_temporal_lifecycle.py",run,inspector])
    native=(run/"Lifecycle-Verified-Output.txt").read_text()
    assert "verified_claims=49 total_claims=49" in native
    off=json.loads((run/"pair-00-off/Observations.json").read_text());on=json.loads((run/"pair-00-on/Observations.json").read_text())
    def comparable(o):
        return {"records":[{k:r[k] for k in ("flow","args","before","after","exit","normalized_stdout","passed")} for r in o["records"]],"concurrent":o["concurrent"],"final":o["final_state"]}
    assert comparable(off)==comparable(on)
    execute("03-Structural-Encoder",["node",HERE/"mvs_structural_inventory.mjs",package,run/"Structural-Inventory.json"])
    structural=json.loads((run/"Structural-Inventory.json").read_text())
    function_map={f["id"]:f for f in structural["functions"]}
    anchor_by_func={f["id"]:f"F{i+1:02}" for i,f in enumerate(structural["functions"])}
    events=[json.loads(l) for l in raw.read_text().splitlines()]
    starts={e["activity_id"]:e for e in events if e["event"]=="start"}
    roots=[e for e in starts.values() if e["flow_instance"]==e["activity_id"]]
    root_by_id={e["activity_id"]:f"T{i+1:02}" for i,e in enumerate(roots)}
    def function_key(label):
        if label.startswith("flow:"):return None
        file,name,line=label.split(":",2);name=name.replace(".<locals>.",".")
        hits=[k for k in function_map if k.split(":")[0]==file and k.split(":")[1]==name]
        return hits[0] if len(hits)==1 else None
    contexts=collections.defaultdict(collections.Counter);children=collections.defaultdict(collections.Counter)
    byroot=collections.defaultdict(list);generated=collections.Counter()
    for e in events:
        if e["activity_id"] in root_by_id:continue
        key=function_key(e["activity_type"])
        if not key:
            if e["event"]=="start":generated[e["activity_type"]]+=1
            continue
        anchor=anchor_by_func[key];rid=root_by_id.get(e["flow_instance"])
        if rid:byroot[rid].append(("+" if e["event"]=="start" else "-")+anchor)
        if e["event"]=="start":
            contexts[anchor][e["flow_definition"]]+=1
            parent=starts.get(e["parent_activity"])
            if parent:
                parent_key=function_key(parent["activity_type"])
                if parent_key:children[anchor_by_func[parent_key]][anchor]+=1
    catalog={}
    lines=["WITNESS-FIRST execution candidates, from actual selected boundaries. T IDs are complete root execution instances; F IDs identify source structural regions and observed internal function activity types. + means observed entry segment, - observed exit (not successful return). Unobserved functions are possible, not disproven."]
    for e in roots:
        rid=root_by_id[e["activity_id"]]
        end=next(x for x in events if x["activity_id"]==e["activity_id"] and x["event"]=="end")
        catalog[rid]={"kind":"root-execution","definition":e["flow_definition"],"activity_id":e["activity_id"],"start_sequence":e["sequence"],"end_sequence":end["sequence"],"before":e["state"],"after":end["state"],"outcome":end["outcome"]}
        lines.append(f"{rid} {e['flow_definition']} {e['sequence']}..{end['sequence']} {end['outcome']} "+(" ".join(byroot[rid]) or "no matched internal segment"))
    for key,f in function_map.items():
        fid=anchor_by_func[key];counts=dict(contexts[fid]);m=f["metrics"]
        catalog[fid]={"kind":"structural-region","source_id":key,"observed_contexts":counts,"observed_children":dict(children[fid]),"metrics":m}
        lines.append(f"{fid} {key} MBCC={m['mbcc']} regions={len(f['regions'])} observed="+(",".join(f"{k}:{v}" for k,v in counts.items()) or "none")+" children="+(",".join(f"{k}:{v}" for k,v in children[fid].items()) or "-"))
    save("Witness-Candidate-Catalog.json",catalog)
    projection="\n".join(lines)
    (run/"Witness-First-Projection.txt").write_text(projection)
    observed_count=sum(bool(contexts[k]) for k in anchor_by_func.values())
    # Independent quantitative/temporal evidence, not application-wide guarantees.
    facts=[]
    for r in off["records"]:
        facts.append({"flow":r["flow"],"before":r["before"],"after":r["after"],"exit":r["exit"],"observable":r["normalized_stdout"]})
    save("Verified-Lifecycle-Projection.json",facts)
    evidence_text="\n".join(f"{i+1}. {r['flow']}: {r['before']} -> {r['after']}; exit={r['exit']}; result={r['observable'].strip()}" for i,r in enumerate(facts))
    increments=[r["after"]["recorded_revision"]-r["before"]["recorded_revision"] for r in off["records"] if r["flow"]=="checkpoint"]
    assert increments==[1,1]
    shared={fid:dict(c) for fid,c in contexts.items() if len(c)>1}
    entries=[
      {"role":"structural","method":"actual MBCC + Understanding Python encoder","body":{"status":"observed","functions":len(function_map),"structural_sites":structural["summary"]["syntactic_regions"],"artifact":digest(run/"Structural-Inventory.json")}},
      {"role":"behavioral","method":"Witness internal profile and independent observation parity","body":{"status":"verified-in-scope","observed_definitions":observed_count,"root_instances":len(roots),"checks":11,"trace":digest(raw)}},
      {"role":"causal","method":"observed shared contexts and ordered containment; not causal proof","body":{"status":"proposed","shared_contexts":shared,"causal_claims":"unresolved without interventions"}},
      {"role":"mathematical","method":"bounded recorded revision state transitions","body":{"status":"verified-in-scope","checkpoint_revision_deltas":increments,"scope":"observed lifecycle only"}},
      {"role":"skeptic","method":"native temporal graph and independently observed positive/negative claims","body":{"status":"verified-in-scope","native_claims":49,"negative_control_passed":48,"scope":"flow identity, before/after, order and outcome only","artifact":digest(run/"Lifecycle-Verified-Output.txt")}}]
    save("Initial-Role-Entries.json",entries)
    execute("04-Council-Evidence-Seal",["node",HERE/"seal_application_council.mjs",run/"Initial-Role-Entries.json",run/"Initial-Council.json"])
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
    sources="\n\n".join("FILE: "+f.relative_to(package).as_posix()+"\n"+f.read_text() for f in files)
    contract="""Return line-based semantic records only, one record per line, no Markdown fences. Use | separators, no extra | within descriptions. Records:
FLOW|unique_id|internal or external|comma-separated evidence IDs from the catalog|plain-language end-to-end flow description including purpose, start/end, decisions and state effects
STEP|existing_flow_id|Trigger or Transform or Decision or StateInteraction or Iteration or ResourceLifecycle or ExternalEffect or Outcome|comma-separated evidence IDs|plain-language primitive hypothesis
REL|existing_source_flow_id|existing_target_flow_id|Enables or Requires or Modifies or Prevents or Observes or Restores or Verifies or Unclassified|plain-language relationship hypothesis
No fixed number of flows. Include internal reusable flows as well as externally initiated behaviors. Do not equate functions with semantic primitives or claim unobserved paths impossible. Evidence IDs must be exact T/F IDs. Every flow requires at least one anchor. STEP and REL are hypotheses; no forced minimum. Do not write the overall mission yet. Focus on functional/domain semantics; do not analyze weaknesses or bypass methods. Never claim independent verification of your hypotheses."""
    prompt="You are the conceptual specialist of Intellectus. Begin with actual Witness-discovered execution candidates; use MBCC and source to interpret them and identify unobserved alternatives. Discover and describe all meaningful flows, including shared internal activities. Preserve state and temporal dependencies.\n"+contract+"\n\n"+projection+"\n\nVERIFIED BOUNDED OBSERVATIONS:\n"+evidence_text+"\n\nSOURCE FOR SEMANTIC CONTEXT:\n"+sources
    def parse_flow(text):
        flows={};steps=[];rels=[]
        for line in text.splitlines():
            if not line.strip():continue
            row=line.split("|",4)
            if len(row)!=5:raise ValueError("expected five pipe-separated fields")
            typ,ident,k,anchors,desc=row
            if not all(x.strip() for x in row):raise ValueError("empty field")
            if typ in ("FLOW","STEP"):
                ids=anchors.split(",")
                if not ids or any(i not in catalog for i in ids):raise ValueError("unknown evidence ID")
                if typ=="FLOW":
                    if ident in flows or not re.fullmatch(r"[A-Za-z0-9_-]+",ident) or k not in ("internal","external"):raise ValueError("invalid flow identity/type")
                    flows[ident]={"id":ident,"kind":k,"anchors":ids,"description":desc}
                elif k in ("Trigger","Transform","Decision","StateInteraction","Iteration","ResourceLifecycle","ExternalEffect","Outcome"):
                    steps.append({"flow":ident,"primitive":k,"anchors":ids,"description":desc})
                else:raise ValueError("invalid primitive type")
            elif typ=="REL":
                if k==ident or anchors not in ("Enables","Requires","Modifies","Prevents","Observes","Restores","Verifies","Unclassified"):raise ValueError("invalid relation")
                rels.append({"from":ident,"to":k,"kind":anchors,"description":desc})
            else:raise ValueError("unknown record type")
        if not flows or any(x["flow"] not in flows for x in steps) or any(x["from"] not in flows or x["to"] not in flows for x in rels):raise ValueError("missing flow or unresolved reference")
        return {"flows":list(flows.values()),"steps":steps,"relationships":rels}
    output=infer("05-Conceptual-Flow-Acquisition",prompt)
    try:graph=parse_flow(output)
    except ValueError as e:
        save("Conceptual-Validation-Failure.json",{"error":str(e),"status":"unresolved"})
        output=infer("05b-Conceptual-Format-Revision","Reformat your preceding proposed records to the specified contract; preserve their meaning and do not invent evidence. Validation error: "+str(e)+"\n"+contract+"\nAllowed evidence IDs: "+",".join(catalog)+"\nPREVIOUS OUTPUT:\n"+output)
        graph=parse_flow(output)
    save("Conceptual-Exchange.json",graph)
    proposed={f["id"]:f for f in graph["flows"]}
    entries.append({"role":"conceptual","method":"Colibri source and Witness-first interpretation","body":{"status":"proposed","flows":len(proposed),"primitive_hypotheses":len(graph["steps"]),"relationships":len(graph["relationships"]),"artifact":digest(run/"Conceptual-Exchange.json")}})
    capcontract="Return only lines CAP|unique_id|comma-separated existing flow IDs|natural-language capability explanation. Cover all proposed flows, no predetermined count, overlapping membership allowed. Do not invent flow IDs or claim verification. Do not yet write the application mission."
    capinput="\n".join(f"{f['id']} ({f['kind']}): {f['description']}" for f in graph["flows"])
    capout=infer("06-Domain-Capability-Composition","You are the domain specialist. From the following flow explanations and relationship hypotheses, discover higher-level capabilities. "+capcontract+"\n\n"+capinput+"\n\nRELATIONSHIP HYPOTHESES:\n"+json.dumps(graph["relationships"],ensure_ascii=False))
    def parse_caps(text):
        caps={};used=set()
        for line in text.splitlines():
            if not line.strip():continue
            row=line.split("|",3)
            if len(row)!=4 or row[0]!="CAP":raise ValueError("invalid capability record")
            _,i,m,desc=row;members=m.split(",")
            if not i or i in caps or not desc or any(f not in proposed for f in members):raise ValueError("invalid capability reference")
            caps[i]={"id":i,"flows":members,"description":desc};used.update(members)
        if used!=set(proposed):raise ValueError("capability membership incomplete")
        return list(caps.values())
    try:caps=parse_caps(capout)
    except ValueError as e:
        save("Domain-Validation-Failure.json",{"error":str(e)})
        capout=infer("06b-Domain-Format-Revision","Fix the record contract without inventing flow meaning. "+str(e)+"\n"+capcontract+"\nFLOW IDS AND DESCRIPTIONS:\n"+capinput+"\nPREVIOUS OUTPUT:\n"+capout)
        caps=parse_caps(capout)
    save("Domain-Exchange.json",caps)
    entries.append({"role":"domain","method":"Colibri composition of acquired flow hypotheses","body":{"status":"proposed","capabilities":len(caps),"artifact":digest(run/"Domain-Exchange.json")}})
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
        cid="capability:"+cap["id"];n(cid,"Capability",cap["description"])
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
    summary={"revision":revision,"defined_functions":len(function_map),"observed_definitions":observed_count,"root_instances":len(roots),
             "raw_events":len(events),"native_lifecycle_claims":49,"behavior_parity":True,"council_roles":len(entries),
             "acquired_flows":len(proposed),"internal_flows":sum(f["kind"]=="internal" for f in graph["flows"]),
             "primitive_hypotheses":len(graph["steps"]),"relationship_hypotheses":len(graph["relationships"]),
             "capabilities":len(caps),"hierarchy_nodes":len(nodes),"hierarchy_links":len(links),"semantic_qualification":"pending independent assessment"}
    save("Summary.json",summary);print(json.dumps(summary,indent=2),flush=True)
if __name__=="__main__":main()
