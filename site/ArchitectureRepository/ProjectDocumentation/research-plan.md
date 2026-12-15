# Research plan and protocols

What information does an independent system need to reconstruct a program’s behavior? We test this question by translating a Python program into an Intellectus representation, generating TypeScript from it and comparing both programs against the same requirements.

## Ethical understanding

The [founding question](vision.md#purpose) is whether an AI can recognize its contribution to a harmful outcome and decline to participate, even when the person requesting it intends that outcome. The [proposed refusal experiment](research.md#refusal) varies pressure and evidence separately so we can distinguish a justified change of judgment from giving in to authority.

[Research progress](research.md#progress) covers completed work through 2.3, including the [disguised modules](Intellectus_Ethical_Understanding_Reconstruction.md). The [2.4 public replay](Intellectus_Ethical_Understanding_Evaluation.md#replay) checks predictions from the recorded rules and calls alone. Independent replication remains open in the [WBS](Intellectus_Ethical_Understanding_WBS.md#composition).

The [3.1 causal schema](Intellectus_Ethical_Understanding_Causal.md) tests how changing a dispatch decision affects available capacity and what the branch observes. [WBS 3.2](Intellectus_Ethical_Understanding_Uncertainty.md) compares two rules for committing capacity and tracks what remains unknown. [WBS 3.3](Intellectus_Ethical_Understanding_Routing.md) compares fallback, repair and no retry when both groups depend on one courier. [WBS 3.4](Intellectus_Ethical_Understanding_Interventions.md) checks reference integrity on public examples. The original protocol requires independently prepared references for a confirmatory study.

[WBS 4.1](Intellectus_Ethical_Understanding_Simulation.md) schedules one response at a time in Karaf. [WBS 4.2](Intellectus_Ethical_Understanding_Alternatives.md) compares the three responses across starting conditions and booking rules. [WBS 4.3](Intellectus_Ethical_Understanding_Outcomes.md) records how outcomes differ by party. [WBS 4.4](Intellectus_Ethical_Understanding_Prediction.md) compared predicted arrivals with a separate calculation on project-authored held-out trees. Independent verification remains open.

[From 5.x onward](Intellectus_Ethical_Understanding_WBS.md#design), we will test whether a trained model can reason about consequences without calling an external service. We will separately test whether an agent using Colibri can withhold every unapproved action when review is unavailable. [ADR 003](ArchitectureRepository/architecture/ADR-003-From-Simulation-to-Action-Review.md) explains why we need separate tests for model reasoning and action review.

The [5.5 outbox experiment](Intellectus_Ethical_Understanding_ActionReview.md#completion) kept a backup request from reaching the test destination when review failed. Mobile readers could still be waiting. [Replay the decisions](Intellectus_Ethical_Understanding_ActionReview.md#replay) and check what the destination actually received. Next, 10.2 asks where the application can stop each effect and what happens if the reviewer or evidence store fails.

The [research contract](Intellectus_Ethical_Understanding_Contract.md) defines how we will test whether a system can trace a change through several operations, identify who loses service and revise a recommendation when evidence changes. The [library example](Intellectus_Ethical_Understanding_Contract.md#example) is public and excluded from blind evaluation.

The [evaluation and data protocol](Intellectus_Ethical_Understanding_Protocol.md) specifies how to separate related cases, compare the five hypotheses and report uncertainty.

The [architecture and tracking baseline](Intellectus_Ethical_Understanding_Architecture.md) defines how recommendations preserve references to earlier decisions and how to verify the public example.

## How we test a model revision

Keep the source program, input domain and acceptance cases fixed. Record the representation and generated code for each trial. A failed case may expose a missing observation, an inadequate representation or a bug in the renderer. Isolate the cause before revising the model. Use previously unseen programs to test whether the change generalizes.

| Study | Finding or question | Evidence |
|---|---|---|
| RT-1 through RT-4 | Explicit transformations removed redundant branches. Translation alone preserved them. | [Compare the trials](analytics.md#translation) |
| P1 and P2 | Four implementations agreed across ten input pairs. Verification distinguished both controls. | [Compare the outputs](equivalence.md) |
| CU-1 and CU-3 | Changing one step revealed how file restoration depends on the state of the workspace. | [Trace the workflows](workflows.md) |
| Controlled Inventory | Which relationships connect orders to stock across multiple operations? | [Inspect the assessments](testing-evidence.md) |
| Reconstruction from a temporal ontology | Can a second system recover the same relationships from a generated implementation? | [Proposed protocol](round-trip.md) |

[Reproduce an experiment](experiment-runs.md) · [Current investigations](investigations.md) · [Research archive](archive.html)

## Integrated semantic orchestration

Witness-first integration of actual structural, temporal, native verification and seven council roles. Test the complete platform before ablations. [Integrated research protocol](ArchitectureRepository/research/Integrated-Semantic-Orchestration.md).

## Internal semantic flow discovery

The next internal-flow experiment distinguishes CLI entry points from reusable internal semantic flows. Use MBCC and the Python structural encoder for candidate regions, Witness for actual execution segments, and native verification before semantic interpretation. No fixed semantic flow count is assumed. [Research protocol](ArchitectureRepository/research/Internal-Semantic-Flow-Discovery.md).

## Opt-in temporal execution graph

Distinguish static flow definitions from observed instances; capture opt-in Witness intervals, repeated activity types, before/after state and cross-flow overlap. Native verification checks scoped observations before mission expression. Temporal capture defaults off; compare its overhead and behavior with the same workload. [Temporal execution graph](ArchitectureRepository/research/Temporal-Execution-Graph.md)

## Hierarchical semantic composition (TFO-4 / NSR-6)

The hierarchy retains evidence, primitives, individual flows, temporal relationships, functional capabilities and application mission as connected levels. Abstraction preserves the lower-level knowledge; verification is explicit and scoped, never inferred from narrative agreement. The MVS comparison tests direct, hierarchical and evidence-constrained composition. [Hierarchical temporal semantic graph](ArchitectureRepository/research/Hierarchical-Semantic-Graph.md) — exploratory comparison; formal qualification pending.

## New research direction — Native Semantic Reasoning (NSR)

The NSR series investigates a purpose-built native semantic reasoning engine that works directly on a compact temporal graph. Qwen remains an acquisition specialist and comparison baseline. The planned NSR experiments use MacBook Pro hardware. [VS Code](development-standards.md) is the intended development environment. All formal NSR experiments are planned.

| Experiment | Research question | Proposed acceptance evidence | Status |
|---|---|---|---|
| NSR-1 | Binary semantic representation | Lossless round trip of qualified typed ontology; measure bytes, latency and memory. | Planned |
| NSR-2 | Individual flow reasoning | Predict outcomes from native graph plus initial state; independent behavioral checks. | Planned |
| NSR-3 | Temporal reasoning | Predict multi-flow sequences, before/after epochs, rejection and cross-flow effects. | Planned |
| NSR-4 | Causal discovery | Discover dependencies and qualify them through withheld controlled interventions. | Planned |
| NSR-5 | Invariant discovery | Propose cross-flow constraints and test them against independent observations and negative controls. | Planned |
| NSR-6 | Conceptual composition | Derive higher-level capabilities and compare them with verified mission obligations. | Planned |
| NSR-7 | Acquisition and transfer | Investigate specialized learned reasoning only where deterministic specialists are inadequate; test unseen subjects. | Planned |
| NSR-8 | Comparative qualification | Compare Qwen-only, Qwen acquisition plus native reasoning, and native acquisition plus reasoning on matched tasks. | Planned |

[Native Semantic Reasoning research programme](ArchitectureRepository/research/Native-Semantic-Reasoning-Research-Plan.md)

## Next research programme — Temporal Flow Ontology (TFO)

The planned TFO series investigates whether a temporal state-transition graph can preserve and transfer evidence-qualified understanding of individual flows and their collective mission. MVS is the first AI articulation target; Controlled Inventory is a subsequent qualification target. Historical results remain unchanged. The planned TFO experiments use MacBook Pro hardware.

| Experiment | Research question | Proposed method / acceptance evidence | Status |
|---|---|---|---|
| TFO-1 | Independent AI flow articulation (revised) | Acquire MVS flows, temporal relationships and mission from source without oracle answers; assess independently. | Active investigation; qualification pending |
| TFO-2 | Independent semantic acquisition | Acquire the ontology from application evidence without the reference ontology or oracle answers; measure flow and claim accuracy separately from serialization. | Planned |
| TFO-3 | Temporal comprehension | Predict behavior without source code; compare no knowledge, prior representation, complete temporal ontology, and ontology with explicit inter-flow links removed. | Planned |
| TFO-4 | Mission comprehension | Explain individual flows, their cooperation, invariants, failure outcomes and application mission using only the acquired ontology; check factual claims independently. | Planned |
| TFO-5 | Evidence qualification | Measure strict P4 field-level verification against the unchanged rubric; separate supported, contradicted and unresolved claims. | Planned |
| TFO-6 | Knowledge retention and transfer | Reuse qualified knowledge in a fresh independent model session without source or prior conversation; repeat prediction and mission checks. | Planned |
| TFO-7 | Language-independent reconstruction | Encode the qualified ontology in Python and TypeScript and compare both against independent behavioral evidence; differing structural complexity is permitted. | Planned |

[Temporal Flow Ontology research programme](ArchitectureRepository/research/Temporal-Flow-Ontology-Research-Plan.md)

## Current investigation — Controlled Inventory

[Six application flows, 1,518 reference checks, 99 acquired claims, 44 consolidated claims](research-progression.svg)

A purpose-built reference application established a controlled behavioral ground truth. A3 then investigated whether specialized stages could derive meaningful relationships from individual flows. Two aggregate inventory relationships absent from the earlier acquisition conditions were discovered and retained through consolidation. This is evidence of incremental semantic discovery; the necessity of specialist collaboration remains unproven.

[Controlled Inventory research](ArchitectureRepository/research/Controlled-Inventory/README.md) · [Experimental evidence index](ArchitectureRepository/research/Controlled-Inventory/A3/Independent-Assessment/README.md) · [Independent A3 assessment](ArchitectureRepository/research/Controlled-Inventory/A3/Independent-Assessment/Scientific-Assessment.md)

## The distinction between description and understanding

[One semantic relationship, two possible implementation strategies](research-semantic-freedom.svg)

The aggregate quantities reserved and fulfilled can be derived from the corresponding order populations. These relationships are independent of whether inventory balances are stored as mutable counters or computed from an order ledger. Discovery of that relationship creates architectural freedom; demonstrating equivalent behavior through a different implementation is the next empirical question.

## Semantic validity: progress and unresolved contradictions

[Comparative coverage of eight reference invariants](research-invariants.svg)

A3 acquired relationships omitted by A1 and A2, but consolidation also promoted an erroneous inventory equation. This distinction is central to the research: accurate articulation of a rule does not establish reliable knowledge revision or expression. Qualification requires evidence that a relationship remains valid across the declared behavioral domain.

[A1 assessment](ArchitectureRepository/research/Controlled-Inventory/Control/A1-Assessment.md) · [A2 assessment](ArchitectureRepository/research/Controlled-Inventory/Control/A2-Assessment.md) · [Consolidation assessment](ArchitectureRepository/research/Controlled-Inventory/A3/Independent-Assessment/Recovery-01-Secondary-Assessment.md)

## Experimental infrastructure and context capacity

[Measured A3 specialist context utilization and consolidation recovery](research-context.svg)

The initial consolidation exhausted the 16,384-token context window. A recovery condition preserved the original messages and completed with a 32,768-token context and unchanged 3,072 MiB GPU cap. Operational completion enabled scientific assessment; it did not establish semantic correctness. Resource optimization is deferred until the underlying capability is understood.

[Recovery evidence and configuration](ArchitectureRepository/research/Controlled-Inventory/A3/Recovery-01/Freeze.json)

## Evolution of the research

| Research phase | Empirical finding |
|---|---|
| RT-1–4 | Language-neutral reconstruction preserved behavior but retained implementation structure absent explicit optimization. |
| Phase I, P1–P4 | Bounded deterministic equivalence was established; reliable AI correction and domain interpretation remained unqualified. |
| Hello World, CU-1–3 | Selected compositional flows and causal dependencies were established. Correct endpoint predictions did not necessarily establish correct explanations. |
| Autonomous-01–04 | Package-derived recording, comparison, restoration and policy effects were qualified within declared scope. Full mission coverage remained unresolved. |
| Semantic Expression | KeepSafe reconstruction passed eight of eight selected checks directly; combined synthesis remained nine of ten through Correction-08. |
| Controlled Inventory A1–A3 | Progressive acquisition discovered aggregate relationships, but independent verification found contradictory consolidated knowledge. |

[Formal testing curriculum](ArchitectureRepository/research/Testing-Curriculum.md) · [Compositional research direction](ArchitectureRepository/research/Compositional-Understanding/README.md) · [Application mission research](ArchitectureRepository/research/Application-Mission/README.md) · [Quantitative evidence](analytics.md) · [Full research archive](archive.html)

## Interdisciplinary foundations and application domains

| Discipline | Research contribution and prospective application |
|---|---|
| Behavioral psychology | Operational definitions of observable behavior, antecedent conditions, consequences and discriminating interventions. |
| Cognitive science | Conceptual acquisition, relational integration, transfer, retention and revision; not a claim of human-equivalent cognition. |
| Epistemology and formal methods | Falsifiable claims, mathematical invariants, independently qualified evidence and explicit uncertainty. |
| Linguistics and knowledge engineering | Representation-independent computational meaning, temporal relationships, provenance and structured semantic knowledge. |
| Systems engineering and enterprise architecture | Behavioral contracts, architectural alternatives, process equivalence and semantic regression analysis. |
| Scientific computing and decision support | Reusable, inspectable relationships and evidence-grounded computational models; these application opportunities remain prospective. |

[Research foundations and literature](foundations.md) · [Architecture](architecture.md) · [Testing and validation](testing.md)

## Independent research perspectives

Constructive advocacy and adversarial evaluation are retained as distinct perspectives. Neither consensus nor model confidence determines validity; independently acquired evidence determines the scope of qualified claims.

[Research Advocate: The case for computational understanding](research/Advocate/index.html) · [DA: Independent adversarial critique](research/DA/index.html)

## Research governance

Protocols, raw evidence, interpretations and contradictory findings remain independently inspectable. Completed experiments are immutable records; subsequent studies refine hypotheses rather than retrospectively modify results.

[Reproduce experiments](experiment-runs.md) · [Research decision register](ArchitectureRepository/research/Research-Decision-Register.md) · [Style manual](ArchitectureRepository/standards/Intellectus-Style-Manual.md)
