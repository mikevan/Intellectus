"""Application-layer matched comparison. Records inference, never scores responses."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE='http://127.0.0.1:8000'
MODEL='intellectus-qwen36'
SETTINGS={'model':MODEL,'temperature':0,'enable_thinking':False,'max_tokens':4096,
          'stream':True,'stream_options':{'include_usage':True}}

def save(path,obj):
    with path.open('x') as f: json.dump(obj,f,indent=2)

def infer(run,name,prompt):
    target=run/name;target.mkdir()
    body=dict(SETTINGS,messages=[{'role':'user','content':prompt}])
    save(target/'Request.json',body)
    req=urllib.request.Request(BASE+'/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    start=time.monotonic();chunks=[];usage=None;finish=None;done=False;error=None
    print(name+' started',flush=True)
    try:
        with (target/'Raw.sse').open('xb') as raw, urllib.request.urlopen(req,timeout=3600) as response:
            for line in response:
                raw.write(line);raw.flush()
                if not line.startswith(b'data:'):continue
                message=line[5:].strip()
                if message==b'[DONE]':done=True;break
                if not message:continue
                event=json.loads(message);usage=event.get('usage') or usage
                for choice in event.get('choices',[]):
                    chunks.append(choice.get('delta',{}).get('content') or '')
                    finish=choice.get('finish_reason') or finish
    except Exception as e:error=repr(e)
    result=''.join(chunks)
    (target/'Response.txt').write_text(result)
    save(target/'Operational-Results.json',{'seconds':time.monotonic()-start,'usage':usage,'finish_reason':finish,'stream_completed':done,'error':error})
    if error or not done or finish!='stop' or not result:raise RuntimeError(name+' incomplete; no repair')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs',type=Path,help='acquisition directory only')
    p.add_argument('run',type=Path)
    a=p.parse_args()
    observation=a.inputs/'Discovery.json';cases=a.inputs/'Prediction-Cases.json'
    discovery=observation.read_text();questions=cases.read_text()
    health=json.load(urllib.request.urlopen(BASE+'/health',timeout=5))
    if health.get('scheduler',{}).get('active'):raise RuntimeError('Colibri busy')
    a.run.mkdir(parents=True,exist_ok=False)
    save(a.run/'Freeze.json',{'settings':SETTINGS,'health':health,'input_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (observation,cases)}})
    ontology=infer(a.run,'01-Temporal-Ontology',"""Acquire semantic knowledge only from the supplied observed application events. Represent individual flows, state changes, constraints, primitive hypotheses and temporal relationships in the existing NSH1 hierarchy exchange: JSON object with nodes and links arrays. Nodes have id, level (Evidence, Primitive, Flow, Relationship, Capability, Mission), qualification (Hypothesized only), description, scope, optional relation (None, Enables, Requires, Modifies, Prevents, Observes, Restores, Verifies, Unclassified). Links have lower, higher, kind (Composition, EvidenceFor, EvidenceAgainst, RelationSource, RelationTarget). Composition ascends levels; relationship nodes require distinct source and target Flow endpoints; mission must have incoming composition. Cite relevant observed sequence numbers in descriptions, do not promote hypotheses to verified facts, and report unknown conditions. No source or external assumptions. Return JSON only. OBSERVATIONS:\n"""+discovery)
    # Preserve original model exchange; existing native validation is structural, not semantic scoring.
    graph=a.run/'01-Temporal-Ontology'/'Response.txt'
    binary=a.run/'01-Temporal-Ontology'/'Ontology.nsh'
    compiler=ROOT/'Understanding/research/native-semantic/compile_hierarchy.py'
    inspector=ROOT/'.intellectus-local/NSR/build/hierarchy-inspect'
    for name,args in [('Compile',[sys.executable,'-B',compiler,graph,binary]),('Validate',[inspector,binary])]:
        completed=subprocess.run([str(x) for x in args],capture_output=True,text=True)
        (a.run/'01-Temporal-Ontology'/(name+'.log')).write_text(completed.stdout+completed.stderr)
        if completed.returncode:raise RuntimeError(name+' failed; original response retained')
    dynamic=infer(a.run,'02-Dynamical-Extension',"""Using exactly the same acquired ontology and discovery observations, propose an application-layer discrete dynamical representation of interacting flows. Identify state variables, bounds, event ordering, transition functions and shared-resource interactions. Separate observed facts, hypotheses and unresolved conditions. Do not access source or infer missing evidence. Never claim fluid equations apply literally. Return a concise structured JSON object, without code. ONTOLOGY:\n"""+ontology+'\nOBSERVATIONS:\n'+discovery)
    common="""Predict each held-out sequence using only the supplied knowledge, initial state, capacities and operations. Return JSON with cases array containing each exact case id and ordered predictions for each operation: completed quantity, outcome, resulting raw, finished, received and delivered counts. Mark an undetermined value null, with explanation. Do not claim verification or use tools.\nONTOLOGY:\n"""+ontology
    infer(a.run,'03-A-Ontology-Only',common+'\nCASES:\n'+questions)
    infer(a.run,'04-B-Ontology-And-Dynamics',common+'\nAPPLICATION DYNAMICS:\n'+dynamic+'\nCASES:\n'+questions)
    print('All responses recorded; independent assessment pending.',flush=True)

if __name__=='__main__':main()
