"""Paired steady-state Python microbenchmark. No disk access in timed regions."""
import os
import platform
from pathlib import Path
import random
from statistics import median, quantiles
import sys
from time import get_clock_info, perf_counter_ns
from regression import read, save, compare
import audit
import policy

ROUNDS = 40
REPEATS = 100
SEED = 7402


def batch(fn, group, repeats):
    start = perf_counter_ns()
    for _ in range(repeats):
        for key, facts in group:
            fn(key, facts)
    return perf_counter_ns() - start


def individual(fn, group):
    times = {}
    for name, (key, facts) in group:
        start = perf_counter_ns()
        fn(key, facts)
        times[name] = perf_counter_ns() - start
    return times


def summary(raw):
    rounds = raw["rounds"]
    size = len(rounds[0]["single"]["v1"]) * raw["repeats"]
    means = {v:[r["batch"][v]/size for r in rounds] for v in ("v1","v2")}
    changes = [b-a for a,b in zip(means["v1"],means["v2"])]
    q = quantiles(changes, n=10, method="inclusive")
    result = {"medianBatchMeanNs":{k:median(v) for k,v in means.items()},
              "pairedDeltaNs":{"median":median(changes),"p10":q[0],"p90":q[8]},
              "pairs":len(rounds),"batchedCallsPerVersion":len(rounds)*size,
              "individualNs":{}}
    for prefix in ("","72/","73/photo/","73/meal/","73/ride/","probe/"):
        group = {}
        for v in ("v1","v2"):
            times = [t for r in rounds for k,t in r["single"][v].items() if k.startswith(prefix)]
            group[v] = dict(n=len(times),p50=median(times),p95=quantiles(times,n=100,method="inclusive")[94])
        result["individualNs"][prefix or "all"]=group
    return result


def measure():
    compare()
    requests = read("requests.json")
    ids = list(requests)
    rng = random.Random(SEED)
    raw = dict(platform=platform.platform(),cpu=platform.processor(),cores=os.cpu_count(),
               python=sys.version, timerResolutionSeconds=get_clock_info("perf_counter").resolution,
               seed=SEED, repeats=REPEATS, rounds=[])
    paths = [("v1",audit.run),("v2",policy.run)]
    for _,fn in paths:
        batch(fn,list(requests.values()),20)
    for index in range(ROUNDS):
        rng.shuffle(ids)
        group = [(name,requests[name]) for name in ids]
        inputs = [pair for _,pair in group]
        order = paths if index%2==0 else paths[::-1]
        times = {v:batch(fn,inputs,REPEATS) for v,fn in order}
        samples = {v:individual(fn,group) for v,fn in reversed(order)}
        raw["rounds"].append(dict(batch=times,single=samples))
    if requests != read("requests.json"):
        raise ValueError("Benchmark inputs changed")
    return raw


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir()
    raw = measure()
    save(dest/"samples.json",raw)
    save(dest/"summary.json",summary(raw))
    print(summary(raw))
