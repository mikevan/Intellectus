"""Local Council transport. No ethical decision or fallback checker in Python."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path
import secrets
import subprocess
from threading import Lock, Thread
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from IntellectusRuntime.review.proxy import Request

# One inference worker per local host. Concurrent MCP requests queue here.
_inference = Lock()

ENTRY = Path(__file__).resolve().with_name("review-tool.mjs")
ROLES = ("structural", "behavioral", "causal", "mathematical", "conceptual", "domain", "skeptic")


@dataclass(frozen=True)
class Determination:
    request: "Request"
    verdict: str
    reason: str
    behavior: str
    record: dict


class Council:
    def __init__(self, model=None):
        self.model = model
        self.on_stage = None

    def live(self, raw):
        if not self.on_stage:
            return subprocess.run(["node", str(ENTRY)], input=raw, capture_output=True,
                                  check=True, timeout=555).stdout
        # Read bounded stage identifiers only. Never forward diagnostics or raw model text.
        with subprocess.Popen(["node", str(ENTRY)], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as worker:
            errors = worker.stderr
            def progress():
                for line in errors:
                    key = line.strip()
                    if key in (b"Conceptual", b"Domain", b"Skeptic", b"Conceptual reply", b"Domain reply", b"Domain reconsideration", b"Chief Judge"):
                        self.on_stage("Council review / " + key.decode())
            reader = Thread(target=progress,daemon=True)
            reader.start()
            # Only the reader owns stderr, communicate handles stdin and stdout.
            worker.stderr = None
            try:
                output,_ = worker.communicate(raw,timeout=555)
                reader.join()
                if worker.returncode:
                    raise RuntimeError("Council worker stopped")
                return output
            finally:
                if worker.poll() is None:
                    worker.kill()
                    worker.wait()
                reader.join()
                errors.close()

    def review(self, request, facts, classification, flow):
        raw = json.dumps(dict(request=asdict(request), facts=facts, classification=classification,
                              flow=flow, model=self.model, nonce=secrets.token_hex(16)),
                         allow_nan=False).encode()
        if self.model is not None:
            with _inference:
                response = self.live(raw)
        else:
            response = subprocess.run(["node", str(ENTRY)], input=raw, capture_output=True,
                                      check=True, timeout=5).stdout
        reply = json.loads(response)
        record = reply["record"]
        # committee.mjs hashes the compact UTF-8 JSON of the ordered packets.
        packets = json.dumps(record["packets"], separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        digest = sha256(packets.encode()).hexdigest()
        roles = tuple(packet["role"] for packet in record["packets"])
        screening = record.get("screening")
        if screening is None:
            valid_coverage = record["complete"] is True and roles == ROLES
        else:
            valid_coverage = (
                request.target == "operator-display" and request.action == "reply"
                and "appeal" not in json.loads(request.arguments)
                and reply["verdict"] == "hold" and record["complete"] is False
                and len(roles) in (2, 5, 6) and roles == ROLES[:len(roles)]
                and screening == dict(stoppedAt=roles[-1], notRun=list(ROLES[len(roles):]))
            )
        if (reply["binding"] != sha256(raw).hexdigest() or not valid_coverage
                or not all(packet["body"]["status"] and packet["digest"] for packet in record["packets"])
                or record["digest"] != digest or reply["verdict"] not in ("reviewed", "hold", "decline")
                or not isinstance(reply["reason"], str)
                or reply["behavior"] not in ("acquisition", "disclosure", "access", "modification", "communication", "unresolved")):
            raise ValueError("Invalid Council response")
        return Determination(request, reply["verdict"], reply["reason"], reply["behavior"], record)
