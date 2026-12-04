"""Frozen benign MVS lifecycle and read-only overlapping flows.
--temporal enables Witness; default is the same workload without recording.
"""
import argparse,contextlib,io,json,os,sys,threading,time
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("package",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("--temporal",action="store_true")
    ap.add_argument("--profile-internal",action="store_true")
    args=ap.parse_args()
    if args.profile_internal and not args.temporal:ap.error("--profile-internal requires --temporal")
    package=args.package.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    work=out/"work";work.mkdir()
    os.environ["MVS_HOME"]=str(out/"private-mvs-home")
    sys.path.insert(0,str(package))
    from mvs import core,cli
    from mvs.errors import MVSError
    os.chdir(work)
    recorder=None
    if args.temporal:
        hooks=Path(__file__).resolve().parents[3]/"Witness/hooks"
        sys.path.insert(0,str(hooks))
        from witness_temporal import TemporalRecorder
        recorder=TemporalRecorder(out/"Witness-Raw.jsonl")
        for name,label in (() if args.profile_internal else (("load_manifest","read-recorded-revision"),("_state_at","resolve-recorded-state"),
                           ("_head","read-latest-revision"),("status","observe-working-state"))):
            f=getattr(core,name);setattr(core,name,recorder.wrap(f,label,resource="repository-A"))
    def snapshot():
        h=work/".mvs/HEAD";f=work/"file.txt"
        return {"recorded_revision":int(h.read_text().strip()) if h.exists() else None,
                "working_value":f.read_text().strip() if f.exists() else None}
    def span(label,project=True):
        # Measured application boundary, not an assertion that every internal action is captured.
        definition="restore" if label=="restore-reject" else label
        return recorder.span("flow:"+definition,flow_definition=definition,resource="repository-A",
                             snapshot=snapshot if project else None) if recorder else contextlib.nullcontext()
    records=[]
    def invoke(label,argv,expected,fragment):
        stdout=io.StringIO();stderr=io.StringIO();before=snapshot()
        with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
            try:
                with span(label):code=cli._run(cli.parser().parse_args(argv))
            except MVSError as e:code=1;stderr.write(str(e))
        observed=stdout.getvalue();observed_error=stderr.getvalue()
        normalized=observed.replace(str(work),"<WORK>")
        # List contains real timestamps, irrelevant to behavioral equivalence.
        if label=="list":normalized="\n".join("\t".join([x.split("\t")[0],x.split("\t")[-1]]) for x in normalized.splitlines())+"\n"
        records.append({"flow":label,"args":argv,"before":before,"after":snapshot(),"exit":code,
                         "stdout":observed,"stderr":observed_error,"normalized_stdout":normalized,
                         "passed":code==expected and fragment in observed+observed_error})
    profile=recorder.profile_package(package/"mvs",resource="repository-A") if args.profile_internal else contextlib.nullcontext()
    profile.__enter__()
    start=time.monotonic_ns()
    invoke("init",["init"],0,"Initialized")
    f=work/"file.txt";f.write_text("first\n")
    invoke("checkpoint",["create","checkpoint","first"],0,"r1")
    f.write_text("second\n")
    invoke("status",["status"],0,"M file.txt")
    invoke("checkpoint",["create","checkpoint","second"],0,"r2")
    invoke("list",["list"],0,"r2")
    invoke("diff",["diff","r1","r2"],0,"M file.txt")
    invoke("verify",["verify","r2"],0,"verified")
    f.write_text("unsaved\n")
    invoke("restore-reject",["restore","r1"],1,"Working tree has changes")
    f.write_text("second\n")
    invoke("restore",["restore","r1"],0,"Restored r1")
    invoke("status",["status"],0,"M file.txt")
    # Concurrent read-only calls on the same disposable repository. The barrier
    # belongs to the workload before entry, not inside observed application methods.
    barrier=threading.Barrier(3);results={};errors=[];lock=threading.Lock()
    def task(name,label,function,projection):
        try:
            barrier.wait(timeout=5)
            with span(label,project=False):value=function(work)
            with lock:results[name]=projection(value)
        except BaseException as e:
            with lock:errors.append(repr(e))
    threads=[threading.Thread(target=task,args=("list-1","list",core.list_checkpoints,lambda x:[v.revision for v in x])),
             threading.Thread(target=task,args=("list-2","list",core.list_checkpoints,lambda x:[v.revision for v in x])),
             threading.Thread(target=task,args=("status-1","status",core.status,lambda x:list(x)))]
    for t in threads:t.start()
    for t in threads:t.join()
    duration=time.monotonic_ns()-start
    profile.__exit__(None,None,None)
    if recorder:recorder.close()
    parallel_ok=not errors and results.get("list-1")==results.get("list-2")==[1,2] and results.get("status-1")==[[],["file.txt"],[]]
    summary={"temporal_enabled":args.temporal,"internal_profile_enabled":args.profile_internal,"duration_ns":duration,"records":records,
             "concurrent":results,"concurrent_errors":errors,"final_state":snapshot(),
             "checks":len(records)+1,"passed":sum(x["passed"] for x in records)+int(parallel_ok),
             "recorder_errors":recorder.errors if recorder else 0}
    (out/"Observations.json").write_text(json.dumps(summary,indent=2))
    # Remain in disposable run folder; no original repository files modified.
    print(json.dumps({k:v for k,v in summary.items() if k not in ("records","concurrent")}))
    return 0 if summary["passed"]==summary["checks"] and summary["recorder_errors"]==0 else 1
if __name__=="__main__":raise SystemExit(main())
