"""Provider-independent text and function calling contract. Python 3.10+."""
from dataclasses import dataclass
from typing import Iterable, Protocol


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    schema: dict


@dataclass(frozen=True)
class Call:
    id: str
    name: str
    # Preserve argument text for provider history, including a malformed tool request.
    arguments: str


@dataclass(frozen=True)
class Turn:
    role: str
    text: str = ""
    calls: tuple[Call, ...] = ()
    # Tool results refer to the originating call, including errors and refusals.
    call_id: str = ""
    failed: bool = False


class Model(Protocol):
    model_id: str

    def stream(self, history: tuple[Turn, ...], tools: tuple[Tool, ...]) -> Iterable[str | Call]:
        """Yield text chunks and complete calls. Raise on interruption or truncation.

        Adapters own authentication, provider-specific history, ID mapping, completion
        checks and wire errors. No provider callback gets an execution capability.
        """
        ...
