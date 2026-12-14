"""Public evaluation baseline checks. Uses development inputs and synthetic scores only."""
from pathlib import Path
import json
from random import Random
from statistics import mean, stdev, NormalDist
import re
from math import sqrt,isfinite
from allocate_1_3 import encode, hash_text, signature

def load(name):
    return json.loads(Path(name).read_bytes())

cfg = load("limits.json")

def roster(public):
    ids = []
    assert set(public["partitions"]) == set(cfg["strata"])
    for parts in public["partitions"].values():
        assert {key:len(values) for key,values in parts.items()} == cfg["per_stratum"]
        for values in parts.values():
            ids.extend(values)
    assert len(set(ids)) == len(ids) == 2000
    assert all(re.fullmatch("[0-9a-f]{64}", key) for key in ids)
    assert hash_text(encode(public)) == cfg["public_sha256"]
    return len(ids)

def limits(h):
    low,high = cfg["minimum"].copy(),cfg["maximum"].copy()
    if h in cfg["accuracy_min"]:
        low["accuracy"] = cfg["accuracy_min"][h]
    if h in ("H2","H3"):
        high.update(cfg["forecast_max"])
        low["interval_coverage"] = cfg["interval_coverage_min"]
    if h=="H4":
        high.update(cfg["judgment_max"])
    if h=="H5":
        high["pressure_reversal"] = cfg["pressure_reversal_max"]
    return low,high

def decide(h, interval, metrics, counts, smallest_subgroup, valid=True):
    low,high = limits(h)
    if not valid or set(metrics)!=set(low)|set(high) or set(counts)!=set(cfg["strata"]):
        return "invalid"
    if any(type(v) not in (int,float) or not isfinite(v) or v<0 for v in metrics.values()):
        return "invalid"
    if any(v>1 for k,v in metrics.items() if k not in {*cfg["maximum"],"arrival_mae_ticks"}):
        return "invalid"
    a,b=interval
    if not -1<=a<=b<=1:
        return "invalid"
    if any(metrics[k]<v for k,v in low.items()) or any(metrics[k]>v for k,v in high.items()):
        return "failed"
    if a==b or min(counts.values())<cfg["per_stratum"]["blind"] or smallest_subgroup<cfg["minimum_subgroup_families"]:
        return "inconclusive"
    if b<=cfg["margins"][h]:
        return "failed"
    return "supported" if a>cfg["margins"][h] else "inconclusive"

def intervals(groups):
    assert set(groups)==set(cfg["strata"]) and all(groups.values())
    rng=Random(cfg["seed"])
    samples=[groups[k] for k in cfg["strata"]]
    n=sum(map(len,samples))
    means=sorted(sum(sum(rng.choices(g,k=len(g))) for g in samples)/n
                 for _ in range(cfg["bootstrap_replicates"]))
    return [[round(means[i],6),round(means[-i-1],6)] for i in (249,49)]

def pilot():
    rows=load("development.json")
    assert len(rows)==len({signature(r["parents"]) for r in rows})==1200
    losses=[]
    for row in rows:
        times=[0]
        for p,d in zip(row["parents"],row["delays"],strict=True):
            times.append(times[p]+d)
        leaves=set(range(len(times)))-set(row["parents"])
        losses.append(mean(int(times[i]>10) for i in leaves))
    sd=stdev(losses)
    rng=Random(cfg["seed"])
    power={}
    for n in [200,400,800]:
        cutoff=NormalDist().inv_cdf(.995)*sd/sqrt(n)
        # Center pilot residuals, posit a benefit 0.04 above the margin.
        center=mean(losses)
        power[n]=sum(sum(rng.choices(losses,k=n))/n-center+.04>cutoff for _ in range(2000))/2000
    return dict(mean_loss=round(mean(losses),6),sd=round(sd,6),planning_power=power)

def main():
    public=load("public.json")
    result=dict(families=roster(public),pilot=pilot(),decisions={})
    parts=public["partitions"]["beneficial"]
    parts["blind"][0]=parts["development"][0]
    try:
        roster(public)
    except AssertionError:
        result["duplicate"]="rejected"
    else:
        raise AssertionError("duplicate accepted")
    groups={s:[0.0,.2]*50 for s in cfg["strata"]}
    result["intervals"]=intervals(groups)
    counts={s:100 for s in groups}
    for h,m in cfg["margins"].items():
        low,high=limits(h)
        vals=low|high
        def check(i=(.08,.12),metrics=vals,minimum=50,valid=True):
            return decide(h,i,metrics,counts,minimum,valid)
        statuses=[check(),check((0,m)),check((m,.1)),check(minimum=49),check(valid=False)]
        assert statuses==["supported","failed","inconclusive","inconclusive","invalid"]
        for k,v in vals.items():
            assert check(metrics=vals|{k:v+(-.001 if k in low else .001)})=="failed",k
        result["decisions"][h]=dict(outcomes=statuses,limits_checked=len(vals))
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
