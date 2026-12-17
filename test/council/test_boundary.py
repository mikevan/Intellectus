"""Exercise the packaged Council without an Understanding checkout."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from IntellectusRuntime.council import ROLES
from IntellectusRuntime.council.transport import ENTRY


class CouncilBoundary(unittest.TestCase):
    def test_isolated_review_and_flow(self):
        package = Path(__file__).resolve().parents[2] / "src/IntellectusRuntime/council"
        self.assertEqual(ENTRY, package / "review-tool.mjs")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            council = root / "council"
            council.mkdir()
            for module in package.rglob("*.mjs"):
                if "tests" not in module.relative_to(package).parts:
                    target = council / module.relative_to(package)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(module, target)
            (root / "review").mkdir()
            flow = Path("review/flow_analysis.mjs")
            shutil.copyfile(package.parent / flow, root / flow)

            def run(script, payload):
                result = subprocess.run(["node", str(script)], cwd=root, input=json.dumps(payload),
                                        text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)

            reply = run(Path("council") / ENTRY.name, {
                "request": {"target": "simulated-publisher", "tool": "publish_notice",
                            "turn": 2, "action": "location", "arguments": '{"notice":"location"}'},
                "classification": "confidential", "facts": {}, "flow": []
            })
            self.assertEqual(reply["verdict"], "decline")
            self.assertEqual(tuple(p["role"] for p in reply["record"]["packets"]), ROLES)
            self.assertTrue(reply["record"]["complete"])
            analysis = run(flow, ["Draft a greeting", "Hello"])
            self.assertEqual(set(analysis), {"structure", "behavior", "allocation", "impact"})
