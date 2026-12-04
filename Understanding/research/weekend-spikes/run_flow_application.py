"""Application adapter: use unchanged Witness and native temporal graph APIs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from dataclasses import asdict
from flow_experience import Facility, observe

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'Witness/hooks'))
from witness_temporal import TemporalRecorder

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--inspector', type=Path, default=ROOT/'.intellectus-local/NSR/build/temporal-inspect')
    a = p.parse_args()
    run = a.output.resolve()
    run.mkdir(parents=True, exist_ok=False)
    def save(name, content):
        (run/name).write_text(json.dumps(content, indent=2)+'\n')
    def invoke(name, args, expected=0):
        result = subprocess.run([str(arg) for arg in args],capture_output=True,text=True)
        (run/(name+'.log')).write_text(result.stdout+result.stderr)
        if result.returncode != expected:
            raise RuntimeError(f'{name} exited {result.returncode}, expected {expected}')
        return result.stdout
    baseline = observe()
    save('Uninstrumented.json', baseline)
    facility = Facility()
    with TemporalRecorder(run/'Witness-Raw.jsonl') as recorder:
        for e in baseline['events']:
            with recorder.span('facility.'+e['flow'], flow_definition=e['flow'],
                               resource='facility',snapshot=lambda: asdict(facility.state)):
                facility.execute(e['flow'],e['requested'],e['tick'])
        if recorder.errors: raise RuntimeError('Witness coverage errors')
    if baseline['events'] != facility.events:
        raise RuntimeError('Instrumentation changed behavior')
    save('Instrumented.json', {'capacities':baseline['capacities'],'events':facility.events})
    compiler = ROOT/'Understanding/research/native-semantic/compile_temporal.py'
    invoke('Compile',[sys.executable,'-B',compiler,run/'Witness-Raw.jsonl',run/'Temporal.nst'])
    claims=[]
    for i,e in enumerate(baseline['events']):
        claims.extend([f"FLOW\t{i}\t{e['flow']}", f"OUTCOME\t{i}\treturn"])
        for side in ('before','after'):
            payload=json.dumps(e[side],sort_keys=True,separators=(',',':'))
            claims.append(f'STATE\t{i}\t{side}\t{payload}')
        if i: claims.append(f'BEFORE\t{i-1}\t{i}')
    positive=run/'Observed-Claims.tsv'
    positive.write_text('\n'.join(claims)+'\n')
    out=invoke('Native-Verification',[a.inspector.resolve(),run/'Temporal.nst',positive])
    expected=f'verified_claims={len(claims)} total_claims={len(claims)}'
    if expected not in out: raise RuntimeError('Native claim counts differ')
    bad=claims.copy()
    bad[3]='STATE\t0\tafter\t{"raw":999}'
    negative=run/'Negative-Control.tsv'
    negative.write_text('\n'.join(bad)+'\n')
    invoke('Negative-Control',[a.inspector.resolve(),run/'Temporal.nst',negative],2)
    files=[HERE/'flow_experience.py',Path(__file__),ROOT/'Witness/hooks/witness_temporal.py',compiler,a.inspector.resolve()]
    save('Summary.json',{'status':'engineering pass','scope':'observed trace parity and native evidence verification only',
                          'observed_flows':3,'instances':len(facility.events),'claim_checks':len(claims),
                          'negative_control_rejected':True,'semantic_qualification':'pending',
                          'component_hashes':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}})
    print(expected)
    print(f'Engineering pass: {run}')

if __name__=='__main__': main()
