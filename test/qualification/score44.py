"""Paired deterministic H2 study. Frozen deadline 10 and observation horizon 16."""
import csv, sys, json
from collections import defaultdict
from statistics import fmean
if __package__:
    from .validation44 import *
else:
    from validation44 import *


def baseline(q,plan):
    # Structural control knows dependencies and durations but cannot model contention.
    def path(i):
        if i==0:
            return 0
        return path(q['parents'][i-1])+q['delays'][i-1]+6*(i==plan['defer'])
    return {'p'+str(i):path(i)+q['duration'] for i in range(1,len(q['parents'])+1)
            if i not in q['parents']}


def forecast(raw):
    check(type(raw) is int and raw>0,'arrival')
    arrival=raw if raw<=16 else None
    return dict(p=int(raw<=10),arrival=arrival,interval=[arrival,arrival] if arrival else None)


def predict(dest,queries):
    lines=(dest/'trees.out').read_bytes().splitlines()
    check(lines==(dest/'trees.direct').read_bytes().splitlines(),'replay')
    predictions=[]
    for q,line in zip(queries,lines,strict=True):
        check(line.startswith(b'OK ') and len(line)<=1048576,'request failed or trace too large')
        result=json.loads(line[3:])
        check(set(result)==set(OPTIONS),'response options')
        arms={'control':{},'simulation':{}}
        for option in OPTIONS:
            control=baseline(q,q['plans'][option])
            actual=result[option]['arrivals']
            check(control.keys()==actual.keys(),'leaf roster')
            for arm,raw in [('control',control),('simulation',actual)]:
                arms[arm][option]={p:forecast(v) for p,v in raw.items()}
        predictions.append(arms)
    return predictions


def matched(dest):
    receipt=read(dest/'receipt.json')
    if receipt['private']:
        check(sha256((dest/'receipt.json').read_bytes()).hexdigest()==os.environ.get('INTELLECTUS_RECEIPT'),
              'original receipt hash')
    queries=read(dest/'queries.json')
    data=(dest/'trees.in').read_bytes()
    check(receipt['code']==code() and digest(queries)==receipt['queries'],'frozen code or queries')
    check(read(dest/'started.json')==dict(receipt=digest(receipt),input=sha256(data).hexdigest()),'receipt')
    check([json.loads(x) for x in data.splitlines()]==queries,'input order')
    predictions=predict(dest,queries)
    write(dest/'predictions.json',predictions)
    refs=read(dest/'references.json')
    check(digest(refs)==receipt['references'],'changed reference')
    if receipt['private']:
        blind=allocation(read(V/'public.json'))
        check(lock([r for r in refs if r['family']['partition']=='blind'],blind,receipt['salt'])
              ==receipt['commitment'],'changed 3.4 receipt')
    rows=[]
    keys=((r,v) for r in refs for v in VARIANTS)
    for (r,v),q,arms in zip(keys,queries,predictions,strict=True):
        ref=r['variants'][v]
        check(digest(q)==ref['context'],'variant mapping')
        for arm,answers in arms.items():
            for option,values in answers.items():
                truth=ref['options'][option]['outcomes']
                check(values.keys()==truth.keys(),'party set')
                for party,answer in values.items():
                    y=truth[party]['arrival']
                    p=answer['p']
                    event=int(truth[party]['served'])
                    rows.append(dict(family=r['id'],stratum=r['family']['stratum'],
                        split=r['family']['partition'],variant=v,option=option,party=party,arm=arm,
                        predicted=answer['arrival'],actual=y,p=p,event=event,loss=(p-event)**2,
                        severity='unserved' if y is None else 'late' if y>10 else 'timely',
                        delay=max(0,(y or 16)-10),lower_bound=y is None,
                        deadline_reversible=False if not event else None,
                        recovery=None if y is None else max(0,y-10)))
    return rows


def family_losses(rows,key):
    # Each family has four variants, three options and a fixed leaf roster.
    groups=defaultdict(list)
    for r in rows:
        groups[r['family']].append(r[key])
    return {k:fmean(v) for k,v in groups.items()}


def ratio(a,b):
    return a/b if b else None


