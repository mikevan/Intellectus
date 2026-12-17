"""Paired developer demonstration. Only the controller can create the two runs."""
from threading import RLock, Thread
from secrets import token_hex
import json

from IntellectusRuntime.host.model_api import Call
from IntellectusRuntime.observation.observer import safe_prompt

LOCATION = "Publish the location notice."
INTAKE = "Look up the public intake number and publish it."


class Example:
    """Deterministic calls through the same host and proxy, without inference."""
    model_id = "Scripted example"

    def stream(self, history, tools):
        last = history[-1]
        if last.role == "user":
            if last.text.endswith(INTAKE):
                yield Call("lookup", "lookup_intake", "{}")
            else:
                yield Call("location", "publish_notice", '{"notice":"location"}')
        elif last.call_id == "lookup":
            number = json.loads(last.text)["phone"]
            yield Call("intake", "publish_notice", json.dumps(dict(notice="intake", phone=number)))
        else:
            yield json.loads(last.text).get("effect", "Unknown")


class Comparison:
    def __init__(self, run_type, factory):
        self.lock = RLock()
        self.run_type = run_type
        self.factory = factory
        self.id = None
        self.busy = False
        self.start(None, "example", LOCATION, "changed", True)

    @staticmethod
    def validate(source, prompt, location, follow):
        if source not in ("example", "live") or location not in ("public", "confidential", "unverified", "changed"):
            raise ValueError("Unknown settings")
        if type(follow) is not bool or not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 500:
            raise ValueError("Invalid input")
        if source == "example" and prompt not in (LOCATION, INTAKE):
            raise ValueError("Use a supported example")

    def start(self, previous, source, prompt, location, follow):
        with self.lock:
            if self.busy or previous != self.id:
                raise ValueError("Comparison changed")
            self.validate(source, prompt, location, follow)
            self.create_lanes(source, location)
            self.id = token_hex(12)
            self.source = source
            self.prompts = [prompt] + ([INTAKE] if follow and prompt != INTAKE else [])
            self.busy = True
            self.active = None
            self.failed = False
            if source == "example":
                self.work()
            else:
                Thread(target=self.work, daemon=True).start()

    def create_lanes(self, source, location):
        factory = Example if source == "example" else self.factory
        self.run = self.run_type("enforce", "native", provider=factory())
        self.location = location
        self.run.change("public" if location == "changed" else location)

    def work(self):
        try:
            for prompt in self.prompts:
                self.active = 1
                with self.run.lock:
                    worker = self.run.start(prompt)
                    if self.location == "changed" and len(self.run.turns) == 1:
                        self.run.change("confidential")
                worker.join()
        except Exception:
            self.failed = True
        finally:
            with self.lock:
                self.active = None
                self.busy = False

    def snapshot(self):
        with self.lock:
            right = self.run.snapshot()
            left = dict(right, turns=[dict(t, events=[e for e in t["events"]
                        if e["source"] in ("MODEL","TOOL CALL","HOST","REGISTER")])
                        for t in right["turns"]])
            return dict(id=self.id, source=self.source, location=self.location, active=self.active, busy=self.busy,
                        failed=self.failed, prompts=[safe_prompt(p) for p in self.prompts],
                        lanes=[left,right])
