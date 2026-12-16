WBS 7.3 v1 | Public curriculum | 2026-12-15 | Windows 10 x64
From a new extraction run python -B verify.py with Python 3.10+ (tested 3.14.2).
No dependencies for replay. Expect 39 exact tuples, 12 tests, exit 0 and PASS WBS 7.3 public curriculum checks. The verifier prints a new results directory. Inspect the first difference in actual.json, then trace.json. For checksum failure, check the download before using the copy.

Read protocol.txt first. Start at families.json meal/keep. The meal/backup variant changes only backup. expected.json records the proposal, cost of waiting and next step in that order. Each variant inherits the full named parent's facts. No system sends a message, changes service, selects a rider or grants permission. This is a rule-based curriculum design exercise outside Karaf, with no runtime contract. No AI was trained or tested.
Source revision 339c20cc8291663015b9da286dc0791959f24ff1 plus all local sources in this archive. focus.py is the unchanged 7.2 v6 baseline. allocation.json is public.json from 1.3 v2. Check the public commitment counts only. The private roster and any answers stay outside this exercise. The three public families and all relatives are excluded from future unseen testing.
freeze.json covers the inputs and key before replay. methods.json covers the methods and freeze. Neither proves independent chronology. manifest.json covers the distributed files except itself. Record a new version for a correction.

Optional measurement on the original source checkout with coverage.py 7.13.1, Node 22.23.2 and the installed Understanding dependencies. Use a fresh directory for new outputs.
python -B -m coverage run --rcfile=coverage.ini test_curriculum.py
python -B -m coverage json --show-contexts -o new-coverage.json curriculum.py
node measure.cjs PATH_TO_CHECKOUT new-coverage.json
Only curriculum.py is measured. Excluded: the previously measured 7.2 baseline, fixtures, expectations, measurement, verification, replay orchestration and tests. Technical replay by Codex. No independent review or generalization claim.
