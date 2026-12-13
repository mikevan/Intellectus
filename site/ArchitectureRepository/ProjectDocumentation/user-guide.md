# Checking program behavior

A useful behavioral contract identifies the starting state, allowed actions and observable outcomes. Use it to decide whether a change preserves the behavior other software depends on.

## Specify a rule

In the [inventory application](get-started.md), a failed reservation leaves the order identifier available for reuse. A check that only counts remaining books misses this obligation.

| Step | Expected observation |
|---|---|
| Reserve the last three books for A | Available stock falls to zero |
| Request one book for B | The request fails and the ledger contains no B |
| Cancel A | All three books become available |
| Retry B | The request succeeds and leaves two books available |

## Change one condition

Start another process. Cancel A before the first request for B. Compare the order history with the first run. The two final balances agree, but only the first run contains a rejection. If callers depend on that response, the order of events belongs in the contract.

## Interpret the evidence

- A matching return value establishes agreement on that observation. Inspect state and effects separately.
- A counterexample identifies an input or sequence that contradicts a claim. Keep the smallest sequence that reproduces it.
- When evidence is missing, record what remains unknown. For example, a fresh process checks session reset. It cannot tell you how concurrent requests interact.

## Trace a discrepancy

Compare the expected outcome with the reference program first. Next inspect the recorded model. If a required condition is absent, examine the acquisition step. If the model contains the condition, check how the target program applies it.

[Compare a pair of programs](equivalence.md) · [Examine a failed prediction](workflows.md) · [Explore the proposed reconstruction protocol](round-trip.md)
