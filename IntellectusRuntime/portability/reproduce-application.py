"""Run portable package inspection and the frozen CU-1 smoke obligations."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("subject", choices=("KeepSafe", "MVS"))
parser.add_argument("output", type=Path)
parser.add_argument("--package", type=Path, help="Python src-layout checkout or unpacked source distribution")
parser.add_argument("--node", default="node")
args = parser.parse_args()
package = args.package or (ROOT / "keepsafe" if args.subject == "KeepSafe" else None)
if package is None:
    parser.error("MVS requires an explicit --package path")
package = package.resolve(strict=True)
if args.subject == "KeepSafe" and not args.package:
    # Recreate the archived src-layout interface without changing the historical adapter.
    import shutil
    package = args.output.resolve() / "package"
folder = args.output.resolve()
folder.mkdir()
if args.subject == "KeepSafe" and not args.package:
    shutil.copytree(ROOT / "src/keepsafe", package / "src/keepsafe", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(ROOT / "keepsafe/pyproject.toml", package / "pyproject.toml")
subprocess.run([args.node, str(ROOT / "IntellectusRuntime/investigation/inspect-python.mjs"),
                str(package), sys.executable, str(folder / "Structural.json")], check=True)

archive = ROOT / "site/ArchitectureRepository/research/Compositional-Understanding"
sys.path.insert(0, str(archive))
from acquire import acquire, SOURCES
import acquire as acquisition
from oracle import evaluate

SOURCES[args.subject] = package / "src"
case = ("portable-smoke", "sample\n", "updated\n", "addition\n", "intact")
# The historical adapter writes its temporary fixtures under its ROOT. Supply an
# isolated run root while preserving the archived adapter and its flow.
with tempfile.TemporaryDirectory(dir=folder, prefix="fixture-") as temporary:
    acquisition.ROOT = Path(temporary)
    (acquisition.ROOT / ".git/cu1-research").mkdir(parents=True)
    observed = acquire(args.subject, case, None)
checks = evaluate(observed, case)
(folder / "Behavioral.json").write_text(json.dumps({
    "subject": args.subject, "package": str(package), "checks": checks, "observed": observed,
}, indent=2), encoding="utf-8")
print(f"{args.subject}: {sum(checks.values())}/{len(checks)}")
sys.exit(not all(checks.values()))

