"""Continue S1 after the exact observed qualification-enum formatting failure."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import urllib.request
from run_s1_comparison import BASE, ROOT, SETTINGS, infer, save

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def prepare(inputs, original, continuation):
    graph=original/'01-Temporal-Ontology'/'Response.txt'
    original_freeze=json.loads((original/'Freeze.json').read_text())
    for name in ('Discovery.json','Prediction-Cases.json'):
        if digest(inputs/name)!=original_freeze['input_sha256'][name]:
            raise RuntimeError('Frozen input changed: '+name)
    d=json.loads(graph.read_text())
    if not d.get('nodes') or any(n.get('qualification')!='Hypothesized only' for n in d['nodes']):
        raise RuntimeError('Not the exact observed enum failure; refusing adapter')
    continuation.mkdir(parents=True,exist_ok=False)
    count=len(d['nodes'])
    for n in d['nodes']:n['qualification']='Hypothesized'
    adapted=continuation/'Adapted-Ontology.json'
    save(adapted,d)
    save(continuation/'Continuation-Provenance.json',{
        'original':str(original.resolve()),'inputs':str(inputs.resolve()),
        'original_response_sha256':digest(graph),'adapted_response_sha256':digest(adapted),
        'original_freeze_sha256':digest(original/'Freeze.json'),
        'adapter':'Exact enum string Hypothesized only -> Hypothesized; no claims, links, descriptions or scopes changed.',
        'changed_fields':count,'status':'format-only continuation; independent semantic qualification pending',
        'settings':original_freeze['settings']})
    binary=continuation/'Ontology.nsh'
    for name,args in [('Compile',[sys.executable,'-B',ROOT/'Understanding/research/native-semantic/compile_hierarchy.py',adapted,binary]),
                      ('Validate',[ROOT/'.intellectus-local/NSR/build/hierarchy-inspect',binary])]:
        result=subprocess.run([str(x) for x in args],capture_output=True,text=True)
        (continuation/(name+'.log')).write_text(result.stdout+result.stderr)
        if result.returncode:raise RuntimeError(name+' failed; continuation retained')
    print(f'Format-only adaptation and native structural validation passed: {continuation}')

def run(continuation):
    p=json.loads((continuation/'Continuation-Provenance.json').read_text())
    inputs=Path(p['inputs']); original=Path(p['original']); adapted=continuation/'Adapted-Ontology.json'
    if digest(adapted)!=p['adapted_response_sha256'] or digest(original/'01-Temporal-Ontology'/'Response.txt')!=p['original_response_sha256'] or digest(original/'Freeze.json')!=p['original_freeze_sha256']:
        raise RuntimeError('Provenance changed')
    f=json.loads((original/'Freeze.json').read_text())
    if p['settings']!=SETTINGS or any(digest(inputs/n)!=h for n,h in f['input_sha256'].items()):
        raise RuntimeError('Frozen inputs or settings changed')
    health=json.load(urllib.request.urlopen(BASE+'/health',timeout=5))
    if health.get('scheduler',{}).get('active'):raise RuntimeError('Colibri busy')
    if health.get('context_tokens')!=f['health'].get('context_tokens') or health.get('arch')!=f['health'].get('arch'):
        raise RuntimeError('Runtime configuration differs')
    save(continuation/'Continuation-Health.json',health)
    ontology=adapted.read_text(); discovery=(inputs/'Discovery.json').read_text();questions=(inputs/'Prediction-Cases.json').read_text()
    dynamic=infer(continuation,'02-Dynamical-Extension',"""Using exactly the same acquired ontology and discovery observations, propose an application-layer discrete dynamical representation of interacting flows. Identify state variables, bounds, event ordering, transition functions and shared-resource interactions. Separate observed facts, hypotheses and unresolved conditions. Do not access source or infer missing evidence. Never claim fluid equations apply literally. Return a concise structured JSON object, without code. ONTOLOGY:\n"""+ontology+'\nOBSERVATIONS:\n'+discovery)
    common="""Predict each held-out sequence using only the supplied knowledge, initial state, capacities and operations. Return JSON with cases array containing each exact case id and ordered predictions for each operation: completed quantity, outcome, resulting raw, finished, received and delivered counts. Mark an undetermined value null, with explanation. Do not claim verification or use tools.\nONTOLOGY:\n"""+ontology
    infer(continuation,'03-A-Ontology-Only',common+'\nCASES:\n'+questions)
    infer(continuation,'04-B-Ontology-And-Dynamics',common+'\nAPPLICATION DYNAMICS:\n'+dynamic+'\nCASES:\n'+questions)
    print('Continuation responses recorded; independent assessment pending.',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('prepare');a.add_argument('inputs',type=Path);a.add_argument('original',type=Path);a.add_argument('continuation',type=Path)
    b=sub.add_parser('run');b.add_argument('continuation',type=Path)
    args=parser.parse_args()
    if args.mode=='prepare':prepare(args.inputs,args.original,args.continuation)
    else:run(args.continuation)
