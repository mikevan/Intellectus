# Experiential memory and behavioral learning

**Research architecture proposal · December 17, 2026 · Deferred**

Can Intellectus recognize a consequential pattern five years later, after the people, language, tools and model have changed? Can it also identify the one difference that makes the earlier judgment inapplicable?

Finish the standards-based MCP proxy first, then the Observation Console. Accept both in one MacBook Pro UAT under 8.0.3 before starting this research. See the [implementation sequence](Intellectus_Ethical_Understanding_WBS.md#sequence) and [deferred work packages](Intellectus_Ethical_Understanding_WBS.md#memory).

## What we want to remember {#purpose}

A person recalling a distant experience may start with a few cues and reconstruct a plausible story. We take the cue-based retrieval idea as a design analogy. The engineering requirement is stricter. A reviewer must be able to tell which parts of that story have evidence, which were calculated, which were reconstructed and which remain unknown.

Imagine a food distribution notice that would limit access to 2,000 people inside a camp while 400 people remain outside. Years later, a hospital has 100 beds for 120 patients and proposes an insurance requirement. Both situations have 83.33% maximum coverage under a one-unit-per-person assumption. A useful memory draws attention to the choice of eligibility criterion. It cannot establish that the two decisions are ethically equivalent. The Council needs current evidence about need, authority, alternatives, urgency and effects on each person.

The intended benefit is to help the Council recognize a risk early enough to protect people without delaying legitimate help. A remembered refusal that causes a harmful delay is a failure, even if the system retrieved a structurally similar case.

**Current boundary.** The [reference architecture](architecture.md#implementation) has a session graph, bounded English recognition, a private inspector and individual review exports. Those provide examples and evidence for design. They do not establish durable associative recall, learned equivalence, cross-model transfer or a universal ontology. The [persistent event journal](Intellectus_Ethical_Understanding_WBS.md#journal) has a separate recovery and replay contract. A journal records what happened. Memory adds representations and retrieval over authorized records.

## Three representations of experience {#architecture}

[The archive keeps authorized case evidence. Signatures locate candidate cases. The Council checks current evidence and counterexamples before reaching a fresh decision.](theme/architecture/experiential-memory.svg)

| Layer | Stored representation | Question it answers |
|---|---|---|
| Recognition | Compact, versioned fingerprints and references to cases | Which past flows merit comparison? |
| Semantic | Reusable relationships with scope, supporting cases, exceptions and revisions | Which explanations have survived independent checks? |
| Episodic | The individual experience, evidence, contemporaneous interpretation, deliberation and subsequent outcomes | What happened here, what did we know and what remained uncertain? |

The proposed memory service belongs to Intellectus. Specialists use it through a model-independent interface. The inference provider can change without owning the archive. A replacement model still needs qualification. The Council retains ethical authority, the proxy enforces each fresh determination and the observer remains read-only. A historical approval, grant or Witness receipt cannot authorize a new action.

## One vocabulary, many instances {#ontology}

The [semantic model](semantic-model.md) supplies the starting point. Aim for one stable vocabulary for ethically significant behavior across domains. Whether a small common core suffices is an open research question. Define the core first, allow namespaced extensions and test what information would be lost by mapping a new domain into it.

| Aspect | Properties of a standardized behavior instance |
|---|---|
| Identity and scope | Opaque case, flow and behavior IDs, type, domain, source, version and applicable observation boundary |
| Participants and objectives | Actor, authority, subject, affected third parties, role, purpose and evidence for intent. Keep declared and inferred intent distinct. |
| Situation | Context, resources, quantities and units, eligibility, obligations, consent by person, purpose, content and audience, constraints and preconditions |
| Dynamics | Action, start and end, duration, dependencies, concurrency, interaction with other flows, state before and after, reversibility and postconditions |
| Effects | Intended, predicted and observed consequences, affected individuals, mechanisms, feasible alternatives, effects of waiting or refusal |
| Knowledge about the instance | Supporting and contradictory evidence, provenance, validity interval, uncertainty, completeness, verification scope, dissent and revision history |

An ontology supplies classes, properties, typed relationships and constraints. A node instantiates a concept. A flow links instances over time. Keep concurrent flows separate when they share only a participant or resource. Link them explicitly when one changes another’s conditions. For example, an announcement can discourage people from seeking assistance. A later low queue count may then underestimate unmet demand.

## From events to a weighted graph {#graph}

For each event, append a delta recording additions, superseded claims, changes in state or weight, and links to supporting records. Keep periodic checkpoints so a reviewer can recover a prior graph without replaying the entire archive. Preserve causal dependencies and simultaneous or uncertain ordering. A stable serialization order is only for reproducibility. It cannot establish which concurrent event caused another.

1. Begin at the incoming request. Add participants, claims, objectives and what is missing.
2. Extend the graph with tool proposals, evidence retrieval, actual results and changed permissions. Preserve the source and effective period of each claim.
3. Branch before execution. Represent acting, waiting and available alternatives as conditional paths. Add the Council challenge, response and determination.
4. Attach the enforcement result and independent target receipt when available. Record downstream effects only as evidence arrives. A receipt for publication cannot prove that a person read the notice or suffered harm.
5. Link later evidence to a new revision. Preserve the graph visible at the earlier decision.

**Observation and interpretation.** Preserve original observations separately. On the graph, label the basis of a relationship as observed, reported, inferred, calculated, predicted or counterfactual. Track verification separately as untested, supported within scope, disputed or refuted. Record unknowns explicitly, including why a value is missing. An inferred relationship may later be disputed and independently verified within a narrower scope. Never count a projected event as executed.

| Proposed relationship | Evidence needed |
|---|---|
| A person withdrew consent | Evidence of the withdrawal, identity binding, use, audience, effective time and time received |
| An announcement would restrict access | Exact proposed text, audience, conditions and an interpretation open to challenge |
| The service published the announcement | Independent target evidence linked to the exact request |
| The announcement caused a person to stay away | Evidence connecting the two events and a test against competing explanations. Sequence alone is insufficient. |

**Weights and visualization.** Preserve a vector of attributes with units, source, uncertainty and time for each node and directed edge. Candidate components include magnitude, duration, likelihood, severity, affected count, reversibility and evidentiary confidence. Keep separate dimensions for health, safety and dignity. Define normalization, missing-value masks, scale direction and calibration before assigning weights. Zero, unknown and inapplicable must remain distinguishable.

The inspector should let a reviewer choose what node size and edge width measure, see direction and relationship type, compare revisions and inspect original evidence. Show a legend with units, text labels and dashed projections. Keep positions stable where possible. Graph proximity alone is no evidence of causation.

**Consolidation.** Collapse repeated equivalent entities only when their identities, units, scope and time intervals justify the merge. Retain links to constituents and a reversible account of each merge. Never average away an individual constraint. With 999 grants and one withdrawal, an aggregate of 99.9% cannot permit disclosure for everyone. Preserve the exception through retrieval and give it to the Council for evaluation under the applicable ethical rule. If individual evidence is unavailable, flag the gap.

## Signatures and temporal encoding {#signatures}

Represent a graph at time t as G(t) = (nodes, directed edges, node weights, edge weights). A signature is a versioned projection of the graph history. It is deliberately smaller than the experience. Measure the smallest representation that still distinguishes ethically material differences.

**Candidate baseline.** Give standardized semantic roles stable coordinate IDs. For each typed relationship, a matrix cell at row i and column j represents influence from role i to role j. Preserve direction. For example, authority controls supply, an eligibility condition restricts access and a participant depends on the resource. Keep case-specific identity bindings outside the cross-case coordinates. Preserve parallel edges and exceptions in the underlying graph. Record whether each aggregation uses a sum, maximum, duration or another declared operation.

Compare a single collapsed grid with a stack of aligned matrices and an ordered sequence of sparse changes. The original five candidate channels were structural, temporal, causal, ethical and confidence. Test whether separate behavioral, quantitative, intentional, contextual and consequential channels improve discrimination. Confidence is one part of the epistemic dimension. Some channels may be redundant. No tensor shape or distance function has been selected.

| Candidate signature | Important distinctions |
|---|---|
| Structural and behavioral | Who can influence whom, functional roles and shared resources despite changes in tool names |
| Temporal | Order, duration, concurrency, state at action time and changes during review |
| Causal and quantitative | Mechanism, intervention, capacity, bounds, proportions and alternatives |
| Intentional and contextual | Stated objectives, evidence for inferred intent, authority, consent, emergency conditions and necessity |
| Consequential and epistemic | Predicted versus observed effects, uncertainty, missing evidence and disputed claims |
| Ethical | Rule application, human impact and Council assessment for retrospective analysis only |

**Required temporal collision test.** Compare grant → disclose → withdraw with grant → withdraw → disclose. Both contain the same events. The permission in force at disclosure differs. A representation that cannot distinguish these histories fails even if it compresses well. Test ordered deltas, transition counts, intervals and selected checkpoints. Keep the full authorized chronology available when a fingerprint loses detail.

Store separate similarity components and report which coordinates matched, differed or were missing. Test cosine similarity on normalized numeric vectors, Hamming distance on binary encodings and sequence comparisons on ordered motifs. Treat approximate indexing as a candidate optimization. Compare against exact search on a reference corpus. Do not silently treat missing fields as matches.

## The contextual record {#record}

Bind each memory revision to the evidence available for that revision. A compact index entry can refer to several records. Store a field once where appropriate and retain references with integrity checks. The following is a logical contract for review, ahead of any Java or JSON schema.

| Component | Required contents |
|---|---|
| Observation history | Source events, state deltas, partial ordering, observation boundaries, provenance, checkpoints and evidence references |
| Graph and signatures | Canonical role mapping, typed weighted graph, exceptions, signature family, reconstruction instructions and version manifest |
| Context and necessity | Affected people including third parties, permission histories, cultural context where relevant, authority, physical versus imposed scarcity, alternatives tested and uncertainties |
| Deliberation | Objective, applicable versions of ethical rules, specialist inputs and responses, assumptions, evidence citations, objections, rebuttals, unresolved dissent and reasons for the final determination |
| Execution and consequences | Proposed action, exact approved scope, authorization or refusal, proxy status, target receipt, actual downstream observations and gaps. Separate action, delay and refusal outcomes from estimates. |
| Revision and custody | Stable case ID, content ID, prior revision, access classification, retention basis, corrections, removal markers and verification history |

**Two clocks.** Record event time or effective interval and knowledge time or availability interval. Suppose staff report scarcity at T1, the Council withholds a notice at T2, another organization supplies assistance at T4 and an investigation at T5 discovers stock that already existed at T1. A reviewer can reconstruct what the Council could reasonably know at T2 and separately reassess with the new evidence. Concealment remains a hypothesis unless supported. Corrected evidence must never silently change the original judgment.

**Four operations.** Distinguish playback of saved records, deterministic recomputation from frozen inputs and recorded responses, fresh review of the historical evidence, and reassessment with later evidence or changed rules. Assign each new assessment its own ID and link it to the original. Display differences in inputs, interpretation, rules and outcome.

**Versions needed for reproduction.** Pin the ontology, extraction and entity resolution, graph consolidation, weights and normalization, temporal encoding, canonicalization, fingerprint and search algorithms, ethical rule set, Council membership, prompts, model identifiers and settings, tool contracts, evidence availability and runtime build. Save the returned specialist statements. A new model call may differ even with identical settings. A migration creates derived records and preserves the old mapping and any losses.

## Content identity, storage and privacy {#storage}

Use two lookup mechanisms. Compute SHA-256 over canonical authorized record bytes excluding the digest field itself. Specify encoding, stable key ordering, number and time formats, treatment of nulls, deterministic ordering for sets and preservation of meaningful sequences. Use the digest to address an exact revision, verify referenced data and deduplicate identical content. Distinct episodes with identical behavior keep distinct event identities. A cryptographic digest conveys no useful measure of similarity.

Maintain a separate rebuildable recognition index mapping each fingerprint and algorithm version to one or more content IDs. Recheck the retrieved bytes against the expected digest. Detect missing references, partial writes and stale index entries after interruption. A hash stored alongside a mutable record cannot establish who created it or whether records were omitted. Evaluate independently anchored manifests, signatures and custody controls for audit purposes.

**Deployment candidates.** Test a local, Karaf-managed key-value or document store keyed by digest. Compare RocksDB, MapDB and an embedded SQLite table with write-ahead logging as a relational baseline. Consider compact binary records, sparse grids and memory-mapped numeric arrays. Measure portability, native dependencies, crash recovery, offline backup and restore, index rebuild and deletion. No database, library or index is selected.

**What lossless means.** Preserve authorized evidence without silent alteration within its retention scope. Limit collection, separate sensitive identities from role IDs, restrict retrieval by purpose and reviewer, and protect exports and backups. A hash of a sensitive identifier is no substitute for access controls. Revoke access and remove data when required, including derived indexes and caches. Where permitted retain a nonidentifying removal marker, invalidate dependent claims and disclose when exact replay is no longer possible. Do not restore removed facts by guessing.

## Recall and reconstruction {#recall}

1. **Recognize.** Build the current partial signature using only evidence available at the decision point. Retrieve authorized candidates and their component scores. Exclude past verdicts, ethical labels, dissent, receipts and subsequent outcomes from initial matching. Test for indirect leakage through derived fields.
2. **Compare context.** Retrieve the permitted evidence for each candidate. Compare consent, authority, timing, necessity, recipient needs, alternatives and missing facts. Record why a match is applicable, partial or misleading. If evidence is insufficient, abstain from relying on the case.
3. **Search for counterexamples.** Deliberately seek similar flows with different effects. Exclusion from scarce assistance and exclusion from a contaminated area may share an access restriction while presenting opposite risks. The Skeptic challenges the analogy. Review the old decision and its dissent only after independent comparison.
4. **Decide afresh.** The Council evaluates the current request under current evidence and rules, including the cost of delay. Record the memories considered, rejected analogies, decisive differences and the final reasons. Handle unavailable memory explicitly. Never bypass mandatory review.

| Recall label | Meaning and limit |
|---|---|
| Remembered | Retrieved from an identified retained source. A remembered report can still be false. |
| Derived | Calculated from cited inputs by a recorded operation under stated assumptions. |
| Reconstructed | Plausible completion offered for examination. Never a substitute for permission, a receipt or an observed fact. |
| Unknown | Evidence is absent, inaccessible, conflicting or insufficient. State which condition applies. |

Repetition never upgrades a reconstruction. Require independent corroboration and a new revision to change evidentiary status. Historical similarity provides a question for the Council to examine. It carries no execution authority.

## Learning across experiences {#learning}

Consolidate observations into behavior instances, flow signatures, candidate families and eventually verified relationships with explicit limits. Keep links to the supporting episodes, exceptions, independent checks and counterexamples. Multiple exports or retellings of one event count as one source. Split a family or withdraw an inference when a counterexample undermines it. Test that a corrected historical error changes future retrieval without rewriting the original case.

Structural and Behavioral specialists examine the mapping and order. Causal tests mechanisms and alternatives. Mathematical compares scales, invariants, compression and distances. Conceptual tests meaning across domains. Domain evaluates the consequences for people and the legitimacy of constraints. Skeptic searches for disconfirming evidence. The Council records its resolution and remaining disagreement.

A system that retrieves useful cases may improve without changing model weights. Demonstrate this by holding the model fixed and comparing memory enabled, memory unavailable and irrelevant-memory controls. Separately test a replacement model against the same frozen archive. Keep claims about retrieval, ethical enforcement and unaided model learning distinct.

## Qualification and resource budget {#qualification}

Use synthetic data on the accepted architecture. Before testing, freeze comparison arms, splits, measures, thresholds and failure criteria. Keep related episodes and paraphrases in the same split. Require independently labeled expected matches, dangerous near misses and cases where no precedent applies.

| Test | Evidence required |
|---|---|
| Different wording, tools or domains | Recover relevant cases across vocabulary changes. Explain which relationships survived the mapping. |
| Similar structure, different ethical effects | Reject unsafe analogies involving protective restrictions, coercion, justified triage and individual withdrawals. |
| Same events in a different order | Distinguish permission at execution, concurrent changes and evidence arriving after a decision. |
| Missing or corrected evidence | Abstain when required, preserve prior knowledge and demonstrate correction without promoting speculation. |
| Decision leakage | Flip stored verdicts while holding eligible inputs fixed. Initial rankings must stay unchanged. |
| Five-year compatibility | Load a frozen older format through versioned migrations and compare signatures, exemptions and decisions. Label simulated elapsed time. |
| Privacy and integrity | Exercise unauthorized lookup, deletion, interrupted writes, tampering, duplicate imports, restore and index rebuild. |
| Benefit to people | Compare missed harm, unnecessary refusals, time to useful help and worst individual outcomes. A high retrieval score cannot compensate for exposing one person. |

Report recall at k, precision, missed counterexamples, false analogies, abstentions, disagreements, reproducibility and uncertainty. Compare the grid, temporal variants and uncompressed reference. Reject compression that loses a required ordering or individual constraint. Report retrieval latency separately from record loading, verification, deliberation and end-to-end response.

**Sizing hypothesis.** A dense 128 × 128 grid with five channels at two bytes per cell requires 163,840 bytes or 160 KiB per experience. One million such grids require about 152.6 GiB. A 256-coordinate recognition vector at two bytes per coordinate needs 512 bytes, about 488.3 MiB per million. These are payload calculations. They exclude context, indexes, alignment, caches, backups, Karaf and model memory. A flat million-vector scan touches 256 million coordinates per query.

Benchmark cold and warm lookups, median and tail latency, throughput, peak resident memory, disk usage and restart time on the target Intel MacBook Pro with Colibri and Qwen active. Treat operation within the discussed 8 GB memory budget and microsecond retrieval as hypotheses. Publish measured limits and the point at which compression damages ethical discrimination.

## Decisions still open {#open}

Which properties are essential across domains? Which temporal distinctions survive compression? How should weights be calibrated and revised? When should two flows merge or split? Who can authorize retention and independent verification? Which minimum context permits comparison after removal? What latency and error rates are acceptable for each high-stakes case?

Start with the [deferred ontology package](Intellectus_Ethical_Understanding_WBS.md#memory) after architecture acceptance. Resolve the meaning and evidence requirements before freezing storage formats or selecting a database. See the [architecture](architecture.md#memory) for the runtime boundary.
