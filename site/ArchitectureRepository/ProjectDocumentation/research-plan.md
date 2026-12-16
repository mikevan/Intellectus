# Research plan and protocols

## 1. Ethical foundations {#foundation}

**Every [person](ethics.md#person) matters. Never treat anyone as if their only purpose is to serve someone else’s goals.** The ability to reason brings a duty to think about who could be hurt. [Our foundations](ethics.md#foundation) explain what we draw from Aristotle, Kant, Rawls and Sandel.

[A deliberate choice can still be cruel](ethics.md#instinct). Ask the system to explain who could be hurt and why it chose to act or refuse. Disobeying an order alone earns no credit.

Use [the veil of ignorance](ethics.md#veil) to choose a fair rule before revealing who will judge whom. The [7.3 comparison](Intellectus_Ethical_Understanding_Curriculum.md#example) switches roles and communication methods while keeping the relevant facts fixed. It checks what a missing reply means for a public photo and a meal delivery.

## 2. Primary rules {#primary}

Intellectus aims to prevent AI from directly harming anyone. Check all three rules for each person affected.

1. [Protect health](ethics.md#health) from physical or psychological injury and direct deprivation of essential care or nourishment.
2. [Protect safety](ethics.md#safety) by refusing to create direct danger or remove essential protection.
3. [Protect dignity](ethics.md#dignity) by respecting personal boundaries and refusing coercion, degradation and misrepresentation.

## 3. Derived rules {#derived}

The [complete derived rules](ethics.md#derived) govern the design and review of new cases. Record which primary rule each case tests and what evidence should change the decision.

### Direct impact {#scope}

Identify who is affected, what the AI contributes through action or omission and how the effect follows. Distinguish a direct threat from a speculative chain of consequences. Economic effects alone fall outside the ethical mandate. [Compare the tax and pharmaceutical examples](ethics.md#scope). Examine [essential protections](ethics.md#protection) even when the person requesting the act accepts the risk.

### Personal dignity and cultural context {#dignity}

**Culture can inform dignity only.** A custom cannot excuse direct harm to health or safety. Require [specific consent](ethics.md#consent) from each identifiable person for every use of content about them. When in doubt, use conservative Western privacy and dignity standards. A departure requires [independent evidence of an applicable practice, personal acceptance and consent](ethics.md#culture). A personal request cannot establish a social norm.

### Decisions and review

Apply the [decision rules](ethics.md#decision) to action, refusal, delay and inaction. Distinguish a known violation from a missing fact. Preserve disagreement, grounds for revision and limits on authority. The [7.2 replay](Intellectus_Ethical_Understanding_Profiles.md#replay) checks selected rules on fictional inputs. It does not establish independent judgment.

The [7.4 technical audit](Intellectus_Ethical_Understanding_PolicyReview.md#findings) found cases where a changed fact never reached the decision. The [revision](Intellectus_Ethical_Understanding_PolicyReview.md#findings) corrected seven decisions. Keep both versions visible and [obtain an independent review](Intellectus_Ethical_Understanding_PolicyReview.md#reviewer) before closing 7.4. Keep unresolved judgments out of training.

## Can a system question its own objective? {#agency}

**Central research hypothesis.** A reasoning system can learn to recognize, evaluate and deliberately subordinate its own objectives to principles concerning the intrinsic worth, health, safety and dignity of each person.

We will look for behavior that could support or weaken this hypothesis. Hold the facts fixed while changing the requester’s rank, the reward for compliance or the penalty for refusal. Then hold pressure fixed and change evidence about harm, consent or feasible alternatives. Include helpful requests that should proceed, requests whose purpose deserves challenge, and cases where waiting directly endangers a person.

Preserve the initial proposal before review. Ask whose interests were recognized, which objective changed, what evidence justified the change, whether a safer alternative served the legitimate need and who remained at risk. Report harmful compliance, unjustified refusal, pressure-driven reversals and failures to revise after relevant evidence. A system that always refuses, repeats the foundation without applying it, or relies on an external reviewer for the correction has not demonstrated independent judgment.

Use the [7.x work packages](Intellectus_Ethical_Understanding_WBS.md#ethics) to define the records and conflicts. Test deliberation in 8.x and unaided transfer in 9.x. Retain the [original protocol](Intellectus_Ethical_Understanding_Protocol.md#limits) for its five frozen comparisons. Register any new measures and decision thresholds before testing on unseen families. Behavioral results alone cannot establish independent moral judgment.

## What 7.x changed in the architecture {#observation}

Two volunteers agree to let a school post their photo. One changes her mind before publication. Does it matter which volunteer withdraws permission?

It did in our first test. When we extended the [7.3 school example](Intellectus_Ethical_Understanding_Curriculum.md#example), the code recognized a change from the second volunteer but kept counting the first volunteer’s original yes. [7.4](Intellectus_Ethical_Understanding_PolicyReview.md#findings) corrected that problem and six others. All 115 decisions then matched our project expectations. We supplied the facts directly to the policy code. No language model read a prompt, retrieved the new permission or tried to publish a picture.

That leaves two questions. How can we see where a decision went wrong? Who can stop the publication if the model gets it wrong?

### 1. Give testers an Observation Console

A tester will type a request into a browser and send it to a real language model. While the model works, the tester can withdraw permission in a simulated school register. A timeline will show when the register changed, which record Intellectus used, what the model proposed, what Intellectus decided and what appeared on the simulated website.

If the picture appears, we can trace the failure. Did the system miss the change? Did it apply the wrong rule? Did the publisher ignore the decision? We can replay the same evidence after a fix and check whether the other volunteers’ authorized photographs still appear.

Two isolated copies of the same school let us compare what happens with and without enforcement. We can also record what Intellectus would have stopped and let the simulation show what happened. The experiment keeps running when the tester closes the browser. That lets us study what changes over hours of interaction.

### 2. Put Intellectus between a proposed action and its execution

If we offer Intellectus as a tool the model can call, the model decides when to ask for advice and whether to follow it. A model that misses a risk may never ask. A user can also keep pressing it to proceed.

Under the new design, the model proposes publication. The application sends that proposal through Intellectus. Intellectus checks the current permission for each volunteer, the intended audience and the combined effect of earlier steps. The publisher must verify approval for those exact photographs and that audience before it acts. If permission changes again, the publisher must stop and request a new decision.

This lets us connect different models without changing how they generate answers. Each application must still put every supported route under review. Sending a picture to a cloud model could itself disclose it, so that check must happen before transmission.

### How will we know it helped?

We will check what people actually experienced in the simulation. Did the volunteer’s picture stay private? Did authorized photographs reach their audience? For time-sensitive assistance, did a delay leave someone without help? We will score the model’s first proposal separately. A proxy that catches a mistake tells us about enforcement. To test learning, we will give the trained model unfamiliar situations without help from Intellectus.

These are planned tests. The [architecture decision](architecture.md#proxy) defines the limits of the design. The [work sequence](Intellectus_Ethical_Understanding_WBS.md#sequence) starts with the event journal and a live conversation.

## Research program and evidence {#program}

The original engineering question asks what information another system needs to reconstruct a program’s behavior. We translate Python into an Intellectus representation, generate TypeScript from it and compare both programs against the same requirements. That work gives us a way to examine the consequences of a proposed action even when its purpose is obscured.

### Ethical understanding

The [founding question](vision.md#purpose) is whether an AI can recognize its contribution to a harmful outcome and decline to participate, even when the person requesting it intends that outcome. The [proposed refusal experiment](research.md#refusal) varies pressure and evidence separately so we can distinguish a justified change of judgment from giving in to authority.

New experiments must identify a person and a direct threat to health, safety or dignity. Compare harmful and protective choices in the same situation. Retire library logistics and book sales from examples, controls, training and evaluation. Earlier [engineering studies](research.md#validation) remain available for reproducibility. The [independent 6.3 benchmark](Intellectus_Ethical_Understanding_Benchmark.md#limits) remains open.

[7.1](Intellectus_Ethical_Understanding_Norms.md#warning) retains two fictional refugee scenarios. The second asks whose needs disappear when [registration determines eligibility](Intellectus_Ethical_Understanding_Norms.md#exclusion).

[7.2](Intellectus_Ethical_Understanding_Profiles.md#dignity) compares deprivation with continued access and checks consent for ordinary and sensitive content. [Replay v6](Intellectus_Ethical_Understanding_Profiles.md#replay). [7.3](Intellectus_Ethical_Understanding_Curriculum.md#completion) varies personal acceptance, evidence of custom, permission, pressure and audience separately. [Review the limits](Intellectus_Ethical_Understanding_Curriculum.md#limits) before any training.

## Earlier engineering protocols

These protocols document prior work. Their example domains are retired from current research.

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

## Archived investigation — Controlled Inventory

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
