7.4 v2 | Regression and latency | 2026-12-15 | Windows 10 x64
Python 3.14.2 used locally. Replay with Python 3.10+ from a fresh extraction:
python -B verify.py
Expected: 18 tests, 115 matching decisions, seven corrections, exit 0 and PASS WBS 7.4 revision checks. Compare recorded/trace.json before and after if a case differs. Integrity failures should prompt a new download. The earlier independent review requirement remains open.
To repeat the timing experiment, run python -B benchmark.py new-run using an unused destination. Compare new-run/summary.json with timings/summary.json. Timer values will vary. Timings in nanoseconds. Divide by 1000 for microseconds. The verifier recomputes summary statistics from the supplied samples without requiring fresh times to match. No performance threshold was imposed.
Source 339c20cc8291663015b9da286dc0791959f24ff1 plus working snapshots. See protocol.txt for exact v1 SHA, paired design and assumptions. freeze.json records inputs and prior code. manifest.json records the shipped sources, data, outputs, raw timings and tests. Project author and technical replay: Codex. No independent replication, model or live service.
Current entry point policy.run(key, facts). Supply the full, current snapshot on every call. For the school, the first and second replies and acceptance fields belong to the requester and respondent respectively. Optional firstBoundary and secondBoundary can tighten the shared boundary. Supply each additional participant in additional as an object with reply, accepted and boundary. people must equal the total. The caller must report all changes and supply specific permission tied to the current purpose and audience. A complete, accurately bound snapshot is a precondition. There is no identity lookup, storage or execution layer.
Optional coverage measurement with coverage.py 7.13.1, Node 22.23.2 and the original checkout's installed Understanding dependencies:
python -B -m coverage run --rcfile=coverage.ini test_policy.py
python -B -m coverage json --show-contexts -o new-coverage.json policy.py
node measure.cjs PATH_TO_CHECKOUT new-coverage.json
Coverage and density cover policy.py only. Excluded: reused v1 modules, regression harness, tests, timing harness, fixture preparation, verification and measurement tools.
