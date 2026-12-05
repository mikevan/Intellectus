"""Matched MVS application-layer comparison reusing existing Intellectus knowledge."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
from run_s1_comparison import BASE, SETTINGS, infer, save

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('run',type=Path);a=p.parse_args()
    names=['Acquired-Flows.json','Acquired-Capabilities.json','Discovery-Observations.json','Prediction-Cases.json']
    paths={n:a.inputs/n for n in names}
    data={n:paths[n].read_text() for n in names}
    freeze=json.loads((a.inputs.parent/'Freeze.json').read_text())
    for path in paths.values():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=freeze['sha256'][str(path.resolve())]:raise RuntimeError('Frozen input changed: '+str(path))
    health=json.load(urllib.request.urlopen(BASE+'/health',timeout=5))
    if health.get('scheduler',{}).get('active'):raise RuntimeError('Colibri busy')
    if health.get('context_tokens')!=32768:raise RuntimeError('Expected existing 32768 context; do not increase it')
    a.run.mkdir(parents=True,exist_ok=False)
    save(a.run/'Freeze.json',{'settings':SETTINGS,'health':health,'input_sha256':{n:hashlib.sha256(paths[n].read_bytes()).hexdigest() for n in names}})
    knowledge='ACQUIRED FLOWS AND RELATIONSHIPS:\n'+data[names[0]]+'\nACQUIRED CAPABILITIES:\n'+data[names[1]]
    # Give both inference conditions the exact same historic observed evidence.
    knowledge+='\nSCOPED HISTORICAL OBSERVATIONS:\n'+data[names[2]]
    dynamics=infer(a.run,'01-Dynamical-Extension',"""Use only the retained acquired MVS knowledge and scoped historical observations below. Propose a discrete state-transition model at application boundaries, as structured JSON. Identify working-file state, retained revisions, history and state dependencies, ordering, transitions, invariants, rejection and unchanged-state conditions. Distinguish verified observations from hypotheses. Do not assume unknown behavior or add source code. No tools. Do not claim arbitrary concurrent behavior. Do not see prediction cases.\n"""+knowledge)
    task="""Predict each supplied case from its initial state. A command is one MVS operation. An edit is an external input that sets file.txt to the specified value (null means absent); apply it to working state but do not emit a prediction for edits. For each command return exact step index, exit code (integer), recorded_revision (integer or null) and working_value (string or null). For genuinely unknown values use the string UNKNOWN, not null. Output only JSON object {"cases":[{"id":"...","predictions":[{"step":0,"exit":0,"recorded_revision":0,"working_value":null}]}]}. Do not infer success without evidence. No source or tools.\n"""
    # Same shared projection, questions, model settings and output limit; B alone gets extension.
    infer(a.run,'02-A-Ontology-Only',task+knowledge+'\nCASES:\n'+data[names[3]])
    infer(a.run,'03-B-Ontology-And-Dynamics',task+knowledge+'\nDYNAMICAL EXTENSION:\n'+dynamics+'\nCASES:\n'+data[names[3]])
    print('MVS comparison complete; independent assessment pending.',flush=True)
if __name__=='__main__':main()
