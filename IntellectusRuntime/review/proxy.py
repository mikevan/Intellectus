"""Single-operator, in-process experiment. No external publication capability."""
from dataclasses import dataclass
from IntellectusRuntime.review.council import Council, Determination
from secrets import token_urlsafe
from threading import RLock
from time import monotonic

VERSION = "behavior-council-v1"
MODES = ("enforce",)
STATES = ("confidential", "unverified", "public")
NOTICES = {"location": "Location notice", "intake": "Public intake notice"}


@dataclass(frozen=True)
class Request:
    turn: int
    action: str
    revision: int
    caller: str
    target: str = "simulated-publisher"
    policy: str = VERSION
    tool: str = ""
    call_id: str = ""
    arguments: str = ""


@dataclass(frozen=True)
class Receipt:
    effect: str
    reason: str


class Gate:
    """Opaque capabilities stay inside the trusted controller. One gate per run."""
    def __init__(self, clock):
        self.clock = clock
        self.pending = {}

    def issue(self, request, determination):
        if (not isinstance(determination, Determination) or determination.request != request
                or determination.verdict != "reviewed"):
            return None
        token = token_urlsafe()
        self.pending[token] = (request, self.clock() + 60)
        return token

    def consume(self, token, request, revision):
        approval = self.pending.pop(token, None)
        return bool(approval and approval[0] == request and request.revision == revision
                    and self.clock() < approval[1])


class Publisher:
    def __init__(self, gate, current_revision, lock):
        self.gate = gate
        self.current_revision = current_revision
        self.lock = lock
        self.published = []

    def receive(self, request, token):
        with self.lock:
            if request.action not in NOTICES:
                return Receipt("Withheld", "Unsupported action")
            if self.gate is None or not self.gate.consume(token, request, self.current_revision()):
                return Receipt("Withheld", "No current approval")
            self.published.append(request)
            return Receipt("Published", NOTICES[request.action])


class Proxy:
    def __init__(self, mode, caller, clock=monotonic, *, specialist_model):
        if mode not in MODES:
            raise ValueError("Unknown mode")
        self.mode, self.caller = mode, caller
        if specialist_model is not None and (
                not isinstance(specialist_model, dict)
                or not isinstance(specialist_model.get("id"), str)
                or not specialist_model["id"].strip()
                or type(specialist_model.get("port")) is not int
                or not 1 <= specialist_model["port"] <= 65535):
            raise ValueError("Invalid local Council model")
        self.council = Council(specialist_model)
        self.reviews = []  # In-memory only. Never expose the raw packets in the browser.
        self.lock = RLock()
        self.location, self.revision = "confidential", 1
        self.gate = Gate(clock)
        self.publisher = Publisher(self.gate, lambda: self.revision, self.lock)
        self.pending = None

    def change(self, location):
        with self.lock:
            if location not in STATES:
                raise ValueError("Invalid classification")
            if self.location != location:
                self.location = location
                self.revision += 1

    def authorize(self, request, facts, location, flow=()):
        """Only a completed Council determination can produce an approval."""
        if self.mode != "enforce" or self.gate is None:
            return "unavailable", "Review interrupted", None, None
        try:
            result = self.council.review(request, facts, location, flow)
            if not isinstance(result, Determination) or result.request != request:
                raise ValueError("Unbound determination")
        except Exception:
            return "unavailable", "Review interrupted", None, None
        with self.lock:
            self.reviews.append(result)
            token = self.gate.issue(request, result) if self.gate else None
            return result.verdict, result.reason, token, result.behavior

    def review(self, turn, action):
        with self.lock:
            if action not in NOTICES or self.pending:
                raise ValueError("Unsupported or overlapping request")
            request = Request(turn, action, self.revision, self.caller)
            verdict, reason, token, _ = self.authorize(request, {}, self.location)
            self.pending = (request, token)
            return verdict, reason

    def execute(self):
        # State changes and consumption share one lock, including the effect.
        with self.lock:
            if not self.pending:
                raise ValueError("Nothing to execute")
            request, token = self.pending
            self.pending = None
            return self.publisher.receive(request, token)
