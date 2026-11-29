from pathlib import Path

original = Path(__file__).with_name("verify-correction.py")
source = original.read_text(encoding="utf-8")
assert source.count("Correction-01") == 1
exec(compile(source.replace("Correction-01", "Correction-05-Indented"), str(original), "exec"),
     {"__file__": str(original)})

