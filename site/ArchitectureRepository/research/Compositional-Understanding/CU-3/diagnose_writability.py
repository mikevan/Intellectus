import json
from pathlib import Path
import sys

runner = Path(__file__).with_name("run_cu3.py")
sys.path.insert(0, str(runner.parent))
source = runner.read_text(encoding="utf-8")
point = '        outcome = "failure"'
assert source.count(point) == 1
for writable in (False, True):
    intervention = (
        '        attributes = note.stat().st_file_attributes\n'
        '        commands.append({"intervention": "set writable" if writable else "observe only", '
        '"readonly_before": bool(attributes & 1)})\n'
        '        if writable:\n'
        '            note.chmod(0o666)\n'
    )
    namespace = {"__file__": str(runner), "writable": writable}
    exec(compile(source.replace(point, intervention + point), str(runner), "exec"), namespace)
    result = namespace["probe"]("MVS", "match")
    target = runner.parent / "Run-01" / ("Writable.json" if writable else "ReadOnly.json")
    with target.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
    print(target.name, result["observed"], result["matches"])
