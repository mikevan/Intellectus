"""Count conflicting outcomes for equal inputs, without fitting a model."""
from collections import defaultdict


def count(arrivals, due):
    timely = sum(t is not None and t <= due for t in arrivals)
    late = len(arrivals) - timely
    return dict(arrivals=arrivals, timely=timely, other=late,
                errors=min(timely, late), different=len(set(arrivals)) > 1)


def group(rows, fields, deadlines):
    buckets = defaultdict(list)
    for row in rows:
        key = tuple(row[field] for field in fields)
        buckets[key].append(row)
    trace = []
    for key, members in buckets.items():
        parties = {}
        for party, due in deadlines.items():
            parties[party] = count([m["times"][party] for m in members], due)
        trace.append(dict(inputs=dict(zip(fields, key)), cases=[m["id"] for m in members],
                          parties=parties))
    return trace


def totals(trace):
    scores = [p for entry in trace for p in entry["parties"].values()]
    return dict(classes=len(trace), observations=sum(len(p["arrivals"]) for p in scores),
                minimum_errors=sum(p["errors"] for p in scores),
                conflicting_times=sum(p["different"] for p in scores))


def contrasts(observations, responses, forecasts):
    pairs = [("baseline","false notice"), ("notice suppressed","dispatch stopped")]
    equal = []
    for tick in (2, 3):
        for left, right in pairs:
            a = observations[left]["views"]["branch"][tick]
            b = observations[right]["views"]["branch"][tick]
            equal.append(a == b)
    checks = [responses[case][field] for field in ("reserve", "grant", "branch")
              for case in ("confirm", "extended")]
    times = forecasts["notice"]["execute"]
    delta = [a-b for a,b in zip(times["reactive"],times["passive"],strict=True)]
    return dict(branch_equal=equal, confirmation=checks, arrival_change=delta)
