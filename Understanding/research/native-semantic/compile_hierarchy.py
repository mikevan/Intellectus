"""Compile an explicit symbolic hierarchy into portable NSH1.
No inferred facts or automatic qualification. Native reader revalidates the graph.
"""
import argparse,json,struct
from pathlib import Path
from compile_graph import unique_pairs,require,fields
LEVELS=["Evidence","Primitive","Flow","Relationship","Capability","Mission"]
QUALIFICATIONS=["Hypothesized","Verified","Contradicted"]
RELATIONS=["None","Enables","Requires","Modifies","Prevents","Observes","Restores","Verifies","Unclassified"]
LINKS=["Composition","EvidenceFor","EvidenceAgainst","RelationSource","RelationTarget"]

def compile_hierarchy(graph):
    fields(graph,("nodes","links"))
    require(type(graph["nodes"]) is list and type(graph["links"]) is list,"expected arrays")
    require(len(graph["nodes"])<=100000 and len(graph["links"])<=100000,"record limit")
    symbols={};indices={};nodes=[];links=[]
    def sym(s):
        require(type(s) is str and bool(s) and len(s.encode())<=1024*1024,"invalid symbol")
        if s not in symbols:symbols[s]=len(symbols)
        return symbols[s]
    for i,n in enumerate(graph["nodes"]):
        fields(n,("id","level","qualification","description","scope"),("relation",))
        name=n["id"];require(type(name) is str and name and name not in indices,"invalid or repeated node id")
        indices[name]=i
        nodes.append(struct.pack("<BBIIIB",LEVELS.index(n["level"]),QUALIFICATIONS.index(n["qualification"]),
             sym(name),sym(n["description"]),sym(n["scope"]),RELATIONS.index(n.get("relation","None"))))
    for link in graph["links"]:
        fields(link,("lower","higher","kind"))
        require(link["lower"] in indices and link["higher"] in indices,"unknown graph node")
        links.append(struct.pack("<IIB",indices[link["lower"]],indices[link["higher"]],LINKS.index(link["kind"])))
    raw=[s.encode() for s in symbols]
    require(len(raw)<=100000 and sum(map(len,raw))<=16*1024*1024,"symbol limit")
    return b"NSH1"+struct.pack("<III",len(raw),len(nodes),len(links))+b"".join(struct.pack("<I",len(s))+s for s in raw)+b"".join(nodes+links)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("destination",type=Path);a=ap.parse_args()
    data=compile_hierarchy(json.loads(a.source.read_text(),object_pairs_hook=unique_pairs))
    with a.destination.open("xb") as f:f.write(data)
    print(f"Compiled {len(data)} hierarchy bytes; native validation required")
if __name__=="__main__":main()
