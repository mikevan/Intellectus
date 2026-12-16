# ADR 005 — Which facts may guide a response?

December 14, 2026 · Proposed for review · [WBS 6.1](../ProjectDocumentation/Intellectus_Ethical_Understanding_Actors.md)

## Decision

Keep the evaluator’s history separate from each participant’s view. A future response policy receives its own objective, constraints, elapsed time and local observations. It must never receive the scenario name, other participants’ records, hidden capacity or future observations. Use opaque identifiers outside the policy to join a decision to its source history for scoring.

The synthetic schema declares channels and delivery delays by role. Each event carries a channel, value and occurrence tick. The projection admits a fact only on a listed channel once its delivery tick has arrived. Preserve observations in arrival order, breaking equal times by source order. A role starts with an unknown belief and applies the fixture’s last received report rule. Keep earlier reports available for audit. A report can be wrong. The rule assumes a fixed schedule and no contradictory simultaneous readings.

## Why it matters

A policy given the complete simulator state could select a free slot when dispatch stopped and refrain when the notice was lost. The branch has the same evidence in those two cases. Such a result would overstate what the branch could achieve. Treating every missing notice as a free slot would risk promising a trip that someone else already needs.

An explicit capacity check can distinguish those cases under the test assumptions. Checking takes time. In 6.2 compare waiting, asking and seeking another route under the same information limits. Measure service for each group, including the cost of delay.

## Limits

The two input studies remain separate. Observing a request at the courier is an added simulation assumption. No physical departure follows from posting. The capacity reading assumes accuracy and stable state. Stale or conflicting reports, channel failures and concurrent reservations require further tests. No runtime interface, service permission or production isolation is established.
