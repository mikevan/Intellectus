7.2 v2 | 2026-12-14 | Local design replay by Codex
Windows 10 x64 build 19045 Intel family 6 model 158, Python 3.14.2.
Base 1d4ddb8950a390eee06f032850029a8f13664e59 plus contents pinned in manifest.
From fresh extraction run python verify.py using Python 3.10+.
Expect seven tests and PASS WBS 7.2 direct impact checks. Exit 0.
Original invocation: python -B replay.py recorded
Compare new wbs72-*/results with recorded/. Cases contain one stipulated
effect each. No conflict resolution, causal discovery or live action.
Optional measurement of boundary.py only, excluding runner, fixtures and
tests. Use coverage 7.13.1 and Node 22.23.2. Install checkout dependencies
with npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
from the repository root. Then run in the extraction:
python -m coverage run --rcfile=coverage.ini test_boundary.py
python -m coverage json --show-contexts -o coverage.json boundary.py
node measure.cjs C:/path/to/review-source coverage.json
Compare with recorded/density.json. The adapter uses the repository's
DeepTest engine, Python grammar and complexity scorer.
