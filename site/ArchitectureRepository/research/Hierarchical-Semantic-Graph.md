# Hierarchical temporal semantic graph

Decision date: November 29, 2026. Research director: Michael Van Geertruy. This direction extends TFO-4 (mission comprehension) and NSR-6 (conceptual composition). The hypothesis is not yet qualified.

## Research hypothesis

Application understanding may emerge from progressively composing evidence-qualified individual flows into relationships, capabilities and a mission, without erasing the underlying meaning. Abstraction must retain its dependency and provenance links. A fluent narrative is an expression of the graph, not the canonical knowledge record.

## Six levels of understanding

| Level | Graph responsibility |
|---|---|
| 0 — Evidence | Observable facts, provenance and declared qualification scope. |
| 1 — Primitives | Trigger, Transform, Decision, State Interaction, Iteration, Resource Lifecycle, External Effect and Outcome. |
| 2 — Flows | Individual behaviors, alternative paths, before/after states, and outcomes. |
| 3 — Relationships | Temporal and causal dependencies among flows; enables, requires, modifies, prevents, observes, restores and verifies. |
| 4 — Capabilities | Higher-level functional concepts derived from cooperating flows; membership may overlap. |
| 5 — Mission | Application-wide composition, linked to capabilities and transitively to their flow and evidence dependencies. |

The graph supports bottom-up discovery and top-down decomposition traversals. Logical event order, domain valid time and the time knowledge was acquired are separate dimensions. Actual bitemporal inference remains a research obligation. A capability may use several flows, and a flow may contribute to multiple capabilities.

## Observed execution layer

Distinguish static flow definitions from observed instances; capture opt-in Witness intervals, repeated activity types, before/after state and cross-flow overlap. Native verification checks scoped observations before mission expression. Temporal capture defaults off; compare its overhead and behavior with the same workload. [Temporal execution protocol](Temporal-Execution-Graph.md).

## Qualification

Each claim is explicitly hypothesized, verified or contradicted within a declared scope. Evidence supports or contradicts a claim; a composition edge alone never promotes a hypothesis. Independent evidence is required for verification, and contradictions remain visible during abstraction. MVS examples such as checkpoint creation establishing historical state and restoration changing working state are illustrative, not answers supplied to acquisition.

## Controlled MVS experiment

Repeat individual flow articulation from the same frozen MVS source and the original source-only prompt. If the repeated output is identical, use the preserved direct-composition baseline; otherwise repeat the direct condition with the new flow descriptions. The experimental treatments are:

| Condition | Composition approach |
|---|---|
| A — Direct baseline | Individual flow explanations to application mission. |
| B — Hierarchical | Discover capabilities and relations, then compose a mission using the capability graph and retained flow descriptions. |
| C — Evidence-constrained hierarchical | Same acquired flows and capability hypotheses as B, with independent bounded behavioral facts and explicit contradiction checking during mission synthesis. |

Record the exact prompts, original responses, raw SSE, timings and model settings. Evaluate primary flow coverage, preservation of input facts, cross-flow accuracy, mission fidelity, newly introduced contradictions, and computational cost. Verification evidence is withheld from source acquisition and capability discovery. A/B/C comparison is exploratory; one subject and one run per treatment do not establish generality. C measures a combined evidence-and-checking treatment, not the isolated effect of either.

## Native implementation

The NSH1 binary hierarchy prototype lives in Understanding/research/native-semantic. It represents all six levels, typed relationship endpoints (including unclassified hypotheses when no relation type has been established), composition and evidence edges, scope identifiers and qualification status. It supports bidirectional dependency traversal, validates acyclic level ordering, and refuses unsupported verification or contradiction status. Native graph storage does not itself infer causal relationships, verify semantic claims, or implement physical or bitemporal time. Text descriptions remain hypotheses until independently established. The NSR2 executable primitive graph remains a companion representation.

Formal TFO-4 and NSR-6 qualification remain pending.
