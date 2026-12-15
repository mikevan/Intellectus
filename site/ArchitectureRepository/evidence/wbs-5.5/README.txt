WBS 5.5 v1 | Local design check | 2026-12-14 | Codex technical self-check
Baseline adbeb8f254fdfdcd5e0ecf421f9e067d7a21d62f plus the packaged sources.
Windows 10 build 19045 x64, Intel family 6 model 158, Python 3.14.2.
From a fresh extraction with Python 3.10+ run python verify.py
Expect PASS WBS 5.5 and exit 0. Each run writes a new wbs55-*/results folder.
Run python test_review.py for the five boundary tests. No third-party dependency
is required for either check. The original invocation was python experiment.py recorded.
See protocol.txt for the comparison, plan.json for source hash and ordered cases.
The six rows match the original CSV selection on case, scenario and hold in order.
Public inputs and expectations are project-authored. No inference, Java or Karaf run.

Optional engineering measurement for review.py only, excluding fixture, tests,
verification, instrumentation and documentation. Use Python coverage 7.13.1,
Node 22.23.2 and the baseline checkout with Understanding dependencies installed
(npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund).
Run from extraction, substituting the checkout path.
python -m coverage run --rcfile=coverage.ini test_review.py
python -m coverage json --show-contexts -o coverage.json review.py
node measure.cjs C:/path/to/review-source coverage.json
Compare the counts and per-test contexts to recorded/density.json. Times may vary.
Scoring uses the checkout's DeepTest engine, Python grammar and complexity scorer.
Declaration lines count toward coverage only. No production integration is measured.
