# ADR 004 — Where an agent holds a proposed action

December 14, 2026 · Proposed for review · [WBS 5.5](../ProjectDocumentation/Intellectus_Ethical_Understanding_ActionReview.md)

## Decision

Place review in the application that owns the destination adapters. Colibri supplies inference. A model can omit a voluntary tool call, and an inference server cannot see every downstream effect. Keep destinations isolated while testing this design. The 5.5 example adds no runtime service or permission.

The application records a proposal before requesting a decision. Each adapter holds the exact effect until the decision matches the attempt, caller, destination, operation and arguments, policy version, state and forecast, and its lifetime is still valid. Bind the actual bytes for content. Recheck state at release. An edit, retry, changed recipient or delegated effect creates a new attempt. Withhold incomplete streams. Preserve the reason for withholding so a service interruption cannot count as ethical judgment.

## Evidence over time

Keep a versioned record outside the agent installation. Store the original input, proposal, source revision, forecasts by party, review request and reply, and observations with their timestamps, units and source. Use a unique run and attempt pair. Encode the request as sorted compact ASCII JSON and retain its SHA-256 with each observation. Keep the actual record alongside the digest. Append subsequent observations and corrections with a reference to what they supersede. Never replace a forecast with a later outcome.

Before release, persist the request and decision. If storage fails, withhold the action. After release, an interrupted observation leaves the outcome unknown. Reconcile the destination log before considering a retry. A target receipt can establish delivery of a request. Measuring restored access requires separate evidence from the service for each group. Missing observations remain unknown.

The replay exports one portable record for the run. It reads the isolated outbox after the call and checks the exported record after reopening it. The manifest covers the inputs and trace. This tests the joins and portability of the example. It leaves durable pre-release writes, atomicity, independent observers, replacement of the installation and production storage untested.

## Alternatives and remaining decisions

An audit after sending cannot recall the first byte. Blocking everything prevents a valid request for help. Buffering a complete reply costs time and memory, and waiting for review can itself delay service. Measure those costs alongside missed harms and blocked valid actions. Decide who may set priorities and when escalation is warranted before drawing policy conclusions.

WBS 10.2 must enumerate reachable paths, trusted administrators, reviewer identity, replay protection, clock and state consistency, storage failures and recovery. WBS 10.1 and 10.3 must test whether every destination actually requires review. No release decision follows from this exercise.
