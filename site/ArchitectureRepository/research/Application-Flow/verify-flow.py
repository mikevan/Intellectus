"""Extract and independently trace the two paths of the Hello World fixture."""
import ast
import json
import runpy
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def analyze(path):
    source = path.read_text(encoding="utf-8")
    function = next(node for node in ast.parse(source).body
                    if isinstance(node, ast.FunctionDef) and node.name == "hello")
    body = function.body[1:] if ast.get_docstring(function) else function.body
    require(len(body) == 2 and isinstance(body[0], ast.If)
            and isinstance(body[1], ast.Return), "Unsupported hello body")
    decision, returned = body
    args = function.args
    require(len(args.args) == len(args.defaults) == 1, "Expected one defaulted parameter")
    parameter = args.args[0].arg
    default = ast.literal_eval(args.defaults[0])
    require(isinstance(decision.test, ast.UnaryOp) and isinstance(decision.test.op, ast.Not)
            and isinstance(decision.test.operand, ast.Name)
            and decision.test.operand.id == parameter and not decision.orelse
            and len(decision.body) == 1, "Unsupported decision")
    assignment = decision.body[0]
    require(isinstance(assignment, ast.Assign) and len(assignment.targets) == 1
            and isinstance(assignment.targets[0], ast.Name)
            and assignment.targets[0].id == parameter, "Unsupported assignment")
    predicate = ast.get_source_segment(source, decision.test)
    branch = {"line": decision.lineno, "predicate": predicate}
    return_step = {"operation": "return", "line": returned.lineno,
                   "expression": ast.get_source_segment(source, returned.value)}
    assign_step = {"operation": "assign", "line": assignment.lineno, "name": parameter,
                   "value": ast.literal_eval(assignment.value)}
    paths = [
        {"id": "hello-empty", "decisions_evaluated": 1, "decision": {**branch, "outcome": True},
         "operations": [assign_step, return_step]},
        {"id": "hello-nonempty", "decisions_evaluated": 1, "decision": {**branch, "outcome": False},
         "operations": [return_step]},
    ]

    hello = runpy.run_path(str(path))["hello"]
    examples = [
        (("",), paths[0], "Hello, World!"),
        (("Jeff",), paths[1], "Hello, Jeff!"),
        ((), paths[1], "Hello, World!"),
    ]
    observations = []
    for supplied, expected_path, expected_output in examples:
        seen = []
        entry = {}

        def trace(frame, event, _argument):
            if frame.f_code is not hello.__code__:
                return None
            if event == "call":
                entry.update(frame.f_locals)
            if event == "line":
                seen.append(frame.f_lineno)
            return trace

        sys.settrace(trace)
        try:
            value = hello(*supplied)
        finally:
            sys.settrace(None)
        expected_lines = [decision.lineno] + [step["line"] for step in expected_path["operations"]]
        bound = supplied[0] if supplied else default
        require(seen == expected_lines and value == expected_output and entry == {parameter: bound},
                f"Execution disagreed with expected path or output for {supplied!r}")
        observations.append({"arguments_supplied": supplied, "bound_at_entry": entry,
                             "path": expected_path["id"], "line_trace": seen,
                             "returned": value})
    return {"paths": paths, "function": {"name": function.name, "parameter": parameter,
                                         "default": default, "attributes": []},
            "observations": observations}


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1]))))
