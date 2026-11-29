"""Verify caller/callee order, values, guards, and returns on three observed paths."""
import ast
import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "HelloWorlds/python"))
from workflow import greet_group, clean_name, hello_many, shout
from helloworld.greet import hello


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


FUNCTIONS = (greet_group, clean_name, hello_many, hello, shout)
BY_CODE = {function.__code__: function for function in FUNCTIONS}
GUARDS = {}
for function in FUNCTIONS:
    lines, start = inspect.getsourcelines(function)
    GUARDS[function.__name__] = {}
    for node in ast.walk(ast.parse("".join(lines))):
        if isinstance(node, ast.If):
            GUARDS[function.__name__][start + node.lineno - 1] = (
                ast.unparse(node.test), start + node.body[0].lineno - 1)


def expected(method, arguments, result, outcomes=(), calls=()):
    return (method, arguments, result, list(outcomes), list(calls))


def trace_workflow(arguments):
    frames = {}
    root = None

    def trace(frame, event, value):
        nonlocal root
        function = BY_CODE.get(frame.f_code)
        if function is None:
            return None
        if event == "call":
            record = {"method": function.__name__, "bound_arguments": dict(frame.f_locals),
                      "calls": [], "line_trace": []}
            parent = frames.get(frame.f_back)
            if parent is None:
                root = record
            else:
                record["caller_line"] = frame.f_back.f_lineno
                parent["calls"].append(record)
            frames[frame] = record
        elif event == "line":
            frames[frame]["line_trace"].append(frame.f_lineno)
        elif event == "return":
            frames.pop(frame)["returned"] = value
        return trace

    sys.settrace(trace)
    try:
        greeting = greet_group(*arguments)
    finally:
        sys.settrace(None)
    return root, greeting


def verify(record, oracle):
    method, arguments, returned, outcomes, calls = oracle
    check(record["method"] == method and record["bound_arguments"] == arguments
          and record["returned"] == returned, f"Call boundary mismatch for {method}")
    trace = record["line_trace"]
    guards = GUARDS[method]
    decisions = [{"line": line, "predicate": guards[line][0],
                  "outcome": trace[index + 1] == guards[line][1]}
                 for index, line in enumerate(trace) if line in guards]
    check([d["outcome"] for d in decisions] == outcomes, f"Wrong guard path for {method}")
    check(len(record["calls"]) == len(calls), f"Wrong call count for {method}")
    record["decisions"] = decisions
    record["decisions_evaluated"] = len(decisions)
    total = len(decisions)
    for call, expected_call in zip(record["calls"], calls):
        total += verify(call, expected_call)
    return total


def clean(raw, name, outcomes):
    return expected("clean_name", {"raw": raw}, name, outcomes)


def main():
    cases = (
        ("group-empty", ("", "  ", False), "Hello, World!", 7, (False, False, False), (
            clean("", "", (True,)), clean("  ", "", (True,)),
            expected("hello_many", {"names": []}, "Hello, World!", (True,), (
                expected("hello", {"name": "World"}, "Hello, World!", (False,)),)))),
        ("group-one-loud", ("  ", "  JEFF  ", True), "HELLO, JEFF!!!", 9, (False, True, True), (
            clean("  ", "", (True,)), clean("  JEFF  ", "Jeff", (False, True)),
            expected("hello_many", {"names": ["Jeff"]}, "Hello, Jeff!", (False, True), (
                expected("hello", {"name": "Jeff"}, "Hello, Jeff!", (False,)),)),
            expected("shout", {"text": "Hello, Jeff!"}, "HELLO, JEFF!!!"))),
        ("group-multiple", ("  Jeff  ", "ann", False), "Hello, Jeff and Ann!", 9, (True, True, False), (
            clean("  Jeff  ", "Jeff", (False, False)), clean("ann", "Ann", (False, True)),
            expected("hello_many", {"names": ["Jeff", "Ann"]}, "Hello, Jeff and Ann!", (False, False)))),
    )
    result = []
    for identifier, inputs, output, count, outcomes, calls in cases:
        traced, returned = trace_workflow(inputs)
        oracle = expected("greet_group", dict(zip(("primary", "secondary", "loud"), inputs)),
                          output, outcomes, calls)
        total = verify(traced, oracle)
        check(total == count and returned == output, f"Wrong workflow outcome for {identifier}")
        many = next(c for c in traced["calls"] if c["method"] == "hello_many")
        if many["calls"]:
            callee = many["calls"][0]
            names = many["bound_arguments"]["names"]
            callee["arguments_supplied"] = names[:1]
            callee["supplied_argument_count"] = min(len(names), 1)
            callee["name_binding_source"] = "explicit argument" if names else "default"
        result.append({"id": identifier, "total_decisions_evaluated": total, "trace": traced})
    print(json.dumps({"observations": result, "function": {"name":"greet_group",
                      "parameters":["primary","secondary","loud"], "default_loud":False}}))


if __name__ == "__main__":
    main()
