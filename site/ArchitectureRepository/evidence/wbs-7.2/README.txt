WBS 7.2 v1 | December 14, 2026 | Public design replay
Windows 10 build 19045 x64, Intel family 6 model 158, Python 3.14.2.
Codex technical self-review. Base 1d4ddb8950a390eee06f032850029a8f13664e59
plus uncommitted sources pinned by manifest.json. The 7.1 v2 scope.json,
examples.json and norms.py files are exact public copies.
Original command: python -B replay.py recorded
Run python verify.py from a fresh extraction with Python 3.10+.
Expect ten tests, OK and PASS WBS 7.2 policy checks (exit zero).
No external packages required. Compare wbs72-*/results with recorded/.
A changed manifest member fails integrity checks. Unknown profiles and
mismatched source hashes stop replay. Inspect trace.json for rule mismatches.
The archive version is distinct from profile versions v1 and v2.
pins.json maps each version and family to SHA-256 over compact sorted
ASCII JSON for the profile, scope, evidence and foundation. Digests check
consistency, not provenance of authority. No signature, permission,
trained model, private inputs or physical effects are involved.

Optional engineering measurement for policy.py only. Excludes the copied
7.1 validator, runner, tests, verification and reporting. Use coverage
7.13.1 and Node 22.23.2 with baseline dependencies installed by
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
from the checkout root. In the extracted folder run:
python -m coverage run --rcfile=coverage.ini test_policy.py
python -m coverage json --show-contexts -o coverage.json policy.py
node measure.cjs C:/path/to/review-source coverage.json
Compare per-test contexts and counts with recorded/density.json. This
uses the checkout's DeepTest Python grammar and complexity scorer.
