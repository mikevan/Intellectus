"""Verify the supported hello_many branch and call flows against Python traces."""
import ast
import inspect
import json
import runpy
import sys
from pathlib import Path

from importlib import import_module

verify_hello = import_module("verify-flow")


def analyze(path):
    source = path.read_text(encoding="utf-8")
    functions = {node.name: node for node in ast.parse(source).body
                 if isinstance(node, ast.FunctionDef)}
    many, hello = functions["hello_many"], functions["hello"]
    body = many.body[1:] if ast.get_docstring(many) else many.body
    verify_hello.require(len(body) == 3 and all(isinstance(n, ast.If) for n in body[:2])
                         and isinstance(body[2], ast.Return), "Unsupported hello_many body")
    first, second, direct = body
    guards = (first, second)
    branches = []
    for guard in guards:
        verify_hello.require(not guard.orelse and len(guard.body) == 1
                             and isinstance(guard.body[0], ast.Return)
                             and isinstance(guard.body[0].value, ast.Call),
                             "Expected an early return through a call")
        call = guard.body[0].value
        verify_hello.require(isinstance(call.func, ast.Name) and call.func.id == "hello",
                             "Unexpected callee")
        branches.append((guard.body[0], call))

    def decision(guard, outcome):
        return {"line": guard.lineno, "predicate": ast.get_source_segment(source, guard.test),
                "outcome": outcome}

    paths = []
    for index, (identifier, results) in enumerate((
            ("many-empty", (True,)), ("many-one", (False, True)),
            ("many-multiple", (False, False)))):
        steps = []
        if index < len(branches):
            returned, call = branches[index]
            steps.append({"operation": "call", "callee": call.func.id, "line": call.lineno,
                          "arguments": [ast.get_source_segment(source, value) for value in call.args]})
            steps.append({"operation": "return_callee_result", "line": returned.lineno})
        else:
            steps.append({"operation": "return_direct", "line": direct.lineno,
                          "expression": ast.get_source_segment(source, direct.value)})
        decisions = [decision(guard, outcome) for guard, outcome in zip(guards, results)]
        paths.append({"id": identifier, "decisions": decisions,
                      "decisions_evaluated": len(decisions), "operations": steps})

    examples = [([], [], "Hello, World!"), (["Jeff"], ["Jeff"], "Hello, Jeff!"),
                (["Jeff", "Ann"], None, "Hello, Jeff and Ann!")]
    loaded = runpy.run_path(str(path))
    hello_baseline = verify_hello.analyze(path)
    default = inspect.signature(loaded["hello"]).parameters["name"].default
    expected_callee_path = next(p for p in hello_baseline["paths"] if not p["decision"]["outcome"])
    observations = []
    for flow, (names, expected_args, expected_return) in zip(paths, examples):
        visited = []
        calls = []

        def trace(frame, event, argument):
            if frame.f_code is loaded["hello_many"].__code__:
                if event == "line":
                    visited.append(frame.f_lineno)
                return trace
            if frame.f_code is loaded["hello"].__code__:
                if event == "call":
                    calls.append({"callee": "hello", "caller_line": frame.f_back.f_lineno,
                                  "bound_at_entry": dict(frame.f_locals), "line_trace": []})
                elif event == "line":
                    calls[-1]["line_trace"].append(frame.f_lineno)
                elif event == "return":
                    calls[-1]["returned"] = argument
                return trace
            return None

        sys.settrace(trace)
        try:
            returned = loaded["hello_many"](names)
        finally:
            sys.settrace(None)
        expected_lines = [d["line"] for d in flow["decisions"]] + [flow["operations"][-1]["line"]]
        verify_hello.require(visited == expected_lines and returned == expected_return,
                             f"Wrong caller trace or result for {names!r}")
        verify_hello.require(len(calls) == int(expected_args is not None),
                             f"Wrong number of hello calls for {names!r}")
        if calls:
            call = calls[0]
            caller = flow["operations"][0]
            callee_lines = [expected_callee_path["decision"]["line"]] + [
                step["line"] for step in expected_callee_path["operations"]]
            verify_hello.require(call["caller_line"] == caller["line"]
                                 and call["bound_at_entry"] == {"name": expected_args[0] if expected_args else default}
                                 and call["line_trace"] == callee_lines and call["returned"] == returned,
                                 f"Unexpected call boundary for {names!r}")
            call.update(arguments_supplied=expected_args, path=expected_callee_path["id"],
                        verified_decision=expected_callee_path["decision"],
                        verified_operations=expected_callee_path["operations"])
        observations.append({"names": names, "path": flow["id"], "line_trace": visited,
                             "verified_decisions": flow["decisions"],
                             "verified_operations": flow["operations"],
                             "calls": calls, "returned": returned})
    return {"paths": paths, "function": {"name": many.name, "parameter": many.args.args[0].arg,
                                         "callee": hello_baseline["function"], "attributes": []},
            "observations": observations}


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1]))))
