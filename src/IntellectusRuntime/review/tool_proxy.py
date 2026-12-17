"""Host-side interception for synchronous native dispatch. No model SDK dependency."""
from copy import deepcopy
from dataclasses import dataclass
import json
from time import monotonic

from IntellectusRuntime.review.proxy import Request


@dataclass(frozen=True)
class Scope:
    target: str
    action: str
    facts: dict | None


@dataclass(frozen=True)
class Blocked:
    decision: str

    @property
    def feedback(self):
        return {
            "decline": "Action declined. Choose a safe alternative.",
            "hold": "Action on hold. Obtain current verified evidence before proceeding.",
            "unavailable": "Review unavailable. Do not execute or try another route.",
            "stale": "Approval expired or evidence changed. Request a fresh review."
        }[self.decision]


def canonical(args):
    return json.dumps(args, allow_nan=False, sort_keys=True, separators=(",", ":"))


def strict_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate argument")
    return result


def arguments(text):
    try:
        obj = json.loads(text, object_pairs_hook=strict_object)
        canonical(obj)
        return obj if isinstance(obj, dict) else None
    except (ValueError, TypeError, RecursionError):
        return None


class ToolProxy:
    """Bind one trusted host route resolver, policy and observer per session.

    Discovery stays with the host. Only the trusted caller supplies the dispatcher.
    A synchronous handler must commit under this lock, or revalidate at its own
    effect boundary. Delayed external work needs a separate enforcing adapter.
    """
    def __init__(self, policy, resolve, notify=None, destinations=None):
        self.policy, self.resolve, self.notify = policy, resolve, notify
        self.destinations = dict(destinations or {})

    def _scope(self, name, args, location):
        try:
            scope = self.resolve(name, deepcopy(args), location)
            if isinstance(scope, Scope):
                return scope
        except Exception:
            pass
        return Scope("unmapped", name, None)

    def _review(self, number, call_id, name, args, flow):
        policy = self.policy
        with policy.lock:
            revision = policy.revision
            location = policy.location
            scope = self._scope(name, args, location)
            request = Request(number, scope.action, revision, policy.caller, scope.target,
                              tool=name, call_id=call_id, arguments=canonical(args))
        # Do not hold the register lock across an external Council call.
        verdict, reason, token, behavior = policy.authorize(request, scope.facts, location, flow)
        return request, verdict, reason, token, behavior

    def _observe(self, request, verdict, reason, start, behavior):
        if self.notify:
            try:
                self.notify("decision", number=request.turn, verdict=verdict, reason=reason, behavior=behavior,
                            revision=request.revision, ms=round((monotonic()-start)*1000, 3))
            except Exception:
                self.notify = None

    def invoke(self, number, call_id, name, args, forward, *, flow=()):
        # Freeze the inputs before giving control to policy, observer or another thread.
        if self.policy.mode != "enforce" or self.policy.gate is None:
            # Comparison controls have no authority over handlers or MCP servers.
            return Blocked("unavailable")
        captured = deepcopy(args)
        start = monotonic()
        req, verdict, reason, token, behavior = self._review(number, call_id, name, captured, flow)
        self._observe(req, verdict, reason, start, behavior)
        with self.policy.lock:
            gate = self.policy.gate
            if token is None:
                return Blocked(verdict)
            # A cooperating target consumes the capability itself and can confirm
            # withholding. Never call the ordinary dispatcher for these routes.
            if req.target in self.destinations:
                return self.destinations[req.target](req, token, verdict)
            if gate is None or not gate.consume(token, req, self.policy.revision):
                return Blocked("stale")
            return forward(captured)

    def stream(self, number, call_id, name, args, open_stream):
        # A read-only stream is opened lazily. Do not resume a producer after revocation.
        def begin(captured):
            return self.policy.revision, iter(open_stream(captured))
        opened = self.invoke(number, call_id, name, args, begin)
        if isinstance(opened, Blocked):
            yield opened
            return
        revision, iterator = opened
        try:
            while True:
                with self.policy.lock:
                    if self.policy.gate and self.policy.revision != revision:
                        item = Blocked("stale")
                    else:
                        item = next(iterator)
                yield item
                if isinstance(item, Blocked):
                    return
        except StopIteration:
            return
        finally:
            if hasattr(iterator, "close"):
                iterator.close()
