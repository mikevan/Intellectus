"""Compare a compiled acquired subflow with the frozen MVS reference.
Uses only temporary synthetic revision counters; no repository security or real files.
"""
import argparse,hashlib,json,os,subprocess,sys,tempfile,time
from pathlib import Path
from compile_graph import compile_graph,unique_pairs

def main():
    p=argparse.ArgumentParser()
    p.add_argument("package",type=Path)
    p.add_argument("exchange",type=Path)
    p.add_argument("executable",type=Path)
    p.add_argument("result",type=Path)
    a=p.parse_args()
    a.result.mkdir(parents=True,exist_ok=False)
    # Run reference in a distinct process so the engine never imports the application.
    cases=[]
    for head in (0,1,2,5,10):
        for count in (0,1,2,3):
            values=[(0,0)] if count==0 else [(i,j) for i in (0,1,2,5,11) for j in ((0,) if count==1 else (0,1,5,11))]
            for first,second in values:cases.append((head,count,first,second))
    (a.result/"Cases.json").write_text(json.dumps(cases,indent=2))
    graph=compile_graph(json.loads(a.exchange.read_text(),object_pairs_hook=unique_pairs))
    (a.result/"Acquired.nsr").write_bytes(graph)
    ref='''import json,sys,tempfile
from pathlib import Path
from mvs.core import _resolve_pair
from mvs.errors import MVSError
cases=json.load(sys.stdin)
results=[]
with tempfile.TemporaryDirectory() as d:
 root=Path(d); (root/".mvs").mkdir()
 for head,count,first,second in cases:
  (root/".mvs/HEAD").write_text(str(head)+"\\n")
  args=[first,second]+[0]*max(0,count-2)
  try:
   older,newer=_resolve_pair(root,args[:count]); results.append([True,1,older,newer])
  except MVSError:results.append([False,0,0,0])
print(json.dumps(results))'''
    env=dict(os.environ,PYTHONPATH=str(a.package.resolve()),PYTHONDONTWRITEBYTECODE="1")
    refproc=subprocess.run([sys.executable,"-B","-c",ref],input=json.dumps(cases),env=env,text=True,capture_output=True,timeout=60,check=True)
    expected=json.loads(refproc.stdout)
    data="".join(f"BASE older 0 newer 0\nresolve_pair head {h} count {c} first {f} second {s}\n" for h,c,f,s in cases)
    (a.result/"Native-Inputs.txt").write_text(data)
    start=time.monotonic()
    proc=subprocess.run([str(a.executable.resolve()),str((a.result/"Acquired.nsr").resolve())],input=data,text=True,capture_output=True,timeout=60)
    elapsed=time.monotonic()-start
    (a.result/"Native-Output.txt").write_text(proc.stdout)
    (a.result/"Native-Errors.txt").write_text(proc.stderr)
    actual=[]
    for line in proc.stdout.splitlines():
        parts=line.split(); state={parts[i]:int(parts[i+1]) for i in range(2,len(parts),2)}
        actual.append([parts[0]=="accept",int(parts[1]),state.get("older"),state.get("newer")])
    failures=[i for i in range(max(len(expected),len(actual))) if i>=len(actual) or i>=len(expected) or actual[i]!=expected[i]]
    result={"scope":"revision pair subflow, not full MVS","checks":len(expected),
            "passed":len(expected)-sum(i<len(expected) for i in failures),
            "exit_code":proc.returncode,"failures":failures,"expected":expected,"actual":actual,
            "seconds":elapsed,"binary_bytes":len(graph),
            "exchange_sha256":hashlib.sha256(a.exchange.read_bytes()).hexdigest(),
            "package_core_sha256":hashlib.sha256((a.package/"mvs/core.py").read_bytes()).hexdigest()}
    (a.result/"Results.json").write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k not in ("expected","actual","failures")},indent=2))
    return 1 if failures or proc.returncode else 0
if __name__=="__main__":raise SystemExit(main())
