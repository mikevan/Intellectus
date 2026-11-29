# Temporal Flow Ontology (TFO) research programme

Decision date: November 29, 2026. Research director: Michael Van Geertruy. Status: planned, not executed. Protocols, samples and acceptance thresholds remain to be frozen before each trial.

## November 29 sequencing amendment

Begin TFO-1 with independent AI flow articulation of MVS, rather than a human-authored Controlled Inventory ontology. Representational adequacy remains a separate obligation; subsequent stages and their numbering are to be frozen before execution. The complementary [Native Semantic Reasoning programme](Native-Semantic-Reasoning-Research-Plan.md) develops a native graph engine. The original plan below is retained for provenance.

## Research hypothesis

An evidence-qualified, language-independent graph of flows, state transitions and temporal causal relationships can preserve software understanding as durable, transferable knowledge. The research asks whether an AI can acquire, combine and apply that knowledge to predict behavior and explain the application's mission independently of the original implementation. The ontology is intended to become canonical only after qualification; its adequacy is a hypothesis, not an established result.

## Candidate representation

The eight candidate primitives are Trigger, Transform, Decision, State Interaction, Iteration, Resource Lifecycle, External Effect and Outcome. MBCC (MikeVan's Better Cognitive Complexity) guides discovery of decisions and flow alternatives; equal structural path counts are not required for semantic equivalence.

The graph captures intra-flow ordering and duration, before/after state epochs, and inter-flow causal dependencies. Logical sequence does not require a physical clock. Bitemporal knowledge separates domain valid time from the time Intellectus recorded or verified a claim. Evidence anchors identify the entity, condition, observed state, result and scope. The vocabulary remains open to revision when verified obligations cannot be represented.

## Reference application and controls

Controlled Inventory already has six flows (register, reserve, fulfill, cancel, replenish and inspect) and a frozen independent oracle of 1,518 checks. State survives between requests within one process, not across process restarts. Reservation enables mutually exclusive fulfillment or cancellation; rejected operations do not mutate state. The fixture has no expiration, concurrent processing, resource locking or event publication. Do not infer these capabilities from plausible business conventions.

See the [frozen specification](Controlled-Inventory/Control/Specification.md) and [independent A3 assessment](Controlled-Inventory/A3/Independent-Assessment/Scientific-Assessment.md).

## Experiment sequence

| Experiment | Research question | Proposed method / acceptance evidence | Status |
|---|---|---|---|
| TFO-1 | Representational adequacy | Map all six verified flows, including rejection precedence, state changes, and cross-flow dependencies; record any semantic loss. | Planned |
| TFO-2 | Independent semantic acquisition | Acquire the ontology from application evidence without the reference ontology or oracle answers; measure flow and claim accuracy separately from serialization. | Planned |
| TFO-3 | Temporal comprehension | Predict behavior without source code; compare no knowledge, prior representation, complete temporal ontology, and ontology with explicit inter-flow links removed. | Planned |
| TFO-4 | Mission comprehension | Explain individual flows, their cooperation, invariants, failure outcomes and application mission using only the acquired ontology; check factual claims independently. | Planned |
| TFO-5 | Evidence qualification | Measure strict P4 field-level verification against the unchanged rubric; separate supported, contradicted and unresolved claims. | Planned |
| TFO-6 | Knowledge retention and transfer | Reuse qualified knowledge in a fresh independent model session without source or prior conversation; repeat prediction and mission checks. | Planned |
| TFO-7 | Language-independent reconstruction | Encode the qualified ontology in Python and TypeScript and compare both against independent behavioral evidence; differing structural complexity is permitted. | Planned |

Begin with TFO-1; distinguish the authored reference representation from independently acquired knowledge. TFO-3 starts with the same 59 prediction cases previously used for local comparison, then expands to the qualified oracle. The 1,518 checks are not necessarily 1,518 independent predictions. Freeze identical prediction tasks and inference settings across treatments; preserve malformed outputs and report unscorable responses separately. Compare semantic accuracy, not merely JSON validity. TFO-5 addresses P4's strict 0/8 result without weakening qualification requirements. TFO-7 depends on verified semantics, not identical MBCC scores.

## Primary development and experimental platform

The optimized Intel MacBook Pro (32 GiB RAM, 12 CPU threads) is the primary development platform. Baseline: Colibri v2.1.0 native OpenMP build; Qwen3.6-35B-A3B INT4; 32,768-token context ceiling; 22 GB Colibri RAM budget; quality policy; streaming responses; reasoning explicitly controlled per experiment. The operator reported roughly 180 minutes on the previous PC versus 40 minutes on the Mac (approximately 4.5 times faster); this is an operational observation, not a matched benchmark.

## Measurements and integrity

Record flow and alternative-path coverage, state-transition and temporal prediction accuracy, strict claim qualification, unsupported claims, JSON validity, token counts, elapsed time, peak RAM and CPU temperature where available. Separate acquisition from qualification and prediction from synthesis. Freeze source revision, model/configuration, prompts, expected checks and scoring criteria; preserve raw responses without correction. Michael executes experiments; AI-assisted protocol and script authorship is distinguished from operator execution and independent assessment. New evidence stays in separate local Git-ignored directories until authorized for publication. Historical evidence remains unchanged.
