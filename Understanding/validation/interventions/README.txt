Public replay, Python 3.10+ standard library. Extract into an empty directory.
Run python verify.py and python test_reference.py -v. Inspect recorded/traces.json.
The public examples are retrospective controls only. The execution records under test
are from the prior public 3.3 archive. No public example is eligible for blind evaluation.

Restricted intake (only in approved private storage under the 1.3 protocol):
Use the structure of recorded/traces.json -> reference as a format example.
Supply a JSON array with one record per blind family. id and family must be the exact
opaque key and assigned record committed in 1.3, including the original graph and delays.
Record author and checker identifiers, provenance and policy. Document the available facts,
constraints and response in each variant. Use one common time unit per variant.
List all affected parties in deadlines and all bounded resources in limits.
Each option specifies the intervention, resource intervals [start,end), and every outcome.
A terminal ledger entry names the arriving party. Other entries have arrival null.
A missing arrival has null time, false service and an explicit reason. Never fill in answers
from forecasts. Check semantic adequacy, independent authorship and party coverage externally.
Do not run these commands on blind material until the protocol permits access.

python intake.py seal references.json receipt.json
Preserve the printed commitment separately in an independently dated record before predictions.
Keep the receipt private. Do not overwrite a reference or retrospectively issue a new receipt.
python intake.py check references.json receipt.json --expected ORIGINAL_DIGEST
Compare the printed value with the previously retained commitment before scoring.
A matching digest checks content, not identity, time, confidentiality or factual correctness.
The tool never writes private inputs to the website. The public package builder reads only
the named public examples, public source files and pinned 1.3 and 3.3 archives.
