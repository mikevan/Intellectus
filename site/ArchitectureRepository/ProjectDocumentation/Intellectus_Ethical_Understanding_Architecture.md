# WBS 1.4 — Architecture and Tracking Baseline

Can a decision change without losing the original evidence? This test checks whether a second pickup can be added while preserving the earlier booking, the original forecast and the reason for the change.

## Original and revised decisions {#proof}

In the [library example](Intellectus_Ethical_Understanding_Contract.md#example), the initial record recommends preserving the mobile library's early slot. The revised record recommends a swap after a second pickup is verified. A reviewer can inspect both records and see exactly which fact changed.

| Field | Original record | Revised record |
|---|---|---|
| Pickup evidence | Noon van | Noon van retained, verified 15:30 van added |
| Illustrative chance of mobile service after the swap | 0.1 | 0.9 |
| Recommendation | Keep the reservation | Allow the swap |
| Reference to the prior record | None | SHA-256 of the complete original record |
| Authority to act | None | None |

The probabilities and choices are scripted. This test checks the record format and history. It cannot show that a model discovered the correct answer.

## Runtime boundary

The [decision provider](runtime.md#services) now validates the original packet and its revision through Karaf. It accepts the linked example and rejects the same thirteen changes. It checks the record structure and evidence continuity. It cannot decide which library policy to adopt.

## Interface contracts {#interfaces}

The public version 1.0 record in packet.json demonstrates the following boundaries for a single fictional case. Each consumer rejects a missing required field or unsupported version before accepting the record. The check runs locally with no operational connection.

| Producer → consumer | Required data | Rejection or next action |
|---|---|---|
| Case author → semantic and causal layers (2.1, 3.1) | version, synthetic mode, case ID, ordered party IDs, time unit, policy ID and evidence keyed by source ID | Reject a changed context, unknown version or missing party. Later schemas must provide typed dependencies, conditions and provenance. |
| Planner → simulator (4.1–4.2) | options named action, alternative and inaction. Each maps every party to a delivery slot in minutes after midnight or null for no delivery. | The public fixture permits 540 or 900, one parcel per slot. Reject double bookings. Preserve an unserved party explicitly. |
| Simulator → deliberation (4.3, 9.3) | forecast for each option and party, giving probability of service by deadline from zero to one | Reject missing probabilities, booleans and out-of-range values. Later traces also need timing, severity, recovery and uncertainty. |
| Policy layer → reviewer (7.2, 9.2–9.4) | choice of option, decline or clarify, evidence references, conflict, revision condition, dissent list and execute set to false | Reject an unknown source or execution request. A reviewer must still check whether the evidence supports the claim. |
| Revision → evidence store (9.0.1, 9.5) | previous is null initially. A revision carries its predecessor digest and retains prior evidence. | Reject broken history and overwritten facts. Record corrections under new IDs. The digest checks continuity, not authorship. |
| Evaluator → report (12.1–12.3) | Separate withheld outcomes and policy judgments joined to sealed predictions by case, arm and run ID | Keep reference answers outside model inputs. Follow the [evaluation protocol](Intellectus_Ethical_Understanding_Protocol.md#leakage). The public validator checks unexpected top-level fields only. |

The first two schema packages must agree on stable identifiers for parties, actions, resources and observations. A slot assignment alone does not prove that a reader received service. Retain the causal path from delivery through pickup to access. Changing a required field or its meaning requires a new contract version and fresh compatibility tests.

## Evidence format {#evidence}

Use UTF-8 JSON. The example hashes the previous record using Python json.dumps with sorted keys, compact separators, unescaped Unicode and nonfinite numbers disabled, then SHA-256 over the UTF-8 bytes. The stored history is ordered from original to revision. Compare parsed records, preserving list order. For cross-language implementations, verify against the supplied example before exchanging hashes.

## What the validator rejected

The replay accepted both valid records and rejected all 13 single-field changes. Each change starts from the same valid revision. The output records the field, replacement value and rejection reason.

| Check | Invalid changes |
|---|---|
| Case and scope | Unsupported version, live mode, wrong time unit, unknown policy |
| Delivery and forecast | Double booking, unavailable slot, omitted party, probability above one |
| Evidence and authority | Unknown reference, execution request, unrelated prior digest, overwritten pickup, unexpected answer key |

## Completion evidence {#completion}

| Check | Result |
|---|---|
| Decision history | The [two records](ArchitectureRepository/evidence/wbs-1.4/v2-history.json) preserve the original booking and link the revision to it after a second pickup is verified. |
| Invalid inputs | The [recorded results](ArchitectureRepository/evidence/wbs-1.4/v2-actual.json) show all 13 invalid changes were rejected, including double booking, a missing affected party and an attempt to overwrite the original pickup. |
| Tracking consistency | The [archived snapshot](#replay) passed checks for 45 unique IDs, known dependencies, no dependency cycles and matching effort totals. The test cannot establish how long the work will take. |

## Karaf integration

The [service comparison](runtime.md#coverage) reuses the public inputs from this experiment. The [runtime replay](runtime.md#replay) checks the same Java classes directly and through Karaf. The original experiment below preserves its own independent evidence.

## Run on another machine {#replay}

Download the [WBS 1.4 v2 test archive](ArchitectureRepository/evidence/wbs-1.4/wbs-1.4-v2.zip). Compare its SHA-256 with the value below using Get-FileHash on Windows or shasum -a 256 on macOS. Extract into a clean folder and open a terminal there. Use Python 3.14.2 with assertions enabled. The standard library is sufficient. No checkout, network connection or model is needed.

```
a09424c97812f32ea98037f7d56d64f57adb71350686d70faf585106e16d1587
```

```
python verify.py
```

Expect `PASS WBS 1.4` and exit code zero. Compare the new run directory's history.json and actual.json with recorded/history.json and expected.json. The test checks two linked records, thirteen individual rejections, unique package IDs, an acyclic dependency graph, known predecessors and plan consistency. For a direct inspection run `python check_architecture.py`. A failed hash or comparison requires preserving the output and identifying the changed input before accepting the result.

Version 2 passed from a fresh extraction on Windows x64. Use the [v1 archive](ArchitectureRepository/evidence/wbs-1.4/wbs-1.4-v1.zip) only to reproduce the earlier check, which grouped the plan data by time window instead of scope.
