"""Operator-independent bounded engineering oracle; not TFO/NSR scientific qualification."""
import argparse, hashlib, json, random, subprocess, tempfile, time
from pathlib import Path
from compile_graph import compile_graph

HERE=Path(__file__).resolve().parent

def run_oracle(executable, binary, sequences):
    lines=[]; expected=[]
    for total, requests in sequences:
        lines.append(f"BASE available {total} reserved 0")
        # Ledger representation deliberately differs from graph's mutable balances.
        outstanding=0; epoch=0
        for flow,quantity in requests:
            lines.append(f"{flow} quantity {quantity}")
            delta=quantity if flow=="reserve" else -quantity
            candidate=outstanding+delta
            accepted=quantity>0 and 0<=candidate<=total
            if accepted: outstanding=candidate; epoch+=1
            expected.append({"accepted":accepted,"epoch":epoch,
                             "state":{"available":total-outstanding,"reserved":outstanding}})
    start=time.monotonic()
    proc=subprocess.run([str(executable),str(binary)],input="\n".join(lines)+"\n",
                        text=True,capture_output=True,timeout=60)
    elapsed=time.monotonic()-start
    actual=[]
    for line in proc.stdout.splitlines():
        parts=line.split()
        if len(parts)<2 or len(parts)%2 or parts[0] not in ("accept","reject"):
            raise ValueError("malformed native report")
        actual.append({"accepted":parts[0]=="accept","epoch":int(parts[1]),
                       "state":{parts[i]:int(parts[i+1]) for i in range(2,len(parts),2)}})
    failures=[i for i in range(max(len(actual),len(expected)))
              if i>=len(actual) or i>=len(expected) or actual[i]!=expected[i]]
    return {"checks":len(expected),"passed":len(expected)-sum(i<len(expected) for i in failures),
            "failure_indices":failures,"exit_code":proc.returncode,"elapsed_seconds":elapsed,
            "stdin":lines,"expected":expected,"actual":actual,"stderr":proc.stderr}

def main():
    p=argparse.ArgumentParser();p.add_argument("executable",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    fixture=HERE/"fixtures/bounded-inventory.json"
    source=json.loads(fixture.read_text())
    graph=compile_graph(source)
    (a.output/"Control.nsr").write_bytes(graph)
    # Independent deterministic held-out sequences, fixed before execution.
    sequences=[]
    for total in range(0,13):
        for quantity in range(-2,16):
            sequences.append((total,[("reserve",quantity),("release",quantity)]))
    for seed in range(20):
        rng=random.Random(seed)
        sequences.append((seed%13,[(rng.choice(["reserve","release"]),rng.randrange(-2,16)) for _ in range(50)]))
    (a.output/"Frozen-Cases.json").write_text(json.dumps(sequences,indent=2))
    freeze={"fixture_sha256":hashlib.sha256(fixture.read_bytes()).hexdigest(),
            "graph_sha256":hashlib.sha256(graph).hexdigest(),
            "executable_sha256":hashlib.sha256(a.executable.read_bytes()).hexdigest(),
            "source_hashes":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in HERE.iterdir() if f.is_file()},
            "seed_range":[0,19],"condition":"authored bounded control, independent ledger oracle"}
    (a.output/"Freeze.json").write_text(json.dumps(freeze,indent=2))
    result=run_oracle(a.executable.resolve(),a.output/"Control.nsr",sequences)
    (a.output/"Oracle-Comparison.json").write_text(json.dumps(result,indent=2))
    # Negative control: omit one state change; oracle must detect it.
    mutant=json.loads(fixture.read_text())
    n=next(n for n in mutant["nodes"] if n["id"]=="reserve_reserved")
    n.pop("subject");n.pop("rhs");n["op"]="Nop"
    (a.output/"Mutation.nsr").write_bytes(compile_graph(mutant))
    negative=run_oracle(a.executable.resolve(),a.output/"Mutation.nsr",sequences)
    (a.output/"Mutation-Comparison.json").write_text(json.dumps(negative,indent=2))
    summary={"positive_checks":result["checks"],"positive_passed":result["passed"],
             "positive_exit":result["exit_code"],"mutant_checks":negative["checks"],
             "mutant_passed":negative["passed"],"mutant_exit":negative["exit_code"],
             "mutant_detected":bool(negative["failure_indices"]),
             "graph_bytes":len(graph),"exchange_bytes":fixture.stat().st_size,
             "prediction_seconds":result["elapsed_seconds"]}
    (a.output/"Summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
    assert not result["failure_indices"] and result["exit_code"]==0
    assert summary["mutant_detected"] and negative["exit_code"]==0
if __name__=="__main__": main()
