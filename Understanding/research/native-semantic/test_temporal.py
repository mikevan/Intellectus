"""Recorded fixture and malformed temporal-stream controls."""
import argparse,copy,json,subprocess,tempfile,threading,unittest,sys
from pathlib import Path
from compile_temporal import compile_temporal
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"Witness/hooks"))
from witness_temporal import TemporalRecorder

def main():
    p=argparse.ArgumentParser();p.add_argument("inspector",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);raw=a.output/"Synthetic-Witness.jsonl"
    with TemporalRecorder(raw) as rec:
        barrier=threading.Barrier(2)
        def work(label):
            with rec.span("flow:"+label,flow_definition=label,resource="R"):
                with rec.span("observe",resource="R"):barrier.wait(timeout=5)
        th=[threading.Thread(target=work,args=(label,)) for label in ("A","B")]
        for t in th:t.start()
        for t in th:t.join()
        assert rec.errors==0
    events=[json.loads(x) for x in raw.read_text().splitlines()]
    data=compile_temporal(raw.read_bytes());(a.output/"Synthetic.nst").write_bytes(data)
    result=subprocess.run([str(a.inspector.resolve()),str(a.output/"Synthetic.nst")],capture_output=True,text=True)
    (a.output/"Native-Inspection.txt").write_text(result.stdout+result.stderr)
    checks={"synthetic_overlap":result.returncode==0 and "same_type_pairs=1" in result.stdout and "same_resource_same_type_pairs=1" in result.stdout}
    def attempt(label,rows):
        b="\n".join(json.dumps(x) for x in rows).encode()
        (a.output/(label+".jsonl")).write_bytes(b)
        try:compile_temporal(b);checks[label]=False
        except (ValueError,KeyError,TypeError):checks[label]=True
    attempt("incomplete",events[:-1])
    x=copy.deepcopy(events);x[2]["run_id"]="other";attempt("mixed-clock",x)
    x=copy.deepcopy(events);x[2]["sequence"]=99;attempt("missing-sequence",x)
    x=copy.deepcopy(events);x[2]["monotonic_ns"]="0";attempt("reversed-clock",x)
    x=copy.deepcopy(events);x[-1]["flow_instance"]="unknown";attempt("changed-identity",x)
    x=copy.deepcopy(events);x[0]["parent_activity"]="unknown";attempt("unknown-parent",x)
    (a.output/"Truncated.nst").write_bytes(data[:-1])
    result=subprocess.run([str(a.inspector.resolve()),str(a.output/"Truncated.nst")],capture_output=True,text=True)
    checks["truncated_binary_rejected"]=result.returncode!=0
    (a.output/"Summary.json").write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks,indent=2));assert all(checks.values())
if __name__=="__main__":main()
