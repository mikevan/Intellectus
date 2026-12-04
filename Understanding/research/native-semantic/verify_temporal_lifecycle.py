"""Freeze explicit native claims from independent off-mode observations and verify on-mode."""
import argparse,json,subprocess
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument("benchmark",type=Path)
    p.add_argument("inspector",type=Path)
    p.add_argument("--legacy-reject-definition",action="store_true",help="Reproduce the first pilot's distinct rejected-workload label")
    a=p.parse_args()
    off=json.loads((a.benchmark/"pair-00-off/Observations.json").read_text())
    binary=a.benchmark/"pair-00-on/Temporal.nst"
    claims=[]
    for i,rec in enumerate(off["records"]):
        label=rec["flow"]
        if label=="restore-reject" and not a.legacy_reject_definition:label="restore"
        claims.append(f"FLOW\t{i}\t{label}")
        claims.append(f"OUTCOME\t{i}\t"+("throw" if rec["exit"] else "return"))
        for side in ("before","after"):
            claims.append(f"STATE\t{i}\t{side}\t"+json.dumps(rec[side],sort_keys=True,separators=(",",":")))
        if i:claims.append(f"BEFORE\t{i-1}\t{i}")
    def check(name,lines,expected):
        path=a.benchmark/(name+"-Claims.tsv");path.write_text("\n".join(lines)+"\n")
        proc=subprocess.run([str(a.inspector.resolve()),str(binary),str(path)],capture_output=True,text=True)
        (a.benchmark/(name+"-Output.txt")).write_text(proc.stdout+proc.stderr)
        assert proc.returncode==expected,proc.stderr
        return next(x for x in proc.stdout.splitlines() if x.startswith("verified_claims="))
    # Separate fresh filenames preserve the original pilot verification files.
    positive=check("Lifecycle-Verified",claims,0)
    negative=claims.copy()
    j=next(i for i,x in enumerate(negative) if x.startswith("STATE\t8\tafter\t"))
    negative[j]='STATE\t8\tafter\t{"recorded_revision":1,"working_value":"first"}'
    mutant=check("Lifecycle-Negative-Control",negative,2)
    print(positive,mutant)
if __name__=="__main__":main()
