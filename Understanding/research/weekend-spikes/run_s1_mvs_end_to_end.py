"""Fresh Witness-first MVS acquisition and matched S1 comparison; no scoring."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

from run_s1_comparison import BASE, save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("subject", type=Path)
    p.add_argument("heldout", type=Path, help="Previous frozen case/reference packet only")
    p.add_argument("output", type=Path)
    a = p.parse_args()
    source, old, run = (x.resolve() for x in (a.subject, a.heldout, a.output))
    health = json.load(urllib.request.urlopen(BASE + "/health", timeout=10))
    if health.get("context_tokens") != 32768 or any(health["scheduler"].get(k) for k in ("active", "queued")):
        raise RuntimeError("Require idle Colibri with existing 32768 context")
    if not (source / "src/mvs").is_dir():
        raise RuntimeError("Missing MVS subject")
    for binary in ("temporal-inspect", "hierarchy-inspect"):
        if not (ROOT / ".intellectus-local/NSR/build" / binary).is_file():
            raise RuntimeError("Missing native inspector: " + binary)
    if not shutil.which("node"):
        raise RuntimeError("Node missing; source environment.sh")
    prior = json.loads((old / "Freeze.json").read_text())
    revision = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    if revision != prior["subject_revision"]:
        raise RuntimeError("Subject revision differs from reference fixture")
    if subprocess.check_output(["git", "-C", str(source), "status", "--porcelain"], text=True).strip():
        raise RuntimeError("Subject checkout is not clean")
    cases = old / "acquisition/Prediction-Cases.json"
    reference = old / "assessment/Reference-Execution.json"
    for f in (cases, reference):
        if sha(f) != prior["sha256"][str(f)]:
            raise RuntimeError("Frozen case or reference changed: " + str(f))
    run.mkdir(parents=True, exist_ok=False)
    packet = run / "comparison-packet"
    inputs = packet / "acquisition"
    assessment = packet / "assessment"
    inputs.mkdir(parents=True)
    assessment.mkdir()
    shutil.copyfile(cases, inputs / cases.name)
    shutil.copyfile(reference, assessment / reference.name)
    save(run / "Protocol.json", {"subject_revision": revision, "health": health,
         "fresh_acquisition": True, "prior_semantic_artifacts_used": False,
         "heldout_reused": True, "cases_sha256": sha(cases), "reference_sha256": sha(reference),
         "assessment": "Independent assessment pending; no scoring by runner"})
    fresh = run / "fresh-acquisition"
    print("Fresh Witness-first acquisition started", flush=True)
    subprocess.run([sys.executable, "-B", str(HERE.parent / "native-semantic/run_integrated_mvs.py"),
                    str(source), str(fresh)], check=True, cwd=ROOT)
    for src, dst in (("Conceptual-Exchange.json", "Acquired-Flows.json"),
                     ("Domain-Exchange.json", "Acquired-Capabilities.json"),
                     ("Verified-Lifecycle-Projection.json", "Discovery-Observations.json")):
        shutil.copyfile(fresh / src, inputs / dst)
    files = list(inputs.glob("*.json")) + list(assessment.glob("*.json"))
    save(packet / "Freeze.json", {"sha256": {str(f): sha(f) for f in files},
         "fresh_acquisition": str(fresh), "subject_revision": revision})
    print("Fresh acquisition complete; matched A/B comparison starting", flush=True)
    subprocess.run([sys.executable, "-B", str(HERE / "run_s1_mvs_comparison.py"),
                    str(inputs), str(run / "comparison")], check=True, cwd=ROOT)
    print("End-to-end execution complete; independent assessment pending.", flush=True)

if __name__ == "__main__":
    main()
