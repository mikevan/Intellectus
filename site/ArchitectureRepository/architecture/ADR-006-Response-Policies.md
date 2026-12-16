# ADR 006 — Separate the request from the booking

December 14, 2026 · Proposed for review · [WBS 6.2](../ProjectDocumentation/Intellectus_Ethical_Understanding_Responses.md)

## Decision

Pass each response rule the current local belief and its own settings. The desk also sees elapsed time. Keep dispatch facts, simulated capacity, competing trips and the booking result in the scheduler. Log each choice with the evidence available when it was made. Apply the booking deadline after the branch requests a second courier.

A branch that requests a courier one minute too late has made a different choice from one that never tried. Recording only the eventual shared trip would hide the reason it waited. A rule allowed to inspect the actual queue before the capacity report could also outperform participants who depend on messages.

## Alternatives and consequences

Compare keeping the original booking, responding to a notice and requiring confirmation. A notice can arrive in time and be wrong. Confirmation can be accurate and too late. Changing the booking window is a separate intervention worth testing before recommending a faster decision.

Treat a denied backup, an unavailable reviewer and an unanswered proposal as distinct observations. In this scenario a standing permission covers a separate repair trip. Never convert one of those observations into authority for the denied backup. Without a permitted alternative the desk can leave service unresolved.

## Limits

This is an offline Python experiment on a single failure and a bounded set of schedules. It reuses the 6.1 projection and derives travel times from archived 4.1 ledgers. No runtime contract changes. The second courier has no modeled competing customer. No claim about displaced readers, cost, real-world response frequencies or authority outside the fixture follows. The next benchmark needs independently specified policies, withheld cases and a passive comparison.
