"""Preserve model-generated capability membership in native hierarchy.
Free-text relationship hypotheses stay opaque; no guessed primitive or causal edges.
"""
import argparse,json,re,hashlib,subprocess
from pathlib import Path
from compile_hierarchy import compile_hierarchy
from compile_graph import require,unique_pairs

def main():
    ap=argparse.ArgumentParser();ap.add_argument("run",type=Path);ap.add_argument("inspect",type=Path);a=ap.parse_args()
    flow_text=(a.run/"01-Individual-Flows/Response.txt").read_text()
    matches=list(re.finditer(r"^# (.+)$",flow_text,re.M))
    headings=[m.group(1) for m in matches]
    require(len(headings)==len(set(headings)) and len(headings)==7,"unexpected or duplicate flow headings")
    flow_fragments={m.group(1):flow_text[m.start():matches[i+1].start() if i+1<len(matches) else len(flow_text)]
                    for i,m in enumerate(matches)}
    caps=json.loads((a.run/"02B-Capability-Discovery/Response.txt").read_text(),object_pairs_hook=unique_pairs)
    require(type(caps) is dict and set(caps)=={"capabilities"} and type(caps["capabilities"]) is list,"invalid capability envelope")
    scope="MVS frozen source revision db502d162c1e2b2ff4c4122318b9d68d71c483c7; source-only descriptions; unqualified"
    base=[];links=[];used=set();ids=set();opaque=0;relation_count=0
    def node(id,level,description,qualification="Hypothesized",sc=scope,relation=None):
        result=dict(id=id,level=level,description=description,qualification=qualification,scope=sc)
        if relation:result["relation"]=relation
        return result
    def edge(lower,higher,kind="Composition"):return dict(lower=lower,higher=higher,kind=kind)
    for h,fragment in flow_fragments.items():base.append(node("flow:"+h,"Flow",fragment))
    for cap in caps["capabilities"]:
        require(type(cap) is dict and set(cap)=={"id","name","explanation","flows","relationships"},"invalid capability fields")
        require(type(cap["id"]) is str and cap["id"] and cap["id"] not in ids,"invalid capability id")
        require(type(cap["name"]) is str and cap["name"] and type(cap["explanation"]) is str and cap["explanation"],"invalid explanation")
        require(type(cap["flows"]) is list and cap["flows"] and all(type(h) is str and h in flow_fragments for h in cap["flows"]),"unknown flow membership")
        require(len(cap["flows"])==len(set(cap["flows"])),"duplicate membership")
        require(type(cap["relationships"]) is list,"invalid relationships")
        cid="capability:"+cap["id"];ids.add(cap["id"])
        base.append(node(cid,"Capability",json.dumps({"name":cap["name"],"explanation":cap["explanation"],"relationship_hypotheses":cap["relationships"]},ensure_ascii=False)))
        for j,rel in enumerate(cap["relationships"]):
            if (type(rel) is dict and set(rel)=={"source","target","hypothesis"}
                and type(rel["source"]) is str and rel["source"] in flow_fragments
                and type(rel["target"]) is str and rel["target"] in flow_fragments
                and type(rel["hypothesis"]) is str and rel["hypothesis"]):
                rid="relationship:"+cap["id"]+":"+str(j)
                base.append(node(rid,"Relationship",rel["hypothesis"],relation="Unclassified"))
                links.extend([edge("flow:"+rel["source"],rid,"RelationSource"),
                              edge("flow:"+rel["target"],rid,"RelationTarget"),
                              edge(rid,cid)])
                relation_count+=1
            else:opaque+=1
        for h in cap["flows"]:links.append(edge("flow:"+h,cid));used.add(h)
    missing=sorted(set(headings)-used)
    summary={"flow_count":len(headings),"capability_count":len(ids),"membership_coverage":len(used),"missing_flows":missing,
             "unclassified_relationship_nodes":relation_count,"opaque_relationship_hypotheses":opaque,"primitive_nodes":0,
             "limitations":"The acquisition is prose, so no primitive nodes or specific causal types were fabricated; explicit endpoints are preserved as unclassified relationship hypotheses."}
    (a.run/"Graph-Coverage.json").write_text(json.dumps(summary,indent=2))
    require(not missing,"incomplete flow membership; no graph completion by repair")
    for branch in ("03B-Hierarchical-Mission","03C-Evidence-Constrained-Mission"):
        folder=a.run/branch
        mission=(folder/"Response.txt").read_text()
        nodes=base+[node("mission","Mission",mission)]
        edges=links+[edge("capability:"+id,"mission") for id in sorted(ids)]
        if branch.startswith("03C"):
            # Evidence input is preserved, not asserted as full proof of the mission.
            ev=(a.run/"Evidence-Constraint.txt").read_text()
            nodes.append(node("independent-bounded-observations","Evidence",ev,"Verified",
                              "disposable MVS workflow and scoped revision-pair reference observations"))
            edges.append(edge("independent-bounded-observations","mission","EvidenceFor"))
        graph={"nodes":nodes,"links":edges}
        (folder/"Hierarchy-Exchange.json").write_text(json.dumps(graph,indent=2,ensure_ascii=False))
        data=compile_hierarchy(graph);(folder/"Hierarchy.nsh").write_bytes(data)
        done=subprocess.run([str(a.inspect.resolve()),str(folder/"Hierarchy.nsh")],capture_output=True,text=True)
        (folder/"Hierarchy-Inspection.txt").write_text(done.stdout+done.stderr)
        require(done.returncode==0,"native hierarchy validation failed")
        summary[branch]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"nodes":len(nodes),"links":len(edges)}
    (a.run/"Graph-Coverage.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
