"""Replay the frozen verifier with a separate request-field compatibility condition."""
import sys
from pathlib import Path

original = Path(__file__).with_name("verify-expression.py")
source = original.read_text(encoding="utf-8")
assert source.count('{"op": op, **data}') == 1
source = source.replace('{"op": op, **data}', '{"operation": op, **data}')
source = source.replace('"Verification.json"', '"Verification-Operation-Adapter.json"')
exec(compile(source, str(original), "exec"), {"__file__": str(original)})

