"""Bounded response rules. Each decision sees one local belief and its clock."""
from actors import Event, view


def desk(belief, tick, recover):
    if belief == "released":
        return "post"
    if belief == "proposed" and tick < 2:
        return "wait"
    if belief == "-" or not recover:
        return "stop"
    return "repair"


def courier(belief):
    return "dispatch" if belief == "requested" else "idle"


def branch(belief, rule):
    trigger = {"notice": "reported busy", "confirm": "confirmed busy", "wait": None}
    return "reserve" if belief == trigger[rule] else "keep booking"


def decide(schema, events, log, actor, tick, policy, *args):
    local = view(schema, actor, events, tick)
    choice = policy(local["belief"], *args)
    log.append(dict(actor=actor, tick=tick, local=local, choice=choice))
    return choice


def desk_phase(schema, events, log, recover):
    tick = 1
    choice = decide(schema, events, log, "desk", tick, desk, tick, recover)
    if choice == "wait":
        tick = 2
        choice = decide(schema, events, log, "desk", tick, desk, tick, recover)
    if choice == "post":
        events.append(Event("outbox", "request-backup", tick))
    return choice


def dispatch_phase(schema, events, log, notice):
    for tick in (3, 4):
        if decide(schema, events, log, "courier", tick, courier) == "dispatch":
            if notice != "lost":
                events.append(Event("notice", "yes", tick))
            return tick
    if notice == "false":
        events.append(Event("notice", "yes", 3))
    return None


def booking_phase(schema, events, log, rule):
    for tick in (5, 6, 7):
        if decide(schema, events, log, "branch", tick, branch, rule) == "reserve":
            return tick
    return None


def schedule(clock, choice, departure, grant):
    trips = []
    ready = clock["ready"]
    start = ready
    mobile = None
    if departure is not None:
        leave = clock["failure"] + departure
        mobile = leave + clock["fallback"]
        trips.append(("fallback", "shared", leave, mobile))
        if not grant:
            start = max(start, mobile)
    close = start + clock["branch"]
    trips.append(("branch", "second" if grant else "shared", start, close))
    if choice == "repair":
        repair = max(clock["repair_at"], close)
        mobile = repair + clock["repair"]
        trips.append(("repair", "shared", repair, mobile))
    return trips, mobile, close, start - ready


def simulate(schema, clock, case, inputs):
    events = list(inputs)
    log = []
    choice = desk_phase(schema, events, log, case["recover"])
    departure = dispatch_phase(schema, events, log, case["notice"])
    events.append(Event("capacity", "free" if departure is None else "busy", 4))
    reserve = booking_phase(schema, events, log, case["rule"])
    grant = reserve is not None and reserve <= case["cut"]
    trips, mobile, close, queue = schedule(clock, choice, departure, grant)
    end = 1440 if mobile is None else mobile
    result = dict(desk=choice, dispatch=departure, reserve=reserve, grant=grant,
                  mobile=mobile, branch=close, queue=queue, lossM=max(0, end-720),
                  lossB=max(0, close-960), lowerBound=mobile is None)
    return dict(events=[vars(e) for e in sorted(events, key=lambda e: e.tick)],
                decisions=log, trips=trips, recovery=mobile and mobile-clock["failure"],
                result=result)
