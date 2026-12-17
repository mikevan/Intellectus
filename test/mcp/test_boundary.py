from pathlib import Path
import subprocess
import sys
import unittest


class Boundary(unittest.TestCase):
    def test_standalone(self):
        proxy = Path(__file__).resolve().parents[2] / "src/IntellectusRuntime/mcp/mcp_proxy.py"
        result = subprocess.run([sys.executable, "-I", "-B", "-c", """
import runpy, sys
runpy.run_path(sys.argv[1])
for name in sys.modules:
    if name.startswith(("IntellectusRuntime.observation", "IntellectusRuntime.host")):
        raise AssertionError(name)
""", str(proxy)], capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
