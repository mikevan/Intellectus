"""Freeze a bounded MVS application-layer comparison; never score predictions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
LOCAL=ROOT/'.intellectus-local'
ORIGINAL=LOCAL/'NSR/mvs-integrated-20261129-175155'
CONT=LOCAL/'NSR/mvs-integrated-continuation-20261129-202203'
SUBJECT=LOCAL/'TFO/TFO-1/mvs-Igk7jzEV/source'
# All mutations are confined to fresh disposable fixture repositories.
# Each tuple is either an externally supplied edit or an ordinary MVS command.
def write(v):return {'edit':v}
def cmd(*args):return {'command':list(args)}
init=cmd('init')
def checkpoint(label):return cmd('create','checkpoint',label)
base=[init,write('alpha'),checkpoint('a')]
two=base+[write('beta'),checkpoint('b')]
CASES={
 'empty-history':[init,cmd('list'),cmd('status'),cmd('verify','r1')],
 'dirty-restore':base+[write('gamma'),cmd('restore','r1'),cmd('status')],
 'repeat-restore':two+[cmd('restore','r1'),cmd('restore','r1'),cmd('status')],
 'restore-checkpoint':two+[cmd('restore','r1'),checkpoint('c'),cmd('status')],
 'reverse-comparison':two+[cmd('diff','r2','r1'),cmd('diff','r1','r2')],
 'comparison-default':base+[cmd('diff'),cmd('diff','r1'),cmd('status')],
 'checkpoint-repeat':base+[checkpoint('b'),cmd('list'),cmd('status')],
 'unknown-revision':base+[cmd('verify','r2'),cmd('restore','r2'),cmd('status')],
 'deleted-working-file':base+[write(None),cmd('status'),cmd('restore','r1')],
 'restore-latest':two+[cmd('restore','r2'),cmd('status'),cmd('verify','r1')],
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):
    with p.open('x') as f:json.dump(d,f,indent=2)
def snapshot(w):
    h=w/'.mvs/HEAD';file=w/'file.txt'
    return {'recorded_revision':int(h.read_text().strip()) if h.exists() else None,
            'working_value':file.read_text().rstrip('\n') if file.exists() else None}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('run',type=Path);a=ap.parse_args()
    run=a.run.resolve();run.mkdir(parents=True,exist_ok=False)
    inputs=run/'acquisition';inputs.mkdir(); assessment=run/'assessment';assessment.mkdir(); work=run/'work';work.mkdir()
    freeze=json.loads((ORIGINAL/'Freeze.json').read_text())
    for name,h in freeze['source_hashes'].items():
        if sha(SUBJECT/name)!=h:raise RuntimeError('Frozen subject changed: '+name)
    actual_rev=subprocess.check_output(['git','-C',str(SUBJECT),'rev-parse','HEAD'],text=True).strip()
    if actual_rev!=freeze['revision']:raise RuntimeError('Subject revision changed')
    # Preserve the original acquired flow/primitive/relationship exchange and
    # composed capability artifact verbatim; no oracle, source or mission answers.
    for src,dst in [(ORIGINAL/'Conceptual-Exchange.json','Acquired-Flows.json'),
                    (CONT/'Domain-Exchange.json','Acquired-Capabilities.json'),
                    (ORIGINAL/'Verified-Lifecycle-Projection.json','Discovery-Observations.json')]:
        shutil.copy2(src,inputs/dst)
    # Same prior acquisition for both conditions; the full graph remains provenance.
    corpus=[];reference=[]
    for name,steps in CASES.items():
        repository=work/name;repository.mkdir()
        env=dict(os.environ,PYTHONPATH=str(SUBJECT/'src'),MVS_HOME=str(work/(name+'-home')),PYTHONDONTWRITEBYTECODE='1')
        records=[];corpus.append({'id':name,'initial_state':snapshot(repository),'steps':steps})
        for i,step in enumerate(steps):
            before=snapshot(repository)
            if 'edit' in step:
                file=repository/'file.txt'
                if step['edit'] is None:file.unlink(missing_ok=True)
                else:file.write_text(step['edit']+'\n')
                continue
            proc=subprocess.run([sys.executable,'-B','-m','mvs.cli',*step['command']],cwd=repository,env=env,text=True,capture_output=True,timeout=30)
            records.append({'step':i,'command':step['command'],'before':before,'exit':proc.returncode,'after':snapshot(repository),
                            'stdout':proc.stdout.replace(str(repository),'<WORK>'),'stderr':proc.stderr.replace(str(repository),'<WORK>')})
        reference.append({'id':name,'records':records})
    save(inputs/'Prediction-Cases.json',{'scope':'fresh disposable MVS repository per case; edits are external input events, not prediction targets','cases':corpus})
    save(assessment/'Reference-Execution.json',reference)
    files=[*inputs.glob('*.json'),assessment/'Reference-Execution.json',Path(__file__),HERE/'run_s1_mvs_comparison.py',
           ORIGINAL/'Freeze.json',CONT/'Final-Hierarchy.json',CONT/'Continuation-Provenance.json']
    save(run/'Freeze.json',{'status':'candidate freeze; independent protocol review pending','subject_revision':actual_rev,
         'prior_hierarchy':'373 nodes, 859 links; use acquired conceptual and domain exchanges as a fixed projection, not the full binary graph',
         'cases':len(corpus),'mvs_operations':sum(len(r['records']) for r in reference),
         'sha256':{str(p):sha(p) for p in files}})
    print('Prepared',len(corpus),'cases;',sum(len(r['records']) for r in reference),'MVS operations:',run)
if __name__=='__main__':main()
