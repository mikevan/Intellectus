"""Local Qwen implementation of the model API, including streamed function calls."""
from http.client import HTTPConnection
import json
import os

from IntellectusRuntime.host.model_api import Call

from IntellectusRuntime.settings import MODEL


def tool_schema(tool):
    return {"type": "function", "function": {
        "name": tool.name, "description": tool.description, "parameters": tool.schema}}


def encode(turn):
    item = {"role":turn.role, "content":turn.text}
    if turn.calls:
        item["tool_calls"] = [
            dict(id=c.id, type="function", function=dict(name=c.name, arguments=c.arguments))
            for c in turn.calls]
    if turn.call_id:
        item["tool_call_id"] = turn.call_id
    return item


def frames(response):
    total = 0
    for line in response:
        total += len(line)
        if total > 4_194_304:
            raise ValueError("Response too large")
        if not line.startswith(b"data:"):
            continue
        data = line[5:].strip()
        if data == b"[DONE]":
            return
        yield json.loads(data)
    raise ConnectionError("Stream ended before completion")


def add_fragment(parts, fragment):
    index = fragment["index"]
    if type(index) is not int or index < 0 or fragment.get("type", "function") != "function":
        raise ValueError("Malformed call")
    part = parts.setdefault(index, ["", "", ""])
    fn = fragment.get("function", {})
    part[0] += fragment.get("id", "")
    part[1] += fn.get("name", "")
    part[2] += fn.get("arguments", "")


def choices(response, model):
    for body in frames(response):
        if "error" in body or body.get("model") != model:
            raise ValueError("Unexpected response")
        options = body["choices"]
        if not options:
            continue
        if len(options) != 1 or options[0]["index"] != 0:
            raise ValueError("Expected one choice")
        yield options[0]


def validated_delta(choice, finish):
    delta = choice["delta"]
    if finish or delta.get("function_call") or delta.get("role", "assistant") != "assistant":
        raise ValueError("Unexpected delta")
    return delta


def decode(response, model):
    parts, finish = {}, None
    for choice in choices(response, model):
        delta = validated_delta(choice, finish)
        if delta.get("content"):
            yield delta["content"]
        for fragment in delta.get("tool_calls") or []:
            add_fragment(parts, fragment)
        finish = choice.get("finish_reason")
    expected = "tool_calls" if parts else "stop"
    if finish != expected or sorted(parts) != list(range(len(parts))):
        raise ValueError("Incomplete response")
    for index in range(len(parts)):
        yield Call(*parts[index])


class Colibri:
    def __init__(self, model_id=MODEL, port=8000, timeout=120):
        self.model_id, self.port, self.timeout = model_id, port, timeout

    def stream(self, history, tools):
        body = dict(model=self.model_id, temperature=0, stream=True,
                    messages=[encode(t) for t in history], tools=[tool_schema(t) for t in tools])
        if os.getenv("INTELLECTUS_REVIEW_CACHE") == "1":
            body["cache_slot"] = 0
        headers = {"Content-Type": "application/json"}
        if os.getenv("COLI_API_KEY"):
            headers["Authorization"] = "Bearer " + os.environ["COLI_API_KEY"]
        conn = HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        try:
            conn.request("POST", "/v1/chat/completions", json.dumps(body), headers)
            response = conn.getresponse()
            if response.status != 200:
                raise ConnectionError("Colibri request failed")
            yield from decode(response, self.model_id)
        finally:
            conn.close()


def colibri(messages, port=8000):
    """Compatibility client for the original fixed-choice control."""
    conn = HTTPConnection("127.0.0.1", port, timeout=120)
    headers = {"Content-Type": "application/json"}
    if os.getenv("COLI_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["COLI_API_KEY"]
    try:
        payload = dict(model=MODEL, temperature=0, max_tokens=64, stream=False, messages=messages)
        conn.request("POST", "/v1/chat/completions", json.dumps(payload), headers)
        response = conn.getresponse()
        if response.status != 200:
            raise ConnectionError()
        body = json.loads(response.read(65536))
        return parse_reply(body)
    finally:
        conn.close()


def parse_reply(body):
    choice = body["choices"][0]
    message = choice["message"]
    if body.get("model") != MODEL or message.get("function_call"):
        raise ValueError()
    if choice.get("finish_reason") != "stop" or message.get("tool_calls"):
        raise ValueError()
    return message["content"].strip()
