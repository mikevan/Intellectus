"""Public deterministic forecast comparison. No blind evaluation mode."""
from experiment import run


def forecast(case, outreach):
    trace = run(case)
    free = outreach["ready"]
    for job, resource, start, end in trace["trips"]:
        if resource == "second":
            free = max(free, end)
    finish = free + outreach["duration"]
    trace["trips"].append(("outreach", "second", free, finish))
    result = trace["result"]
    trace["arrivals"] = [result["mobile"], result["branch"], finish]
    return trace


def on_time(arrival, deadline):
    return int(arrival is not None and arrival <= deadline)


def shortfall(arrival, deadline, horizon):
    end = horizon if arrival is None else arrival
    return max(0, end - deadline)


def compare(prediction, actual, deadline):
    probability = on_time(prediction, deadline)
    outcome = on_time(actual, deadline)
    error = None
    if prediction is not None and actual is not None:
        error = abs(prediction - actual)
    return dict(probability=probability, outcome=outcome, loss=(probability-outcome)**2,
                error=error, missed=prediction is None and actual is not None,
                invented=prediction is not None and actual is None)


def score_case(plan, forecasts, reference):
    deadlines = plan["deadlines"]
    passive = forecasts["passive"]
    if set(forecasts) != set(plan["arms"]):
        raise ValueError("Incomplete arms")
    if any(len(row) != len(deadlines) for row in [reference, *forecasts.values()]):
        raise ValueError("Incomplete roster")
    scores = {}
    for i, (party, due) in enumerate(deadlines.items()):
        actual = reference[i]
        delta = shortfall(actual, due, plan["horizon"]) - shortfall(passive[i], due, plan["horizon"])
        arms = {name: compare(values[i], actual, due) for name, values in forecasts.items()}
        scores[party] = dict(reference=actual, passive=passive[i], extra_loss_minutes=delta,
                             unresolved=actual is None, arms=arms)
    return scores


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def summarize(rows):
    errors = [r["error"] for r in rows if r["error"] is not None]
    missed = sum(r["missed"] for r in rows)
    invented = sum(r["invented"] for r in rows)
    arrivals = len(errors) + missed
    loss = sum(r["loss"] for r in rows)
    # For binary point predictions all errors within a given bin have the same sign.
    bins = []
    for p in (0, 1):
        group = [r["outcome"] for r in rows if r["probability"] == p]
        bins.append(dict(p=p, count=len(group), frequency=ratio(sum(group), len(group))))
    return dict(n=len(rows), wrong=loss, brier=ratio(loss, len(rows)), bins=bins,
                calibration_error=ratio(loss, len(rows)), matched=len(errors),
                mae=ratio(sum(errors), len(errors)), missed=missed, arrivals=arrivals,
                invented=invented, nonarrivals=len(rows)-arrivals,
                point_hits=errors.count(0), point_coverage=ratio(errors.count(0), arrivals),
                point_width=0 if errors else None)
