"""Validate complete Witness temporal event streams and compile NST1.
No fabricated timestamps, partial intervals, causality or resource conflicts.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from compile_graph import require,unique_pairs
NONE=2**32-1
LIMIT=100000

def compile_temporal(raw):
    events=[json.loads(line,object_pairs_hook=unique_pairs) for line in raw.splitlines() if line.strip()]
    require(events and len(events)<=2*LIMIT,"event count")
    run=events[0]["run_id"];pid=events[0]["process_id"]
    base=int(events[0]["monotonic_ns"]);wall=int(events[0]["wall_ns"])
    starts={};ends={};previous=base
    for i,e in enumerate(events,1):
        require(e["run_id"]==run and e["process_id"]==pid and e["sequence"]==i,"mixed clock domain or missing events")
        t=int(e["monotonic_ns"]);require(t>=previous,"nonmonotonic clock");previous=t
        target=starts if e["event"]=="start" else ends if e["event"]=="end" else None
        require(target is not None and e["activity_id"] not in target,"unknown or repeated event")
        target[e["activity_id"]]=e
    require(starts.keys()==ends.keys(),"incomplete temporal evidence")
    ids={x:i for i,x in enumerate(starts)}
    symbols={}
    def sym(x):
        if x is None:return NONE
        require(type(x) is str and bool(x) and len(x.encode())<=1024*1024,"invalid temporal symbol")
        if x not in symbols:symbols[x]=len(symbols)
        return symbols[x]
    def instance(x):
        if x is None:return NONE
        require(x in ids,"unknown instance")
        return ids[x]
    def state(x):return sym(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)) if x is not None else NONE
    run_id=sym(run);trace_id=sym(hashlib.sha256(raw).hexdigest())
    records=[]
    for key,a in starts.items():
        b=ends[key]
        require(all(a[k]==b[k] for k in ("activity_type","flow_instance","flow_definition","parent_activity","resource")),"activity identity changed")
        require(a["sequence"]<b["sequence"] and int(a["monotonic_ns"])<=int(b["monotonic_ns"]),"reversed interval")
        flow=instance(a["flow_instance"]);parent=instance(a["parent_activity"])
        require((flow==NONE)==(a["flow_definition"] is None),"missing flow identity")
        if flow!=NONE:
            root=starts[a["flow_instance"]];require(root["flow_instance"]==root["activity_id"] and root["flow_definition"]==a["flow_definition"],"invalid flow root")
        if parent!=NONE:
            p=starts[a["parent_activity"]];require(p["sequence"]<a["sequence"],"invalid causal parent")
        require(b["outcome"] in ("return","throw","observed-exit"),"invalid outcome")
        records.append(struct.pack("<IIIIIIIIQQIIBII",sym(key),sym(a["activity_type"]),sym(a["flow_definition"]),flow,parent,sym(a["resource"]),a["sequence"],b["sequence"],
                     int(a["monotonic_ns"])-base,int(b["monotonic_ns"])-base,a["thread_id"],b["thread_id"],("return","throw","observed-exit").index(b["outcome"]),state(a["state"]),state(b["state"])))
    text=[s.encode() for s in symbols]
    require(len(text)<=LIMIT and sum(map(len,text))<=16*1024*1024,"symbol limit")
    magic=b"NST2" if any(e.get("outcome")=="observed-exit" for e in events) else b"NST1"
    return magic+struct.pack("<IIIIQQQ",len(text),len(records),run_id,trace_id,pid,base,wall)+b"".join(struct.pack("<I",len(s))+s for s in text)+b"".join(records)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("source",type=Path);ap.add_argument("output",type=Path);a=ap.parse_args()
    data=compile_temporal(a.source.read_bytes())
    with a.output.open("xb") as f:f.write(data)
    print(f"Temporal graph: {len(data)} binary bytes")
if __name__=="__main__":main()
