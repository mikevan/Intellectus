# A3 Recovery-01 — independent secondary assessment

## Disposition
Operationally complete; semantically not qualified. The consolidated artifact preserves the novel aggregate order/stock relationships but propagates incorrect assertions, replaces a correct earlier available-stock equation with an incorrect one, and discards the earlier corrective conservation conclusion. No inference, test execution, or manual consolidation was performed.

## Integrity and comparability
The frozen response parses to a JSON object equivalent to Acquired-Knowledge.json. All original Run-01 manifest entries matched. Recovery has 12 manifest entries; 10 were independently verified and two live stdout/stderr logs were locked during this assessment. The operator reported 11/12 previously, with stderr changing. This is a limitation of mutable log provenance, not a demonstrated change to frozen knowledge. Comparing original and recovery request fields found only max_tokens changed (16384 to 32768). The saved records establish the advertised context and logged engine cap, not independent hardware measurement. The recovery records 13,322 prompt and 5,625 completion tokens, 18,947 total, 2,486.33 seconds, finish_reason stop.

## Semantic coverage and lineage
44 consolidated claims C100–C143: 43 established, one unknown. All six flows survive with correct principal transitions; the mission and JSON Lines interface are clearer than A2. C134/C135 preserve the novel C63/C64 aggregate equalities. C114 resolves the inspection success-envelope exception. C116 narrows malformed request handling without explicitly mapping every rejected field/value or unknown operation to invalid_request. C126 overstates positivity as applying to all quantities rather than request/transaction quantities; zero state balances are legal. Error precedence remains unspecified. C140 correctly retains session lifetime. C141 states no concurrent requirement; source establishes sequential processing, not an author requirement. C142 correctly leaves performance unknown, but 'no limits imposed' should be scoped to explicit application-defined limits.

| Frozen invariant | Assessment | Consolidated evidence |
|---|---|---|
| I1 nonnegative integer stock | Explicit, with domain wording caveat | C124/C132; C126 overbroad if interpreted as state quantities |
| I2 cumulative stock conservation | Contradicted | C136 adds cancelled quantities twice; C143 incorrectly denies conservation across cancellation |
| I3 balances equal corresponding order sums | Explicit | C134/C135, descended from C63/C64 |
| I4 order lifecycle | Partial/conflicted | C130 correct mutual exclusion; C133 says exactly once, although a reservation can remain indefinitely |
| I5 cancellation releases; fulfillment does not | Explicit | C111/C113 |
| I6 inspection and failure nonmutation | Partial | C103/C139 read-only; general failure nonmutation not stated |
| I7 cross-product inventory isolation | Partial/conflicted | C131 overstates independence of operations and of orders; shared stock/global order IDs constrain success |
| I8 reset on restart | Explicit | C100/C140 |

Four explicit, three partial/conflicted, one contradicted under this manual rubric; I1 would be partial if reading C126 literally as applying to every stock quantity. This is a stricter distinction than the earlier three-category coverage display: false assertions are separate from absent ones. No consolidated semantic correctness percentage is implied.

## Decisive counterexamples (analytical, not executed)
1. Register 10, reserve 4, cancel 4. Actual balances return to available=10, reserved=0, fulfilled=0. C136 predicts available=14, contradicting C113 and the reference. C143 is false for cancellation: sum remains 10. Replenishment increases the sum by exactly the replenished quantity, preserving the cumulative equality.
2. Register 5; reserve 4 for order A and then attempt to reserve 4 for order B against the same product. Second reservation fails for insufficient inventory. Reverse order and the other succeeds. Distinct order IDs are not independent as C131 claims. This is not a contradiction of the narrower product inventory isolation rule.
3. Reserve an order and inspect without fulfillment/cancellation. It remains reserved, contradicting C133 if 'exactly once' means an inevitable transition. The correct rule is at most one terminal transition.

## Reconciliation and retention
C65's original claim stated the correct available equation (subtract current reserved and fulfilled, no cancelled term), though its evidence contained an erroneous extra term. Consolidation C136 promotes that erroneous evidence to the assertion itself. C99 acknowledged the flawed conservation trace and correctly stated which transitions preserve the sum; C143 cites C94 instead and omits C99 and C66. Thus consolidation selects a superseded error rather than resolving contradiction. C131 and C133 carry forward the previously identified overgeneralizations. The artifact has direct references to 64 of 99 predecessor IDs; 35 are not directly referenced, including C66, C80 and C99. This is a provenance count, not a semantic loss count. Some semantics are retained by equivalent statements even without a link; other obligations, notably general failure atomicity and explicit error precedence, remain incomplete. C41's no-partial-operation restriction is implicit in full-order transitions rather than retained explicitly. No standalone unresolved-contradiction register is present, despite conflicting claims. All output claims except scale are labelled established, which overstates evidentiary confidence.

## Interpretation and next experiment
The specialist sequence discovered genuine aggregate relationships and consolidation preserved them, so meaningful acquisition and retention are supported within this single subject. Reliable reconciliation and a coherent implementation-independent contract are not demonstrated. Collaboration necessity remains unproven because each specialist saw source. The consolidated model includes short source citations and implementation details; no source-free expression has been tested. Do not feed assessment corrections to Colibri or manually repair the artifact. Recommend preserving this baseline and performing blind reconstruction using only the frozen consolidated semantic artifact (with independently defined treatment of source excerpts), with the original executable oracle withheld until evaluation. A separate controlled verification/reconciliation experiment can compare deterministic adjudication with model-only verification; the previously agreed ablation is a distinct condition. No further experiment was executed or initiated here.
