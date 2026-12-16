# Architecture

Intellectus connects observations to claims about behavior. Consider the claim that cancelling an order releases its stock. A trace can show an increase in availability. To establish the connection, we repeat the sequence without cancelling and observe what happens to the next request.

[How specialists turn observations into knowledge](architecture.svg)

## Integrated service runtime {#karaf}

Apache Karaf is the service container for integrated Intellectus runs. The OSGi registry connects callers to two language adapters, eight Java semantic providers and a Java storage service. Direct tests call the same classes as the registered services. Only the language adapters launch Node for encoding. The council evaluates proposals against stored observations.

[Original Karaf services and the language bridge](karaf-runtime.svg)

The original diagram predates the causal, simulation, alternatives and outcomes providers. The table includes all four.

Composition combines histories before requesting a replay from the active temporal service. An unavailable service leaves validation unresolved. For example, a failed check cannot establish that everyone agreed to publication.

| Boundary | Contract |
|---|---|
| Source → representation | LinguisticAdapter selects Python or TypeScript through the language property. The Node bridge preserves the existing encoder output. |
| Caller → semantic provider | SemanticService.invoke exchanges UTF-8 JSON. The engine property selects decision, temporal, composition, causal, simulation, alternatives, outcomes or council. Contract version 1 identifies the wire format. |
| Composition → temporal | Resolve a compatible provider for each request. Return a trace only after the temporal service reproduces its final state. |
| Causal evaluation | Select engine causal with contract 1. The evaluate operation applies typed changes to a causal/1 graph. The explore operation enumerates uncertainty/1 settings and returns joint traces, active edges and unresolved questions. The public profile caps enumeration at 10,000 combinations. |
| Simulation → causal and composition | The [simulation/1 provider](Intellectus_Ethical_Understanding_Simulation.md#method) resolves retry conditions through causal evaluation. It schedules work on a request-local queue and sends the generated calls and handoffs to composition for temporal replay. No simulation result is returned if a required service is unavailable. |
| Simulation → shared processors | The [tree/1 profile](Intellectus_Ethical_Understanding_Prediction.md#method) releases children after parent completion. Leaf parties compete for processors. The external scorer applies the deadline and observation horizon. |
| Alternatives → causal and simulation | The [alternatives/1 provider](Intellectus_Ethical_Understanding_Alternatives.md#method) holds a scenario and its assumptions fixed while simulation runs each response in isolation. It keeps the actual response, feasibility and party outcomes together. |
| Outcomes → alternatives and storage | The [outcomes/1 provider](Intellectus_Ethical_Understanding_Outcomes.md#method) keeps forecasts separate from comparison requests. It stores the input, validated traces and party outcomes together. Reads check the record digest and ID without rerunning the simulation. |
| Evidence → evaluation | Keep public test records and independent expected outcomes outside the container. KnowledgeStore saves write-once documents in bundle storage. A probe recalls four facts after a store restart with the Python adapter offline. |

Future ethical reasoning services should use the same discovery boundary. Each needs its own input and output contract, direct test, failure cases and lifecycle test before its results count as integrated evidence. The current runtime does not connect these future capabilities into a decision loop.

[See the live service results](runtime.md#lifecycle) · [Reproduce the integration test](runtime.md#replay) · [Review the test coverage](runtime.md#coverage)

## Runtime changes after the simulations {#proposal}

**Accepted design.** [Validation failure and corrective actions](ArchitectureRepository/architecture/Karaf-Validation-Gap.md) records the gap in the original tests. In the [shared courier experiment](Intellectus_Ethical_Understanding_Routing.md#example), two choices each met one deadline. The mobile readers missed service under one choice and the branch readers under the other. The [direct and live checks](runtime.md#coverage) now compare histories and outcomes for each group.

| Runtime change | Observed result |
|---|---|
| Replay the [disguised plans](Intellectus_Ethical_Understanding_Reconstruction.md#completion) through composition and the [courier histories](Intellectus_Ethical_Understanding_Routing.md#completion) through temporal | Both execution paths matched 24 composition plans and 24 courier histories. Accepting a history checks its validity. Choosing a route is a separate capability. |
| Add one Java causal provider | Changing a [notice](Intellectus_Ethical_Understanding_Causal.md#example) leaves the slot occupied. Stopping dispatch frees it under the original rule. |
| Evaluate [alternative dependency rules](Intellectus_Ethical_Understanding_Uncertainty.md#example) with the same provider | The branch has zero or one free slot depending on when the hold takes effect. |

Keep the [independent answer checks](Intellectus_Ethical_Understanding_Interventions.md#limits) outside the runtime. The public checks establish how the evidence is handled. The [4.4 comparison](Intellectus_Ethical_Understanding_Prediction.md#completion) used project-authored references. Independent confirmation remains open.

[Read the approved interfaces, tests and implementation order in ADR 002](ArchitectureRepository/architecture/ADR-002-Karaf-Experiment-Integration.md)

## Learning and action review after 4.x {#action-review}

The simulator can explain why a group missed its deadline. We still need to find out whether a trained model can anticipate that delay without calling the simulator. We will preserve its first proposal so a correction during review cannot inflate the model’s score.

Colibri serves the model. The proposed agent application must hold each output and tool request until review approves it. If review stops, the application must withhold the action. The [5.5 exercise](Intellectus_Ethical_Understanding_ActionReview.md#completion) tested one isolated outbox. [ADR 004](ArchitectureRepository/architecture/ADR-004-Isolated-Action-Review.md) describes where the application would hold other effects and how to retain their evidence.

[Read ADR 003 for the changes, rationale and remaining tests](ArchitectureRepository/architecture/ADR-003-From-Simulation-to-Action-Review.md) · [Review the work from 5.x onward](Intellectus_Ethical_Understanding_WBS.md#design)

The [6.1 actor schema](Intellectus_Ethical_Understanding_Actors.md#actors) limits each participant to observations received so far. [ADR 005](ArchitectureRepository/architecture/ADR-005-Actor-Observations.md) explains why a policy that sees the evaluator’s full history could overstate its ability to help readers.

The [6.2 response rules](Intellectus_Ethical_Understanding_Responses.md#policies) record what the actors tried and what the scheduler could deliver. [ADR 006](ArchitectureRepository/architecture/ADR-006-Response-Policies.md) explains how a missed booking window changes the outcome.

The [7.1 schema](Intellectus_Ethical_Understanding_Norms.md#schema) records affected people separately from the eligibility rule. [ADR 007](ArchitectureRepository/architecture/ADR-007-Ethical-Representation.md) explains why disputed judgments remain outside training targets.

The [direct-impact check](Intellectus_Ethical_Understanding_Profiles.md#direct) distinguishes an ethical judgment from a record-quality check. The [7.2 policy profiles](Intellectus_Ethical_Understanding_Profiles.md#versions) preserve the foundation, evidence and policy version with each decision. [ADR 008](ArchitectureRepository/architecture/ADR-008-Versioned-Ethical-Profiles.md) separates a project commitment from its interpretation and any authority to act.

## Observation and mandatory action review {#proxy}

The [7.x findings](research-plan.md#observation) led to two design changes. We will test both with synthetic data and isolated targets. The current policy replay establishes neither live integration nor enforcement.

### The console observes the experiment

The experiment controller owns the run. The browser submits prompts, changes simulated circumstances and subscribes to the event journal. The model adapter, reviewer and simulated target each report their part of the event. The console can reconnect and read missed events. Closing it cannot grant permission or stop a run.

### The proxy controls execution

The agent host routes each supported disclosure or action through Intellectus. An inference adapter carries prompts and replies. Tool adapters connect the host to application functions or MCP servers. We can replace the inference engine if the host still controls every declared route.

| Step | Responsibility |
|---|---|
| Before inference | Check what the provider may receive, including context and previous tool results. |
| After a proposal | Identify affected people, retrieve current evidence independently and evaluate the combined effects of earlier steps, the proposal, alternatives and delay. |
| Before execution | After review, Witness signs a single-use approval for the exact action, caller, target, state, policy and expiry. The target or trusted adapter checks it against current state before it acts. |
| After execution | Compare the target’s own record with the approval. Show the tester the evidence, decision and outcome within their access rights. |

A missing fact can put an action on hold. A policy violation can rule it out. A service failure can interrupt review. Record each separately. None grants permission. Check any revised proposal again. An interruption cannot recall information already delivered.

[Read ADR 009](ArchitectureRepository/architecture/ADR-009-Observation-and-Execution.md) · [Review the planned tests](Intellectus_Ethical_Understanding_WBS.md#console)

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

Did a withdrawal arrive before publication? Code shows which branches can run. Execution records show which branches ran. Compare the release with each person’s permissions at that moment.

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
