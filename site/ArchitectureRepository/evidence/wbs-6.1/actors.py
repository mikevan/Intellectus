"""Project one immutable scenario into actor-local observations."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    channel: str
    value: str
    tick: int = 0

    def __post_init__(self):
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("Invalid event time")


def history(schema, actor, events, now):
    """Return only the fields received by this actor, in arrival order."""
    delays = schema["actors"][actor]["channels"]
    visible = []
    for event in events:
        if event.channel not in delays:
            continue
        delay = delays[event.channel]
        if type(delay) is not int or delay < 0:
            raise ValueError("Invalid observation delay")
        arrival = event.tick + delay
        if arrival <= now:
            visible.append(dict(at=arrival, channel=event.channel, value=event.value))
    return sorted(visible, key=lambda item: item["at"])


def view(schema, actor, events, now):
    observations = history(schema, actor, events, now)
    belief = schema["initial"]
    for item in observations:
        belief = schema["beliefs"][item["channel"]][item["value"]]
    return dict(observations=observations, belief=belief)
