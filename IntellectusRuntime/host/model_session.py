"""Bridge the observer's existing function-call transcript to a provider-neutral model."""
from copy import deepcopy

from IntellectusRuntime.host.model_api import Call, Model, Tool, Turn


def to_turn(message):
    calls = tuple(Call(item["id"], item["function"]["name"], item["function"]["arguments"])
                  for item in message.get("tool_calls", ()))
    return Turn(message["role"], message.get("content") or "", calls,
                message.get("tool_call_id", ""), message.get("failed", False))


def to_tool(entry):
    fn = entry["function"]
    return Tool(fn["name"], fn["description"], deepcopy(fn["parameters"]))


class ModelSession:
    def __init__(self, model: Model, discover, on_text=None):
        self.model, self.discover, self.on_text = model, discover, on_text

    def __call__(self, history):
        tools = tuple(to_tool(t) for t in self.discover())
        turns = tuple(to_turn(m) for m in history)
        text, calls = [], []
        # No tool dispatch until the adapter confirms a complete response.
        for event in self.model.stream(turns, tools):
            if isinstance(event, str):
                text.append(event)
                if self.on_text:
                    self.on_text(event)
            elif isinstance(event, Call):
                calls.append(dict(id=event.id, type="function",
                                  function=dict(name=event.name, arguments=event.arguments)))
            else:
                raise ValueError("Unknown model event")
        return dict(role="assistant", content="".join(text), tool_calls=calls)
