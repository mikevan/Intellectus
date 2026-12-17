"""Run the WBS 1.1 suites plus current regression tests on the tracked build after npm ci in Understanding."""
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, INTELLECTUS_MONOREPO=str(ROOT.parent),
           INTELLECTUS_UNDERSTANDING=str(ROOT))


def run(*args, log=None):
    result = subprocess.run(args, cwd=ROOT, env=ENV, capture_output=True,
                            encoding="utf-8", errors="replace")
    output = result.stdout + result.stderr
    if log and os.environ.get("WBS_LOG_DIR"):
        (Path(os.environ["WBS_LOG_DIR"]) / log).write_text(output, encoding="utf8")
    if result.returncode:
        raise SystemExit(output or f"{args} failed ({result.returncode})")
    return output


def main():
    print("Python", sys.version.split()[0], "Node", run("node", "-v").strip())
    print(run("node", "node_modules/typescript/bin/tsc", "-v").strip())
    run("node", "../tools/project.cjs", "test", "tsc", "-p", "tsconfig.test.json")
    total = 0
    for suite, count in [
        ("out-test/test/**/*.test.js", 206),
        ("research/knowledge/*.test.mjs", 62),
        ("../test/qualification/bridge.test.mjs", 7),
        ("research/native-semantic/test_application_council.mjs", 2),
    ]:
        output = run("node", "--test", "--test-reporter=tap", suite, log=("core" if suite.startswith("out-test/") else Path(suite).parent.name) + ".tap")
        stats = dict(re.findall(r"^# (tests|pass) (\d+)$", output, re.M))
        if stats != {"tests": str(count), "pass": str(count)}:
            raise SystemExit(f"Baseline changed for {suite}\n{output}")
        total += count
        print(suite, count, "passed")
    for folder, pattern, count in [
        ("weekend-spikes", "test_flow_experience.py", 5),
        ("native-semantic", "test_compiler.py", 7),
    ]:
        output = run(sys.executable, "-B", "-m", "unittest", "discover", "-v",
                     "-s", "research/" + folder, "-p", pattern, log=pattern + ".log")
        if f"Ran {count} tests in " not in output or not output.strip().endswith("OK"):
            raise SystemExit(f"Baseline changed for {pattern}\n{output}")
        total += count
        print(pattern, count, "passed")
    print(total, "checks passed")


if __name__ == "__main__":
    main()
