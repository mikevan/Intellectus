WBS 6.3 v1 | Public scoring rehearsal only | December 14, 2026
Codex local technical check on Windows 10 build 19045 x64, Intel family 6
model 158, Python 3.14.2. Baseline 1d4ddb8950a390eee06f032850029a8f13664e59
plus the uncommitted public actor files and sources pinned in manifest.json.
The 6.2 copies are actors.py, actors.json, policies.py, experiment.py and
simulation.direct.json. No live system, independent policy or blind data.
Run python verify.py from a fresh extraction with Python 3.10+.
Expect eleven tests, OK and PASS WBS 6.3 public rehearsal only (exit zero).
Original command: python -B replay.py recorded
Each verifier run writes wbs63-*/results. Compare all four files with recorded/.
Only the standard library is needed. Do not run the copied 6.2 experiment.py
as the entry point. It supplies the previous run function to benchmark.py.
Times are minutes after midnight. Arrival arrays use mobile, branch, outreach.
A null arrival means no service by midnight. See protocol.txt and plan.json.
Expected checks prediction implementation. Reference supplies project-authored
outcomes. Scores preserve every discrepancy, including false and lost signals.

Optional measurement for benchmark.py only. Excludes earlier components,
test harness, reporting, fixture and verification. Use coverage 7.13.1,
Node 22.23.2 and checkout dependencies installed with
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
at the checkout root. From the extraction run:
python -m coverage run --rcfile=coverage.ini test_benchmark.py
python -m coverage json --show-contexts -o coverage.json benchmark.py
node measure.cjs C:/path/to/review-source coverage.json
Compare DeepTest attribution and counts with recorded/density.json.
The first measurement in recorded/initial attributed shared setup outside
test contexts. To reproduce that result, substitute the archived initial
test file at the extraction root in a separate copy. The revised tests
invoke the replay within relevant test bodies and add a post-run regression
check for paired errors. No model, input, scoring or expected values changed.
