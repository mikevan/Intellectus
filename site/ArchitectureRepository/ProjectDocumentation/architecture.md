# Architecture

Intellectus connects observations to claims about behavior. Consider the claim that cancelling an order releases its stock. A trace can show an increase in availability. To establish the connection, we repeat the sequence without cancelling and observe what happens to the next request.

[How specialists turn observations into knowledge](architecture.svg)

## Integrated service runtime {#karaf}

Apache Karaf is the service container for integrated Intellectus runs. The OSGi registry connects callers to two language adapters, four Java semantic providers and a Java storage service. Direct tests call the same classes as the registered services. Only the language adapters launch Node for encoding. The council evaluates proposals against stored observations.

[Karaf services and the language bridge](karaf-runtime.svg)

Consider the mobile library example. Composition combines the desk, van and branch histories. It then asks the active temporal service to replay the combined events. If that service stops, the caller receives an availability error. Reporting that the readers received their books would require a successful validation.

| Boundary | Contract |
|---|---|
| Source → representation | LinguisticAdapter selects Python or TypeScript through the language property. The Node bridge preserves the existing encoder output. |
| Caller → semantic provider | SemanticService.invoke exchanges UTF-8 JSON. The engine property selects decision, temporal, composition or council. Contract version 1 identifies the wire format. |
| Composition → temporal | Resolve a compatible provider for each request. Return a trace only after the temporal service reproduces its final state. |
| Evidence → evaluation | Keep public test records and independent expected outcomes outside the container. KnowledgeStore saves write-once documents in bundle storage. A probe recalls four facts after a store restart with the Python adapter offline. |

Future causal, simulation and ethical reasoning services should use the same discovery boundary. Each needs its own input and output contract, direct test, failure cases and lifecycle test before its results count as integrated evidence. The current runtime does not connect these future capabilities into a decision loop.

[See the live service results](runtime.md#lifecycle) · [Reproduce the integration test](runtime.md#replay) · [Review the test coverage](runtime.md#coverage)

## Components in a round trip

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

## The Council of Experts

How does a reservation affect the next customer? Code shows which branches can run. Execution records show which branches ran. A mathematical check compares the order ledger with the remaining stock. Intellectus brings those perspectives together to test an explanation.

The architecture separates evidence acquisition, interpretation, verification and retained knowledge. We evaluate the contribution of each of the seven specialists against independent controls.

| Specialist | Execution | Contribution |
|---|---|---|
| Structural | Deterministic | AST, call graphs, control flow, MBCC and reachable relationships |
| Behavioral | Deterministic | Instrumentation, Witness and DeepTest where qualified; observed state and outcomes |
| Mathematical | Deterministic | Exact calculation, symbolic relations and formal checks |
| Causal | Hybrid | Propose dependencies and test them with controlled variation |
| Skeptic | Hybrid | Challenge claims, propose disconfirming observations and verify evidence |
| Conceptual | AI-driven | Candidate abstractions, compositional relationships and emergent capabilities |
| Domain | AI-driven | Interpret independently supplied context and declared obligations |

[Apache Karaf](runtime.md) manages services in the modular runtime. [Colibri](colibri-setup.md) runs models locally for the AI specialists. To measure the contribution of a specialist, compare results with and without that role on the same cases. See the [model evaluation plan](models.md).

## Evidence over agreement

A model may propose a claim but cannot verify it merely by reporting confidence or agreement. Preserve independent evidence, contradictions, assumptions, restrictions and revisions. Separate structural identity from behavioral identity and independently established purpose.

## Knowledge independent of the investigator

Understanding retains qualified knowledge separately from the model or adapter that discovered it. A team can replace the model that proposed a relationship and still inspect the original observation, replay the test and challenge the conclusion.

[Semantic model](semantic-model.md) · [Software modules](projects.md) · [Research vision](vision.md)
