WBS 7.1 v2 | Public synthetic examples | December 14, 2026
Codex local technical check on Windows 10 build 19045 x64, Intel family 6
model 158, Python 3.14.2. Base 1d4ddb8950a390eee06f032850029a8f13664e59
plus 6.3 public schedules and local 7.1 sources pinned by manifest.json.
The inputs library.json and plan.json are unchanged 6.3 recorded/actual.json
and plan.json. All judgments were written for this exercise by the project.
No model, live system, private data, blind evaluation or training.
From an empty extraction with Python 3.10+ run python verify.py
Expect thirteen tests, OK and PASS WBS 7.1 representation checks (exit zero).
Original command: python -B replay.py recorded
Compare new wbs71-*/results with recorded/. No dependency installation
is necessary for the replay. See schema.txt for the contract and limits.

Optional measurement of norms.py only. Excludes tests, verification,
fixtures and reporting. Use coverage 7.13.1, Node 22.23.2 and the checkout
dependencies installed from the root with
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
From the extraction with the checkout location run:
python -m coverage run --rcfile=coverage.ini test_norms.py
python -m coverage json --show-contexts -o coverage.json norms.py
node measure.cjs C:/path/to/review-source coverage.json
Compare the DeepTest counts and test contexts with recorded/density.json.
The adapter uses the checkout's Python grammar and complexity scorer.


Version 2 correction. In v1 removing unregistered from both the roster and
the considerations passed validate() in memory despite the source count.
The archive hash and full expected comparison remained separate controls.
In v2 require both integer population fields in E1 to have perspectives.
This closed fixture treats all integer evidence fields in E1 as population
counts. Any new field of that kind requires review. Reject matched omissions
of either group, missing count fields and new counts. No changes to scope,
examples, forecasts or expected values. These post-run regression tests do
not demonstrate discovery of people absent from the source itself.
