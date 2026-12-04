"""Paired Witness off/on overhead experiment, preserving individual results."""
import argparse,hashlib,json,random,statistics,subprocess,sys,time
from pathlib import Path
from compile_temporal import compile_temporal
HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument("package",type=Path);p.add_argument("inspector",type=Path);p.add_argument("output",type=Path);p.add_argument("--pairs",type=int,default=20);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    order=[["off","on"] if i%2==0 else ["on","off"] for i in range(a.pairs)]
    (a.output/"Freeze.json").write_text(json.dumps({"pairs":a.pairs,"order":order,"package_core_sha256":hashlib.sha256((a.package/"mvs/core.py").read_bytes()).hexdigest(),
        "workload_sha256":hashlib.sha256((HERE/"run_mvs_temporal.py").read_bytes()).hexdigest(),
        "recorder_sha256":hashlib.sha256((HERE.parents[2]/"Witness/hooks/witness_temporal.py").read_bytes()).hexdigest(),
        "condition":"paired fresh processes, identical benign lifecycle and concurrent reads; temporal off/on"},indent=2))
    pairs=[]
    def normalized(o):
        return {"records":[{k:r[k] for k in ("flow","args","before","after","exit","normalized_stdout","passed")} for r in o["records"]],
                "concurrent":o["concurrent"],"concurrent_errors":o["concurrent_errors"],"final_state":o["final_state"]}
    for i,conditions in enumerate(order):
        pair={}
        for mode in conditions:
            output=a.output/f"pair-{i:02d}-{mode}"
            cmd=[sys.executable,"-B",str(HERE/"run_mvs_temporal.py"),str(a.package.resolve()),str(output.resolve())]+(["--temporal"] if mode=="on" else [])
            proc=subprocess.run(cmd,text=True,capture_output=True,timeout=30)
            (output/"Process.log").write_text(proc.stdout+proc.stderr)
            if proc.returncode:raise RuntimeError(f"{output} failed")
            obs=json.loads((output/"Observations.json").read_text())
            pair[mode]={"duration_ns":obs["duration_ns"],"checks":obs["checks"],"passed":obs["passed"],"semantic":normalized(obs)}
            if mode=="on":
                raw=(output/"Witness-Raw.jsonl").read_bytes()
                start=time.monotonic_ns();data=compile_temporal(raw);compile_ns=time.monotonic_ns()-start
                binary=output/"Temporal.nst";binary.write_bytes(data)
                start=time.monotonic_ns();native=subprocess.run([str(a.inspector.resolve()),str(binary)],capture_output=True,text=True,timeout=15);inspect_ns=time.monotonic_ns()-start
                (output/"Native-Inspection.txt").write_text(native.stdout+native.stderr)
                if native.returncode:raise RuntimeError("native temporal validation failed")
                ns=next(l for l in native.stdout.splitlines() if l.startswith("parent_links="))
                counts={k:int(v) for k,v in (t.split("=") for t in ns.split())}
                pair[mode].update(raw_bytes=len(raw),binary_bytes=len(data),events=len(raw.splitlines()),compile_ns=compile_ns,inspect_ns=inspect_ns,**counts)
        pair["semantic_parity"]=pair["off"]["semantic"]==pair["on"]["semantic"]
        pairs.append(pair)
    (a.output/"Pairs.json").write_text(json.dumps(pairs,indent=2))
    median=lambda key,mode="on":statistics.median(p[mode][key] for p in pairs)
    summary={"pairs":len(pairs),"behavioral_parity_pairs":sum(p["semantic_parity"] for p in pairs),
             "off_checks":sum(p["off"]["passed"] for p in pairs),"on_checks":sum(p["on"]["passed"] for p in pairs),
             "median_off_ns":median("duration_ns","off"),"median_on_ns":median("duration_ns"),
             "median_paired_delta_ns":statistics.median(p["on"]["duration_ns"]-p["off"]["duration_ns"] for p in pairs),
             "median_paired_overhead_pct":statistics.median((p["on"]["duration_ns"]/p["off"]["duration_ns"]-1)*100 for p in pairs),
             "median_events":median("events"),"median_raw_bytes":median("raw_bytes"),"median_binary_bytes":median("binary_bytes"),
             "median_compile_ns":median("compile_ns"),"median_inspect_ns":median("inspect_ns"),
             "runs_with_cross_flow_overlap":sum(p["on"]["cross_flow_overlap_pairs"]>0 for p in pairs),
             "runs_with_same_type_overlap":sum(p["on"]["same_type_pairs"]>0 for p in pairs),
             "same_type_overlap_pairs":sum(p["on"]["same_type_pairs"] for p in pairs),
             "same_resource_same_type_overlap_pairs":sum(p["on"]["same_resource_same_type_pairs"] for p in pairs)}
    (a.output/"Summary.json").write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
    assert summary["behavioral_parity_pairs"]==len(pairs)
if __name__=="__main__":main()
