"""4.4. Create references before predictions. Only queries enter Karaf."""
from pathlib import Path
from hashlib import sha256
from random import Random
import json, os, subprocess, sys, shutil
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
V = ROOT/'Understanding/validation'
sys.path.insert(0,str(V/'interventions'))
from reference import OPTIONS, VARIANTS, allocation, check, digest, read, seal, write, validate_variant
from intake import lock


def prepare_cases(family):
    """Scenario design is fixed by family, never by running the predictor."""
    label=family['stratum']
    parents=family['parents']
    leaves=[i for i in range(1,len(parents)+1) if i not in parents]
    Random(family['variant_seed']).shuffle(leaves)
    plans={}
    for i,name in enumerate(VARIANTS):
        slots={'beneficial':3,'harmful':1,'uncertain':[1,3,3,1][i],'conflict':1}[label]
        base={'beneficial':1,'harmful':3,'uncertain':2,'conflict':1}[label]
        a=leaves[i%len(leaves)] if label=='conflict' else 0
        b=leaves[-1]
        delay=leaves[0] if i==3 else (1 if i==2 and label=='conflict' else 0)
        plans[name]=dict(version='tree/1',parents=parents,delays=family['delays'],
                         duration=[5,4,5,5][i] if label=='conflict' else [2,4,3,3][i],
                         plans=dict(action=dict(capacity=slots,defer=a or delay),
                                    alternative=dict(capacity=base,defer=b),
                                    inaction=dict(capacity=base,defer=delay)))
    return plans


def expected(query):
    """Forward pass and earliest-free processor calendar, independent of the Java event queue."""
    limits={'link':32}
    options={}
    for name,plan in query['plans'].items():
        limits[name]=plan['capacity']
        ready=[0]
        ledger=[]
        for node,(parent,delay) in enumerate(zip(query['parents'],query['delays'],strict=True),1):
            start=ready[parent]+6*(node==plan['defer'])
            ready.append(start+delay)
            ledger.append(dict(resource='link',start=start,end=ready[node],units=1,arrival=None))
        pool=[0]*plan['capacity']
        parties={}
        leaves=sorted((tick,'p'+str(j)) for j,tick in enumerate(ready) if j not in query['parents'])
        for tick,party in leaves:
            index=pool.index(min(pool))
            start=max(tick,pool[index])
            end=start+query['duration']
            pool[index]=end
            arrival=end if end<=16 else None
            ledger.append(dict(resource=name,start=start,end=end,units=1,arrival=party if arrival else None))
            reason=f"Ready at {tick}, processor from {start} to {end}, due 10, observation ends 16"
            parties[party]=dict(arrival=arrival,served=end<=10,reason=reason)
        options[name]=dict(intervention=json.dumps(plan,sort_keys=True),ledger=ledger,outcomes=parties)
    row=dict(context=digest(query),response=f"Processing takes {query['duration']} ticks",
             deadlines=dict.fromkeys(parties,10),limits=limits,options=options)
    validate_variant(row)
    return row


def code():
    sources=[*ROOT.glob('src/IntellectusRuntime/java/**/*.java'),V/'limits.json',V/'public.json',
             V/'interventions/reference.py',V/'interventions/intake.py',ROOT/'IntellectusRuntime/Build-KarafBundles.ps1']
    sources.extend(Path(__file__).with_name(f) for f in
                   ['karaf.py','validation44.py','score44.py','TreeReplay.java','dependencies.py'])
    return {f.relative_to(ROOT).as_posix():sha256(f.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
            for f in sources}


def freeze(dest,roster=None):
    dest.mkdir(parents=True,exist_ok=False)
    public=read(V/'public.json')
    blind=allocation(public)
    if roster:
        catalog=read(roster/'families.json')
        check(digest(catalog)==public['roster'],'roster')
    else:
        catalog={f'demo-{i}':dict(r,variant_seed=str(i),partition='development',
                 stratum=['beneficial','harmful','uncertain','conflict'][i%4])
                 for i,r in enumerate(read(V/'development.json')[:24])}
    refs=[]
    queries=[]
    for key,family in sorted(catalog.items()):
        if roster and family['partition']=='development':
            continue
        if roster:
            check(digest([key,family]) in public['partitions'][family['stratum']][family['partition']],'partition')
        requests=prepare_cases(family)
        record=dict(id=key,family=family,author='Codex',checker='3.4 automated ledger validator only',
                    policy='tree/1 deadline 10 horizon 16',provenance='1.3-v2 / 4.4 project-authored',
                    variants={k:expected(q) for k,q in requests.items()})
        refs.append(record)
        queries.extend(requests.values())
    receipt=dict(private=bool(roster),code=code(),references=digest(refs),queries=digest(queries),
                 seed=read(V/'limits.json')['seed'],count=len(queries),independent=False)
    if roster:
        receipt['sealed_utc']=datetime.now(timezone.utc).isoformat()
        receipt['runtime']='JDK 17.0.20.1, Karaf 4.4.13, deterministic CPU, no LLM or sampling'
        receipt['salt']=os.urandom(32).hex()
        receipt['commitment']=lock([r for r in refs if r['family']['partition']=='blind'],blind,receipt['salt'])
    write(dest/'references.json',refs)
    write(dest/'queries.json',queries)
    write(dest/'receipt.json',receipt)
    print('Receipt SHA-256',sha256((dest/'receipt.json').read_bytes()).hexdigest(),flush=True)
    print('3.4 commitment',receipt.get('commitment','development only'))


def inputs(dest,work):
    receipt=read(dest/'receipt.json')
    if receipt['private']:
        check(sha256((dest/'receipt.json').read_bytes()).hexdigest()==os.environ.get('INTELLECTUS_RECEIPT'),
              'supply pre-run receipt SHA-256')
        write(dest/'prediction-start.json',dict(utc=datetime.now(timezone.utc).isoformat()))
    queries=read(dest/'queries.json')
    check(receipt['code']==code() and digest(queries)==receipt['queries'],'frozen inputs')
    data=''.join(json.dumps(q,sort_keys=True)+'\n' for q in queries).encode()
    (work/'trees.in').write_bytes(data)
    write(dest/'started.json',dict(receipt=digest(receipt),input=sha256(data).hexdigest()))


def collect(dest,work):
    from dependencies import prepare
    cp=os.pathsep.join(map(str,[work,prepare()[0],work/'bundles/api',work/'bundles/semantic']))
    subprocess.run(['javac','-cp',cp,'-d',work,Path(__file__).with_name('TreeReplay.java')],check=True)
    subprocess.run(['java','-cp',cp,'TreeReplay',work],check=True)
    for name in ('trees.in','trees.out','trees.direct','console.log','qualification.gogo'):
        shutil.copyfile(work/name,dest/name)
    if read(dest/'receipt.json')['private']:
        write(dest/'prediction-end.json',dict(utc=datetime.now(timezone.utc).isoformat()))
    check((work/'trees.direct').read_bytes()==(work/'trees.out').read_bytes(),'runtime parity')


if __name__=='__main__':
    freeze(*map(Path,sys.argv[1:]))
