Public library reconstruction fixtures, version 1. Python 3.10+ standard library.
Extract into an empty folder. Run python verify.py or python verify.py F-renamed.
Each invocation checks all files and executes all cases. The optional ID prints one trace.
cases.json rows: mobile finish minute, exception, branch finish minute, retry finish or null.
expected.json is hand specified. Each party lists outcome:postcondition in call order.
Unmet party IDs are alphabetized. Compare recorded/flows.json with inputs.json by plan ID.
For prediction practice distribute only inputs.json. It contains preconditions, rules,
dependencies and calls. Predict the two ordered lists and unmet IDs for each plan.
All variants belong to one public demonstration family. Exclude from blind scoring.
