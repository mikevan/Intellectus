"""Inventory literal CLI entry surfaces and parser registration decisions."""
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCES = {
    "KeepSafe": ROOT / "keepsafe/src/keepsafe/cli.py",
    "MVS": Path("C:/workspace/MVS/mvs/src/mvs/cli.py"),
}


def inventory(path):
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    entries = []
    for node in ast.walk(tree):
        if (not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute)
                or node.func.attr != "add_parser" or not node.args
                or not isinstance(node.args[0], ast.Constant)):
            continue
        aliases = next((ast.literal_eval(item.value) for item in node.keywords
                        if item.arg == "aliases"), [])
        entries.append({"name": node.args[0].value, "aliases": aliases, "line": node.lineno})
    return sorted(entries, key=lambda entry: entry["line"])


if __name__ == "__main__":
    print(json.dumps({subject: inventory(path) for subject, path in SOURCES.items()}, indent=2))


