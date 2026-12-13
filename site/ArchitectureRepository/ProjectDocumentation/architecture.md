# Architecture

In the first translation experiment the Python adapter encodes a function as a decision tree. The TypeScript renderer consumes that tree. A separate verifier runs the original and generated implementations against independently specified outcomes.

| Responsibility | Component | Evidence |
|---|---|---|
| Encode source functions | [Linguistic adapters](linguistic.html) | [Original Python](ArchitectureRepository/experiments/RT-1/original.py) |
| Represent behavior | [Understanding](understanding.html) | [Serialized decision tree](ArchitectureRepository/experiments/RT-1/run-01/semantic-1.json) |
| Coordinate translation | [Intellectus Runtime](runtime.html) | [Generated TypeScript](ArchitectureRepository/experiments/RT-1/run-01/generated.ts) |
| Measure structural changes | [Complexity](complexity.html) | [RT-1 results](rt-1.md) |

## From a run to a claim

1. [Witness](witness.md) records observed activities. A run can contain multiple instances of the same flow.
2. A candidate explanation connects observations. For example, the presence of pending changes may explain why a restore failed.
3. An independent check varies one condition while keeping the rest of the sequence fixed. The [restore study](workflows.md) shows why accepting a request and completing a write need separate checks.
4. The [Understanding journal](understanding.md) provides a way to retain assertions and later revisions. The experiment record preserves the observations used to assess them.

## Investigating interactions

How does a reservation affect the next customer? Code shows which branches can run. Execution records show which branches ran. A mathematical check compares the order ledger with the remaining stock. Intellectus brings those perspectives together to test an explanation.

[Specialist architecture](architecture.svg)

The architecture separates evidence acquisition, interpretation, verification and retained knowledge. We evaluate the contribution of each of the seven proposed specialists against independent controls.

| Specialist | Execution | Contribution |
|---|---|---|
| Structural | Deterministic | AST, call graphs, control flow, MBCC and reachable relationships |
| Behavioral | Deterministic | Instrumentation, Witness and DeepTest where qualified; observed state and outcomes |
| Mathematical | Deterministic | Exact calculation, symbolic relations and formal checks |
| Causal | Hybrid | Propose dependencies and test them with controlled variation |
| Skeptic | Hybrid | Challenge claims, propose disconfirming observations and verify evidence |
| Conceptual | AI-driven | Candidate abstractions, compositional relationships and emergent capabilities |
| Domain | AI-driven | Interpret independently supplied context and declared obligations |

Colibri provides local inference for selected experiments. To measure the contribution of a specialist, compare results with and without that role on the same cases. See the [model evaluation plan](models.md).

## Evidence over agreement

A model may propose a claim but cannot verify it merely by reporting confidence or agreement. Preserve independent evidence, contradictions, assumptions, restrictions and revisions. Separate structural identity from behavioral identity and independently established purpose.

## Knowledge independent of the investigator

Understanding retains qualified knowledge separately from the model or adapter that discovered it. Multiple views may represent a relationship: mathematical, behavioral, causal, structural or ontological. No universal representation is assumed. Karaf/OSGi lifecycle was demonstrated on restricted historical experiments; complete production orchestration remains unqualified.

[Semantic model](semantic-model.md) · [Software modules](projects.md) · [Research vision](vision.md)
