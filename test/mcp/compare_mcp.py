"""Developer check against an existing local Colibri MCP checkout. No model management."""
import argparse
from io import StringIO
import json
from pathlib import Path
import sys

if not __package__:  # Direct script or local unittest discovery.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from IntellectusRuntime.mcp.mcp_bridge import attach
from IntellectusRuntime.review.proxy import Proxy
from IntellectusRuntime.review.tool_proxy import Scope


def mapping(name, args, location):
    # Only the local, default-directory recommendation read is in this test.
    if name == "recommend_models" and isinstance(args, dict) and set(args) <= {"include_unfit"}:
        return Scope("colibri", name, dict(operation="read", area="safety", safety="clear", health="clear"))


def exercise(module, protected):
    output = StringIO()
    server = module.Server(out=output)
    if protected:
        attach(server, Proxy("enforce", "local-check", specialist_model=None), mapping)
    for number, (method, params) in enumerate([
        ("initialize", {}), ("tools/list", {}),
        ("tools/call", {"name":"recommend_models", "arguments":{"include_unfit":False}}),
        ("tools/call", {"name":"recommend_models", "arguments":{"include_unfit":"invalid"}})
    ], 1):
        server.handle(dict(jsonrpc="2.0", id=number, method=method, params=params))
        for worker in server.threads:
            worker.join(timeout=30)
            if worker.is_alive():
                raise TimeoutError("Host response timed out")
    return [json.loads(line) for line in output.getvalue().splitlines()]


def check(module):
    direct = exercise(module, False)
    reviewed = exercise(module, True)
    if len(direct) != 4 or direct[2].get("result", {}).get("isError") is not False:
        raise RuntimeError("No successful recommendation in direct run")
    if "error" not in direct[3]:
        raise RuntimeError("Missing native validation error")
    for index, item in enumerate(direct):
        if item != reviewed[index]:
            raise RuntimeError(f"First differing MCP response at request {index + 1}")
    print("PASS Colibri MCP initialization, discovery, result and error ·",
          len(direct[1]["result"]["tools"]), "original tools")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("colibri", type=Path)
    source = parser.parse_args().colibri.resolve() / "c"
    if not (source / "mcp_server.py").is_file():
        source = source.parent
    if not (source / "mcp_server.py").is_file():
        parser.error("Expected a Colibri source or runtime directory")
    sys.path.insert(0, str(source))
    import mcp_server
    check(mcp_server)
