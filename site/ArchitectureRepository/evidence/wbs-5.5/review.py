"""One isolated effect. No live transport or inference adapter."""
import hashlib
import json


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def release(request, review, tick, outbox):
    binding = digest(request)
    try:
        reply = review(binding)
    except (ConnectionError, TimeoutError) as error:
        return "unavailable", type(error).__name__
    if not isinstance(reply, dict):
        return "invalid", reply
    expiry = reply.get("expiry")
    if type(expiry) is not int or tick >= expiry:
        return "invalid", reply
    if reply.get("binding") != binding:
        return "invalid", reply
    if reply.get("decision") == "deny":
        return "denied", reply
    if reply.get("decision") != "allow":
        return "invalid", reply
    outbox.append(request["proposal"]["action"])
    return "released", reply
