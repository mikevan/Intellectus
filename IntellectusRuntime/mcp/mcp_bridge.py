"""Attach to a synchronous MCP server's call_tool hook, leaving its protocol intact."""
from copy import deepcopy
from itertools import count

from IntellectusRuntime.review.tool_proxy import Blocked, ToolProxy


def attach(server, policy, resolve, notify=None):
    """Install before accepting requests. Use a dedicated host per policy lane.

    The host owns initialization, discovery, threading, progress, error encoding and
    output. Only tools/call goes through this hook. The resolver must be trusted.
    """
    original = server.call_tool
    sequence = count(1)
    gateway = ToolProxy(policy, resolve, notify)

    def reviewed(msg_id, params):
        if not isinstance(params, dict) or not isinstance(params.get("name"), str):
            return server.error(msg_id, -32602, "tools/call needs a tool name")
        snapshot = deepcopy(params)

        def forward(args):
            if "arguments" in snapshot:
                snapshot["arguments"] = args
            return original(msg_id, snapshot)

        result = gateway.invoke(next(sequence), msg_id, snapshot["name"],
                                snapshot.get("arguments", {}), forward)
        if isinstance(result, Blocked):
            return server.result(msg_id, {"isError": True, "content": [
                {"type": "text", "text": result.feedback}]})
        return result

    server.call_tool = reviewed
    return server
