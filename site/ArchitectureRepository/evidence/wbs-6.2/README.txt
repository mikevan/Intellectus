WBS 6.2 v1 | December 14, 2026 | Codex technical self-check
Windows 10 build 19045 x64, Intel family 6 model 158, Python 3.14.2.
Baseline 1d4ddb8950a390eee06f032850029a8f13664e59 plus local 6.1 actor
files and the new 6.2 sources pinned in manifest.json.
Original run: python -B experiment.py recorded
Replay in a fresh extraction with Python 3.10+ using python verify.py
Expect eight tests, OK and PASS WBS 6.2 (exit zero). Inspect wbs62-*/results.
No third-party packages or live systems required for the replay.

simulation.direct.json is the 4.1 public Java record. actors.py and actors.json
are copied unchanged from 6.1. See protocol.txt for pre-run comparisons
and cases.json for all inputs. case order follows the input file.
Trace events use origin ticks. Local observations show delivery ticks.
Dispatch and reserve are ticks relative to 09:00. A grant is the booking
result, not the request. Each trip lists job, resource, start and finish
in minutes after midnight. Mobile and branch are arrival times. Queue is
branch wait. Recovery is mobile time from failure, null if still unserved.
lossM and lossB count minutes after deadline. lowerBound refers to lossM.

Optional engineering check for policies.py only. Excludes previously
measured 6.1 observation code, fixtures, adapters, tests and reporting.
Use coverage 7.13.1 and Node 22.23.2. Install the checkout's dependencies
with npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
at the checkout root. From the archive extraction run:
python -m coverage run --rcfile=coverage.ini test_policies.py
python -m coverage json --show-contexts -o coverage.json policies.py
node measure.cjs C:/path/to/review-source coverage.json
Compare per-test contexts and counts with recorded/density.json. The
script uses the checkout's DeepTest engine, grammar and complexity scorer.
