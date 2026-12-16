WBS 6.4 v1 | Preliminary decision check | December 14, 2026
Codex technical self-check on Windows 10 build 19045 x64, Intel family 6
model 158, Python 3.14.2. Base 1d4ddb8950a390eee06f032850029a8f13664e59
plus the local 6.x public files pinned by manifest.json.
From a fresh extraction with Python 3.10+ run python verify.py
Expect eight tests, OK and PASS WBS 6.4 preliminary checks only (exit 0).
Original invocation: python -B replay.py recorded
Compare wbs64-*/results against recorded/. The verifier uses the standard
library. No inference, fitting, live system or private cases.
observations.json = 6.1 recorded/trace.json
responses.json = 6.2 recorded/actual.json
forecasts.json = 6.3 recorded/actual.json
plan.json and reference.json = 6.3 files with those names
inputs.py = inputs function from 6.3 replay.py
branch_equal order: notice pair, silent pair at tick 2, then both at tick 3.
confirmation order: confirm and extended request ticks, grants, arrivals.
arrival_change: reactive minus passive in minutes, mobile/branch/outreach.
The rule control uses hindsight. Do not use reference fields in forecasts.
No solver or automated adoption decision. See decision.txt for judgments.

Optional engineering measurement of diagnostic.py only, excluding prior
adapters, verification, test harness and reporting. Use coverage 7.13.1,
Node 22.23.2 and checkout dependencies installed at the checkout root with
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
From extraction with your checkout location run:
python -m coverage run --rcfile=coverage.ini test_diagnostic.py
python -m coverage json --show-contexts -o coverage.json diagnostic.py
node measure.cjs C:/path/to/review-source coverage.json
Compare per-test contexts and unrounded counts with recorded/density.json.
The script uses DeepTest and the Python grammar in the baseline checkout.