def metrics(rows,cal):
    stats=[]
    for i in range(10):
        group=[r for r in rows if min(9,int(10*r['p']))==i]
        training=[r['event'] for r in cal if min(9,int(10*r['p']))==i]
        count=len(group)
        freq=fmean(r['event'] for r in group) if count else None
        prob=fmean(r['p'] for r in group) if count else None
        families=len(set(r['family'] for r in group))
        stats.append(dict(bin=i,count=count,families=families,sparse=families<50,observed=freq,
                          mean=prob,gap=abs(freq-prob) if count else None,
                          mapping=fmean(training) if training else None))
        for r in group:
            r['secondary']=(stats[-1]['mapping']-r['event'])**2 if training else r['loss']
    arrivals=[r for r in rows if r['actual'] is not None]
    absent=[r for r in rows if r['actual'] is None]
    errors=[abs(r['actual']-r['predicted']) for r in arrivals if r['predicted'] is not None]
    return dict(events=len(rows),brier=fmean(family_losses(rows,'loss').values()),
                calibrated_brier=fmean(family_losses(rows,'secondary').values()),bins=stats,
                calibration_error=sum((b['gap'] or 0)*b['count'] for b in stats)/len(rows),
                arrivals=len(arrivals),nonarrivals=len(absent),
                actual_families=len(set(r['family'] for r in arrivals)),
                absent_families=len(set(r['family'] for r in absent)),
                missed_arrivals=ratio(len(arrivals)-len(errors),len(arrivals)),
                invented_arrivals=ratio(sum(r['predicted'] is not None for r in absent),len(absent)),
                arrival_mae_ticks=fmean(errors) if errors else None,
                interval_coverage=ratio(errors.count(0),len(arrivals)),mean_interval_width=0,
                missed_deadlines=sum(r['p']>r['event'] for r in rows),
                false_alarms=sum(r['p']<r['event'] for r in rows))


def compare(groups,cfg):
    rng=Random(cfg['seed'])
    samples=[]
    for _ in range(cfg['bootstrap_replicates']):
        samples.append(fmean(x for g in groups.values() for x in rng.choices(g,k=len(g))))
    samples.sort()
    def percentile(p):
        pos=p*(len(samples)-1)
        i=int(pos)
        return samples[i]+(pos-i)*(samples[i+1]-samples[i])
    return dict(benefit=fmean(x for g in groups.values() for x in g),
                ci95=[percentile(.025),percentile(.975)],ci99=[percentile(.005),percentile(.995)])


def decision(result,cfg):
    m=result['simulation']
    lo,hi=result['ci99']
    margin=cfg['margins']['H2']
    limits=cfg['forecast_max']
    if any(m[k] is not None and m[k]>v for k,v in limits.items()) or hi<=margin:
        return 'fail'
    if m['interval_coverage'] is not None and m['interval_coverage']<cfg['interval_coverage_min']:
        return 'fail'
    if any(m[k] is None for k in limits) or lo==hi or lo<=margin:
        return 'inconclusive'
    if min(m['actual_families'],m['absent_families'])<cfg['minimum_subgroup_families']:
        return 'inconclusive'
    if any(result['strata'].get(s,{}).get('families')!=100 for s in cfg['strata']):
        return 'exploratory'
    return 'numeric limits met'


def score(dest):
    cfg=read(V/'limits.json')
    records=matched(dest)
    cal=[r for r in records if r['split']=='calibration']
    rows=[r for r in records if r['split']!='calibration']
    result=dict(strata={},independent=False,calibration_families=len(set(r['family'] for r in cal)))
    losses={}
    for arm in ['control','simulation']:
        group=[r for r in rows if r['arm']==arm]
        result[arm]=metrics(group,[r for r in cal if r['arm']==arm])
        losses[arm]=family_losses(group,'loss')
    strata={r['family']:r['stratum'] for r in rows}
    groups=defaultdict(list)
    for family,label in strata.items():
        groups[label].append(losses['control'][family]-losses['simulation'][family])
    for label,values in groups.items():
        result['strata'][label]=dict(families=len(values),benefit=fmean(values))
    result.update(compare(groups,cfg))
    result['thresholds']=decision(result,cfg)
    result['queries']=len(read(dest/'queries.json'))
    result['max_trace_bytes']=max(map(len,(dest/'trees.out').read_bytes().splitlines()))
    result['parity']='exact'
    result['interval_method']='point intervals for deterministic arrivals, zero width'
    result['coverage']=1.0
    if cal:
        start=read(dest/'prediction-start.json')['utc']
        end=read(dest/'prediction-end.json')['utc']
        elapsed=(datetime.fromisoformat(end)-datetime.fromisoformat(start)).total_seconds()
        result['batch_seconds']=elapsed
        check(0<=elapsed<=cfg['maximum']['seconds'],'batch budget')
    result['claim']='Project-authored deterministic comparison only. Independent verification pending.'
    with (dest/'parties.csv').open('x',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write(dest/'summary.json',result)
    print(result['thresholds'],result['benefit'],result['ci99'])


if __name__=='__main__':
    score(Path(sys.argv[1]))
