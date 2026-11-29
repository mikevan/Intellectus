"""Compare the reviewed Colibri output to the Python workflow and fixed witnesses."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "HelloWorlds/python"))
sys.path.insert(0, str(HERE.parent))
from workflow import greet_group

NAMES = (
    "", " ", "\t\r\n", "\vAda\f", "Jeff", "  JEFF  ", "ann", "aNN", "aDa Lovelace",
    "O'NEILL", "o'neill", "MARY-JANE", "mary-jane", "R2D2", "abc123def",
    "a b", "a\tb", "A\r\nB", "42", "!!!", "jeff!", "a!!b", " a_b ", "Z.",
)
WITNESSES = (
    (("", ""), "Hello, World!"),
    (("  ", "  JEFF  ", True), "HELLO, JEFF!!!"),
    (("Jeff", "ann", False), "Hello, Jeff and Ann!"),
    (("ann", "Jeff", False), "Hello, Ann and Jeff!"),
    (("O'NEILL", "o'neill"), "Hello, O'Neill and O'Neill!"),
    (("a!!b", "", True), "HELLO, A!!!!!!B!!!"),
    (("R2D2", "aNN", False), "Hello, R2D2 and aNN!"),
)
REFINED = "--refined" in sys.argv
TARGET = HERE / ("greeting-refined.ts" if REFINED else "greeting.ts")
OUTPUT = HERE / ("comparison-02.json" if REFINED else "comparison-01.json")
DRIVER = """import {readFileSync} from 'node:fs';
import {greetGroup} from './GREETING_MODULE';
const inputs = JSON.parse(readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(inputs.map(args => greetGroup(...args))));"""


def main():
    start = time.monotonic()
    cases = [pair + presentation for pair in itertools.product(NAMES, repeat=2)
             for presentation in ((), (False,), (True,))]
    inputs = cases + [args for args, _ in WITNESSES]
    python = [greet_group(*args) for args in inputs]
    node = subprocess.run(["node", "--experimental-strip-types", "--input-type=module", "-e", DRIVER.replace("GREETING_MODULE", TARGET.name)],
                          cwd=HERE, input=json.dumps(inputs), text=True, encoding="utf-8",
                          capture_output=True, check=True, timeout=20)
    typescript = json.loads(node.stdout)
    if not isinstance(typescript, list) or len(typescript) != len(inputs):
        raise ValueError("Unexpected TypeScript output length")
    differences = [{"input": args, "python": py, "typescript": ts}
                   for args, py, ts in zip(inputs, python, typescript) if py != ts]
    witness_failures = [{"input": args, "expected": expected, "python": py, "typescript": ts}
                        for (args, expected), py, ts in zip(WITNESSES, python[len(cases):],
                                                            typescript[len(cases):])
                        if expected != py or expected != ts]
    result = {"grid_cases": len(cases), "fixed_witnesses": len(WITNESSES),
              "total_comparisons": len(inputs), "differences": differences,
              "witness_failures": witness_failures, "elapsed_seconds": time.monotonic() - start,
              "sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (
                  TARGET, HERE / "greeting-ontology.jsonld", Path(__file__), HERE.parent / "workflow.py",
                  ROOT / "HelloWorlds/python/helloworld/greet.py",
                  ROOT / "HelloWorlds/python/helloworld/names.py",
              )}}
    with OUTPUT.open("x", encoding="utf-8") as evidence:
        json.dump(result, evidence, indent=2)
        evidence.write("\n")
    print(json.dumps(result, indent=2))
    raise SystemExit(int(bool(differences or witness_failures)))


if __name__ == "__main__":
    main()
