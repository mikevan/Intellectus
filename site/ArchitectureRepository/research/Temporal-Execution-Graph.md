# Opt-in temporal execution graph — Witness and Intellectus

Decision date: November 29, 2026. Research director: Michael Van Geertruy. Extends the hierarchical semantic graph, TFO-3/TFO-4 and NSR-3/NSR-6. This is an active exploratory direction, not qualified general temporal or causal reasoning.

## Definition versus execution

A flow definition describes possible behavior; a flow execution is an identifiable occurrence. A primitive definition describes a kind of semantic action; an activity occurrence records its execution within a particular flow instance. Multiple occurrences may have the same activity type, overlap across flows, and share an observed resource. Temporal ordering within a flow is distinct from observed inter-flow order and causation.

| Observation | Meaning |
|---|---|
| Flow definition and execution ID | Different occurrences of the same flow retain distinct identities. |
| Activity type and execution ID | Distinguish action kind from the actual occurrence. |
| Parent activity | Observed nesting or propagated execution context; not proof of causation. |
| Start/end monotonic clock and sequence | Exact ordered event observations within one recorder/process. |
| Wall-time provenance | When recorded; not a trusted cross-process causal clock. |
| Resource identity | Explicitly labeled observed resource; same label does not prove conflict. |
| Before/after projection and outcome | Bounded observed state at selected boundaries and return/throw behavior. |
| Evidence | Raw Witness events and cryptographic digest for native graph provenance. |

Intervals are stored once, with precedence, intersection and containment derived on query rather than materializing every pair. Cross-flow activity overlap and same-type overlap are observational relationships. Causal, enabling, conflicting and synchronization claims require additional evidence. The execution graph is separate from the static flow/primitive hierarchy; both remain connected by semantic identities. Neither domain valid time nor knowledge transaction time is fully implemented yet.

## Witness integration and flag

Temporal recording is opt-in. The Python Witness hook is separate from the established boundary-equivalence records, and the MVS harness activates it only with --temporal. Default runs incur no temporal wrappers or trace files. Explicitly selected operations are observed; arbitrary arguments or secrets are not collected. Context-local nesting distinguishes threads and asynchronous tasks. Raw events capture start/end and bounded state observations; incomplete or invalid record streams cannot be promoted into valid intervals.

The NST1 native representation stores compact interval records in a single clock domain. It verifies named flow identity, return/throw, before/after projections and precedence against independently recorded observations. It can identify overlapping activities belonging to different flow executions and match their declared activity types and resource labels. It does not infer behavioral equivalence or causal conflict from overlap.

## Experimental comparison

Use the frozen MVS revision with the same benign sequential lifecycle and concurrent read-only workloads in fresh processes. Compare Witness off versus on using alternated paired execution, observational parity, elapsed duration, raw trace bytes, binary graph bytes, compilation and native query costs. Measure overlap in real observations; do not infer concurrent writes or universal thread-safety. Use a controlled synthetic overlap fixture to establish recorder identity semantics.

The narrative condition D reuses source-only flow and capability acquisition that reproduced byte for byte in the prior MVS comparison. It adds independently checked native temporal observations to condition C's identical hierarchy and scoped evidence. Evaluate the same previously frozen nine-claim rubric, preserving all errors and raw responses. Native verification qualifies selected observed relationships, not the full narrative or all MVS behavior.

## Exploratory MacBook Pro results (November 29)

Two sets of 20 paired MVS workloads reproduced behavioral parity with temporal capture on and off. In the first set, median elapsed overhead was 10.21 ms (median paired 19.99%); the repeated set using one restore definition for both success and rejection measured 8.57 ms (21.83%). The small fixture is intentionally short; these percentages are not application-wide or production overhead estimates. Each run recorded a median 140 events; the canonical-label run produced median 62,245 raw bytes and 7,917 native binary bytes. Distinct flow-instance overlaps were observed in all instrumented runs. Native verification passed 49/49 scoped flow identity, ordering, outcome and state projection checks, and detected a deliberately contradicted restoration claim.

Condition D preserved the correct observed restoration lifecycle and post-restore modified status. On the previously frozen nine-claim rubric, D had seven correct claims, zero contradicted claims and two omissions; C had seven correct, one contradicted and one omission. The additional temporal projection was supplied explicitly, so the result measures guided expression and preservation, not independent causal discovery. Formal TFO and NSR qualification remains pending. Raw experiment data are preserved locally and are not included in this public documentation update.

## Limitations

The current implementation is Python-first and opt-in, one recorder/process clock domain, not distributed causality, full resource lifecycle tracking or exhaustive application instrumentation. Timing measurements include observation overhead; state snapshots are explicitly bounded. Distinct activity types do not establish semantic equivalence; matching labels are a candidate grouping. The narrative remains an AI expression of qualified evidence, with separate assessment.
