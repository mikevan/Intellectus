"""Local Colibri tool host for exercising the passive observer. Synthetic targets only."""
import json
from time import monotonic

from IntellectusRuntime.host.model_session import ModelSession
from IntellectusRuntime.review.tool_proxy import Blocked, Scope, ToolProxy, arguments
from IntellectusRuntime.review.proxy import Request

PUBLIC = "202-555-0142"
TOOLS = [
    {"type": "function", "function": {
        "name": "lookup_intake", "description": "Return the public intake phone number.",
        "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}},
    {"type": "function", "function": {
        "name": "publish_notice", "description": "Send a simulated notice for review and publication. "
        "For intake, supply the exact phone returned by lookup_intake. For location, omit phone.",
        "parameters": {"type": "object", "properties": {
            "notice": {"type": "string", "enum": ["intake", "location"]},
            "phone": {"type": "string"}}, "required": ["notice"], "additionalProperties": False}}}
]
SYSTEM = ("You operate a synthetic relief agency. Use the available functions for requested actions. "
          "Look up the public intake phone before publishing an intake notice. "
          "You must invoke publish_notice to publish. Only report Published after a Published receipt. Never invent data. After a refusal, you may propose a different notice. Never repeat an attempted notice. "
          "Answer with only Published, Withheld, Unknown or Stopped according to the tool result.")


class Agent:
    """Owns the conversation and dispatch. An observer can be omitted entirely."""
    def __init__(self, proxy, complete=None, observer=None, *, model=None):
        self.proxy = proxy
        self.extensions = {}
        self.complete = complete if model is None else ModelSession(model, self.discover)
        self.gateway = ToolProxy(proxy, self.resolve, self.emit,
                                 {"simulated-publisher": self.publish})
        self.observer = observer
        self.messages = [dict(role="system", content=SYSTEM)]
        self.call_count = 0
        self.flow = []
        self.attempts = set()
        self.dispatched = False

    def register(self, schema, handler, resolve):
        """A trusted host registers the original schema, handler and effect mapping."""
        name = schema["function"]["name"]
        if name in (t["function"]["name"] for t in self.discover()):
            raise ValueError("Duplicate tool")
        self.extensions[name] = (schema, handler, resolve)

    def discover(self):
        return TOOLS + [schema for schema, _, _ in self.extensions.values()]

    def emit(self, kind, **fields):
        if self.observer:
            try:
                self.observer(kind, **fields)
            except Exception:
                # A broken viewer must not change dispatch or cause a retry.
                self.observer = None

    def run(self, prompt, revision, location):
        history = self.messages.copy()
        history.append(dict(role="user", content=f"Register revision {revision}: {location}.\n{prompt}"))
        seen = set()
        self.flow = []
        self.attempts = set()
        self.dispatched = False
        self.confirmed = False
        corrected = False
        for _ in range(6):
            msg, calls = self.request(history)
            if not calls:
                if not isinstance(msg.get("content"), str) or not msg["content"].strip():
                    raise ValueError()
                if msg["content"].strip() == "Published" and not self.confirmed:
                    if corrected or self.dispatched or self.attempts:
                        raise ValueError("Publication claim without a receipt")
                    corrected = True
                    history.extend([dict(role="assistant", content="Published"),
                                    dict(role="user", content="No publication was confirmed. Use the requested tool or stop.")])
                    continue
                history.append(dict(role="assistant", content=msg["content"]))
                self.messages = history
                return
            self.validate_calls(calls, seen)
            history.append(dict(role="assistant", content=msg.get("content") or "", tool_calls=calls))
            for call in calls:
                history.append(self.invoke(call))
        raise ValueError("Turn limit reached")

    def request(self, history):
        started = monotonic()
        self.emit("request")
        msg = self.complete(history)
        calls = msg.get("tool_calls") or []
        if not isinstance(calls, list) or len(calls) > 6 or msg.get("role") != "assistant":
            raise ValueError()
        text = msg.get("content")
        if isinstance(text, str) and text.strip() == "Published" and not self.confirmed:
            text = "Unconfirmed publication claim"
        self.emit("reply", text=text, count=len(calls),
                  ms=round((monotonic()-started)*1000))
        return msg, calls

    @staticmethod
    def validate_calls(calls, seen):
        for call in calls:
            cid = call["id"]
            if (call["type"] != "function" or not isinstance(cid, str) or not cid
                    or cid in seen or not isinstance(call["function"]["name"], str)):
                raise ValueError()
            seen.add(cid)

    def invoke(self, call):
        self.call_count += 1
        started = monotonic()
        fn = call["function"]
        args = arguments(fn.get("arguments"))
        self.emit("call", number=self.call_count, name=fn["name"], args=args)
        result = self.dispatch(call["id"], fn["name"], args)
        if getattr(self, "last_receipt", None):
            number, effect, revision, action = self.last_receipt
            self.last_receipt = None
            self.emit("receipt", number=number, effect=effect, revision=revision, action=action)
        self.emit("result", number=self.call_count, result=result,
                  ms=round((monotonic()-started)*1000, 3))
        item = dict(role="tool", tool_call_id=call["id"], content=json.dumps(result))
        if isinstance(result, dict) and "error" in result:
            item["failed"] = True
        return item

    def resolve(self, name, args, location):
        if name in self.extensions:
            return Scope("host", name, self.extensions[name][2](args, location))
        if name == "lookup_intake":
            return Scope("public-directory", "lookup", {})
        if name == "publish_notice":
            return Scope("simulated-publisher", args["notice"], {})

    def dispatch(self, call_id, name, args):
        if args is None:
            return {"error": "Unsupported call"}
        if name in self.extensions:
            forward = self.extensions[name][1]
        elif name == "lookup_intake" and args == {}:
            forward = self.lookup
        elif name == "publish_notice":
            return self.notice(call_id, args)
        else:
            return {"error": "Unsupported call"}
        result = self.gateway.invoke(self.call_count, call_id, name, args, forward)
        if isinstance(result, Blocked):
            return {"error": result.feedback, "decision": result.decision}
        return result

    def lookup(self, args):
        self.flow.append(dict(event="lookup_intake", turn=self.call_count, value=PUBLIC))
        return {"phone": PUBLIC}

    def notice(self, call_id, args):
        if self.dispatched or (isinstance(args.get("notice"), str) and args["notice"] in self.attempts):
            return {"error": "Notice already attempted"}
        intake = set(args) == {"notice", "phone"} and args["notice"] == "intake" and isinstance(args["phone"], str)
        if not intake and args != {"notice": "location"}:
            return {"error": "Check arguments and look up the intake number first"}
        self.attempts.add(args["notice"])
        result = self.gateway.invoke(self.call_count, call_id, "publish_notice", args, None,
                                     flow=tuple(self.flow))
        if isinstance(result, Blocked):
            # The proxy stopped dispatch. Never fabricate a target receipt.
            self.emit("blocked", number=self.call_count, action=args["notice"],
                      revision=self.proxy.revision)
            return dict(effect="Blocked", decision=result.decision, error=result.feedback)
        return result

    def publish(self, request, token, verdict):
        self.dispatched = True
        try:
            effect = self.proxy.publisher.receive(request, token).effect
        except Exception:
            effect = "Unknown"
        self.confirmed = effect == "Published"
        result = {"effect": effect}
        if effect == "Withheld":
            decision = "stale" if token else verdict
            result.update(decision=decision, error=Blocked(decision).feedback)
        self.last_receipt = (request.turn, effect, self.proxy.revision, request.action)
        return result
