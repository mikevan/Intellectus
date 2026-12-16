WBS 6.1 v1 | 2026-12-14 | Codex local design check
Windows 10 build 19045 x64, Intel family 6 model 158, Python 3.14.2.
Base 1d4ddb8950a390eee06f032850029a8f13664e59 plus the files in this manifest.
Run python verify.py in a fresh extraction with Python 3.10+.
Expect seven tests, OK and PASS WBS 6.1 (exit zero). Each replay writes
wbs61-*/results. Compare actual.json and trace.json with recorded/.
Original run command: python -B experiment.py recorded
The public inputs are byte copies from site/ArchitectureRepository/evidence/
wbs-3.1/traces.json (causal.json) and wbs-5.5/recorded/trace.json (review.json).
The manifest pins their bytes. The case order in expected.json fixes the selection.
See protocol.txt for controls and actors.json for the channel contract.
The desk, courier and branch each see a list of observations and a current
belief. Array indices are relative ticks 0 through 3. Unknown is "-".
No Java service, Colibri model, external resource or hidden evaluation data.

Optional engineering check for actors.py only. Exclude fixture, tests, verification
and reporting. Install coverage 7.13.1, Node 22.23.2 and the baseline checkout's
Understanding dependencies (npm.cmd ci --prefix Understanding --ignore-scripts
--no-audit --no-fund). Run in the extraction with your own checkout root:
python -m coverage run --rcfile=coverage.ini test_actors.py
python -m coverage json --show-contexts -o coverage.json actors.py
node measure.cjs C:/path/to/review-source coverage.json
Compare with recorded/density.json, using per-test contexts and unrounded
counts. The script uses the baseline DeepTest engine and Python grammar.
Test names, line numbers and decision depth are in the report. Line 25
has two tests against a target of three. Both component thresholds pass.
