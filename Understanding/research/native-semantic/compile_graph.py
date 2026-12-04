"""Compile a narrow typed exchange graph into portable NSR2 bytes.

No inferred or repaired semantics: missing, unknown and invalid fields fail.
The exchange document is an input contract; binary is the native representation.
"""
import argparse
import json
import struct
from pathlib import Path

NONE = 2**32 - 1
PRIMITIVES = ["Trigger", "Transform", "Decision", "StateInteraction",
              "Iteration", "ResourceLifecycle", "ExternalEffect", "Outcome"]
OPS = ["Nop", "AtLeast", "Equal", "Set", "Add", "Accept", "Reject", "Subtract"]
SOURCES = ["Literal", "State", "Input"]
LIMIT = 100_000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, required, optional=()):
    require(type(obj) is dict and set(required) <= obj.keys()
            and obj.keys() <= set(required) | set(optional), "invalid object fields")


def integer(value):
    require(type(value) is int and -(2**63) <= value < 2**63, "invalid integer")
    return value


def unique_pairs(pairs):
    d = {}
    for k, v in pairs:
        require(k not in d, "duplicate object key")
        d[k] = v
    return d


def compile_graph(graph):
    fields(graph, ("nodes", "flows", "relations"))
    for name in graph:
        require(type(graph[name]) is list and len(graph[name]) <= LIMIT, "record limit")
    symbols = {}
    def symbol(s):
        require(type(s) is str and s and len(s.encode()) <= 2**20, "invalid symbol")
        if s not in symbols:
            symbols[s] = len(symbols)
        return symbols[s]
    def optional_symbol(obj, key):
        return symbol(obj[key]) if key in obj else NONE
    def indices(records):
        result = {}
        for i, r in enumerate(records):
            require(type(r) is dict and type(r.get("id")) is str and r["id"], "missing record id")
            require(r["id"] not in result, "duplicate record id")
            result[r["id"]] = i
        return result
    nodes, flows = indices(graph["nodes"]), indices(graph["flows"])
    def lookup(index, key):
        require(type(key) is str and key in index, "unknown graph reference")
        return index[key]
    ns, fs, rs = [], [], []
    for n in graph["nodes"]:
        fields(n, ("id", "primitive", "op"), ("subject", "rhs", "next", "otherwise", "evidence"))
        p = PRIMITIVES.index(n["primitive"])
        op = OPS.index(n["op"])
        is_decision = op in (1,2)
        is_write = op in (3,4,7)
        is_terminal = op in (5,6)
        require((is_decision and p == 2) or (is_write and p in (1,3)) or
                (is_terminal and p == 7) or (op == 0 and p not in (2,7)), "invalid primitive/op")
        require(("subject" in n) == (is_decision or is_write) and
                ("rhs" in n) == (is_decision or is_write), "invalid operand fields")
        require(("next" in n) == (not is_terminal) and ("otherwise" in n) == is_decision, "invalid graph edge")
        subject, subject_source, rhs_kind, rhs_ref, rhs_val = NONE, 1, 0, NONE, 0
        if is_decision or is_write:
            fields(n["subject"], ("source", "ref"))
            subject_source = SOURCES.index(n["subject"]["source"])
            require(subject_source == 1 or (is_decision and subject_source == 2), "invalid left operand")
            subject = symbol(n["subject"]["ref"])
            rhs = n["rhs"]
            require(type(rhs) is dict and "source" in rhs, "invalid right operand")
            rhs_kind = SOURCES.index(rhs["source"])
            if rhs_kind == 0:
                fields(rhs, ("source", "value"))
                rhs_val = integer(rhs["value"])
            else:
                fields(rhs, ("source", "ref"))
                rhs_ref = symbol(rhs["ref"])
        ns.append(struct.pack("<BBIqIIIBIB",p,op,subject,rhs_val,
                  lookup(nodes,n["next"]) if "next" in n else NONE,
                  lookup(nodes,n["otherwise"]) if "otherwise" in n else NONE,
                  optional_symbol(n,"evidence"),rhs_kind,rhs_ref,subject_source))
    for f in graph["flows"]:
        fields(f, ("id","entry"))
        fs.append(struct.pack("<II",symbol(f["id"]),lookup(nodes,f["entry"])))
    for r in graph["relations"]:
        fields(r, ("from","to","meaning"), ("evidence",))
        rs.append(struct.pack("<IIII",lookup(flows,r["from"]),lookup(flows,r["to"]),
                              symbol(r["meaning"]),optional_symbol(r,"evidence")))
    raw = [s.encode() for s in symbols]
    require(len(raw)<=LIMIT and sum(map(len, raw))<=16*2**20, "symbol limit")
    return (b"NSR2"+struct.pack("<IIII",len(raw),len(ns),len(fs),len(rs))+
            b"".join(struct.pack("<I",len(s))+s for s in raw)+b"".join(ns+fs+rs))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    graph=json.loads(args.source.read_text(),object_pairs_hook=unique_pairs)
    data=compile_graph(graph)
    with args.output.open("xb") as f:
        f.write(data)
    print(f"Compiled {len(data)} native graph bytes")

if __name__=="__main__":
    main()
