# Cross-language reconstruction

If an AI learns how actions affect others, it should be able to predict the consequences of a new sequence. Rebuilding software gives us a way to test that knowledge. Each missing rule can change something we can observe, such as whether an order succeeds.

## From translation to reconstruction

In [RT-1](rt-1.md), a deterministic translator carried a Python decision tree into TypeScript and back. The programs agreed on all 40,004 cases. Even a redundant check survived. Copying the structure preserved the answers without revealing which decisions mattered.

The next experiment asks whether a system can recover those decisions from interacting behavioral flows. The [inventory study](ArchitectureRepository/research/Controlled-Inventory/Control/A1-Assessment.md) identified all six operations in the Python application. The proposed two-pass test asks how much of their meaning survives when we give each generator only the model.

Two inventory applications can agree on how many books remain and disagree about who owns a reservation. How can we tell if a reconstructed application preserves the rules people depend on?

## Follow the same order through time

Register ten books. Reserve three for order A. Attempt to reserve eight for B. Then fulfill A and try to cancel it.

| Event | Available | Reserved | Fulfilled | Order A |
|---|---|---|---|---|
| Register stock | 10 | 0 | 0 | Absent |
| Reserve A | 7 | 3 | 0 | Reserved |
| Reject B | 7 | 3 | 0 | Reserved |
| Fulfill A | 7 | 0 | 3 | Fulfilled |
| Reject cancellation | 7 | 0 | 3 | Fulfilled |

These are expected outcomes from the [control specification](ArchitectureRepository/research/Controlled-Inventory/Control/Specification.md). A broken implementation can report seven available after the reservation and immediately mark A fulfilled. Inspecting the order exposes the error. Cancelling A before fulfillment provides another test.

## Reconstruct without sharing the answer

[Python to TypeScript and back through independently acquired knowledge](round-trip.svg)

1. Acquire a temporal ontology A from the original Python application.
2. Generate TypeScript using only A as application knowledge.
3. Start a fresh investigation with only the TypeScript application. Acquire ontology B.
4. Generate Python from B alone. Withhold A, the original source and all control answers.
5. Freeze each output. Have an independent verifier run all three implementations against separately authored expectations.

## Why acquire the model twice?

Suppose the TypeScript service releases stock when a customer cancels but leaves the order marked as reserved. A customer checking availability sees the right count. Another customer looking at the order sees an active commitment. Reusing the original model on the return trip would hide the discrepancy. Learning from the TypeScript service again gives us a chance to catch it.

## What would count as evidence?

- Behavioral agreement. Compare responses, error precedence, state changes, ordering and session resets. Require rejected operations to leave all state unchanged.
- Knowledge preservation. Check whether both accounts explain how reserved quantities relate to outstanding orders. Ask for predictions on withheld sequences before generating code.
- Implementation independence. Compare a program that updates counters with one that derives balances from an order ledger. Check whether the same rules survive the change.

Report these outcomes separately. Finite checks support claims within the tested domain. Matching source text is unnecessary.

## What have we established?

[RT-1 through RT-4](analytics.md) translated restricted programs using a structural intermediate representation. With explicit optimization disabled, redundant branches survived. The inventory study separately recovered relationships between orders and stock, but also retained an incorrect equation during consolidation. The proposed end-to-end experiment remains open.

[Run the inventory baseline](inventory.md) · [Review the independent assessment](ArchitectureRepository/research/Controlled-Inventory/A3/Independent-Assessment/Recovery-01-Secondary-Assessment.md) · [Read RT-1](rt-1.md)
