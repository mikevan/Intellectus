# Controlled Inventory research protocol

## Baseline (completed)
An original six-flow reference application was implemented against a specification authored before implementation. The independent black-box verifier uses explicit expected outcomes and a separate cumulative-receipts/order-ledger oracle. It passed 1,518 checks across 15 fresh-process scenarios. These are finite tests, not a proof of correctness. The baseline is sealed by Freeze.json.

## Acquisition A1 — source-only
Provide the exact reference source to Colibri, not the specification, tests, expected answers, previous KeepSafe artifacts or the generated results of any other condition. Ask for observed semantics rather than source translation. Record the request, raw SSE, response, token use and time. Freeze the response before comparing individual claims with Control/Specification.md and executable witnesses. Score coverage, correctness, unsupported claims and contradictions separately. Retain unknowns. Do not automatically supplement acquisition with answers from the control.

## Acquisition A2 — behavior-only (future separate condition)
Expose the executable through a bounded observation interface without source or control answers; preserve trials and distinguish observations from inferred rules. Compare the acquired knowledge against the same control specification, explicitly noting which claims cannot be determined within the available observations.

## Expression and composition (future)
Only after dataset qualification, use independently verified acquired claims to generate a new program without original source, then evaluate against the frozen qualification suite. Introduce a new composition obligation in a separately specified condition with withheld independent cases. Do not silently repair the dataset or code using the control. Keep inference failures, format failures, knowledge failures and behavioral failures separate.

KeepSafe Correction-01 through Correction-08 remain unchanged as exploratory research; do not run further corrections in that branch as part of this protocol.
