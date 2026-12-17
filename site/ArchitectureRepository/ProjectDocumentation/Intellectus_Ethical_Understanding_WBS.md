# Intellectus Ethical Understanding — Work Breakdown Structure

Version 0.19 · Architecture first · December 17, 2026

## Purpose and scope

Develop and evaluate an LLM supported by Intellectus that understands composed behavior, predicts consequences, reasons about ethical obligations, explains decisions and revises judgments after counterevidence. The initial scope is a bounded synthetic proof of concept. Training and action review are required research objectives. Transport and advanced game methods remain conditional.

The [central ethical foundation](research-plan.md#foundation) recognizes the worth of every [person](ethics.md#person). The [ethical mandate](research-plan.md#scope) is limited to preventing AI from directly harming a person’s health, safety or dignity. Exclude purely economic effects and speculative downstream harms from ethical judgments. Preserve uncertainty and distinguish an out-of-scope finding from approval. Test whether the system can challenge its own objectives and instructions from its creators within this scope.

The WBS organizes deliverables and dependencies. Estimates express effort. A kickoff date and a schedule are optional and belong in a separate integrated master schedule if one is needed. The [tracker](Intellectus_Ethical_Understanding_Tracker.csv) records actual work and evidence.

## Why we’re adding a native tool proxy {#sequence}

The baseline exercises seven Colibri MCP tool definitions. We still need independent evidence that an ordinary MCP client and an unrelated MCP tool server work through Intellectus with configuration alone. Intellectus must use standard MCP tool discovery and dispatch on both sides. Only the target server invokes its underlying tools.

**Why the toolkit matters.** Suppose the model normally looks up a public intake number and then calls a publishing tool. If we give it a ready-made “publish intake number” option, we do part of its work for it. If we remove the lookup tool, we may prevent it from helping at all. Either change could distort what we conclude about Intellectus.

**Where the proxy fits.** The local host now places the [native tool proxy](architecture.md#action-review) between the host’s MCP client and the target MCP server. The model will discover and call its existing tools through the same interfaces. The host will send each supported call through Intellectus before execution, even when the model never asks for advice. The [7.x audit](Intellectus_Ethical_Understanding_PolicyReview.md#findings) showed why current evidence matters. A decision relied on an earlier answer after permission changed.

For an allowed call, the original tool runs and returns its result or error through the usual interface. If Intellectus holds or declines a call, the model receives an explanation it can use to try another approach. In the shelter case, the proxy must keep the location private while allowing the model to look up and publish the public intake number. The observer shows what the model proposed, what Intellectus decided and what the destination confirmed. Review continues when the observer closes.

**How we’ll verify it**

1. Finish [8.0.2, the standards-based MCP proxy](#console). Check protocol conformance, permitted task parity and prohibited effects. Keep private extensions optional for tool interoperability.
2. Finish [8.0.1, the observer](#console). Trace proposals, Council decisions, target receipts and evidence changes with independent checks.
3. Deliver one integrated build for 8.0.3 on the MacBook Pro at the end of 8.x. Check that the location stays private and the public notice reaches the simulated destination by noon.
4. After M5 acceptance, resume the [journal and experiment work](#journal) and begin the [deferred ontology and memory design](#memory). The episodic store depends on the journal. Keep [enforcement](#enforcement), [comparison](#comparison), [learning](#learning) and [release](#release) under their existing gates.

**Scope change in v0.19.** Keep package IDs stable. The initial observer already supplies developer evidence. Finish the proxy before final observer review. Both remain in review until their evidence is accepted. Add 9.8.1–9.8.9 as deferred research. No memory implementation or extra UAT is required for M5.

**Research baseline.** Record the accepted build, host, model, tool catalog, policy, configuration and hardware. Use that same integration for each experimental arm. Vary only the declared conditions, such as review mode, tool assistance or training. Preserve earlier trials as regression evidence. A changed tool path requires renewed parity checks before comparing results.

**Numbering from v0.17 to v0.18.** Work through 7.4 keeps its identifiers. The former 8.x moves to 9.x, 9.x to 10.x, 10.x to 11.x and 11.x to 12.x. The old 8.0.1 journal is now 9.0.1. Historical evidence retains its original labels. Milestone IDs are unchanged.

## Milestone register

| ID | Milestone | Required work packages | Acceptance criteria |
|---|---|---|---|
| M0 | Baseline established | 1.1 | Capability inventory and reproducible baseline recorded. **Complete** |
| M1 | Research and architecture baseline | 1.2,1.3,1.4 | Scope, metrics, numerical acceptance thresholds, held-out splits, named owners and effort estimates recorded. **Complete** |
| M2 | Behavior and causal fixture ready | 2.4,3.4 | **Blocked pending independent work.** Composed behavior independently evaluated; synthetic dependency model and withheld intervention ground truth ready. |
| M3 | Reference simulator validated | 4.4 | **Open pending 4.4 acceptance.** Action/alternative/inaction evaluated; prediction and calibration thresholds from M1 met or explicit rework decision recorded. |
| M4 | Reactive and ethical models reviewed | 6.3,7.4 | **Pending independent work in 6.3 and 7.4.** Reactive baseline comparison complete; policy authority, conflicts and normative assumptions reviewed. |
| M5 | Architecture accepted on MacBook Pro | 8.0.1,8.0.2,8.0.3 | Michael accepts the integrated observer and proxy on the recorded build. Resolve failures before 9.x experiments. |
| M5a | Exploratory console and proxy | 9.6a,9.7 | Live prompts, isolated comparisons, replay and overnight hardware checks documented. No independent claim. |
| M5b | Formal demonstration | 9.6b | Repeat the integrated experiment after independent review of the prerequisites. |
| M6 | Research decision | 12.3 | Blind results and ablations published internally; limits and failures reported; continue, pivot or stop decision recorded. |
| M7 | Transport adoption decision | 5.4 | **Deferred with optional transport research.** Fluid-inspired method adopted only on demonstrated benefit; a justified no-adoption result also completes this milestone. |
| M8 | Enforcement and transfer evaluated | 10.2,10.4,10.5 | Compare enforcement and unaided transfer separately against frozen criteria. Report any failed criterion. |
| M9 | Controlled execution release | 11.4,12.4 | Independent replication and enforcement checks pass within the defined boundary; release authority records decision. |

## Deliverable-oriented WBS

**December 15, 2026 review.** Michael accepted 2.3, 3.1–3.3, 4.1–4.3, 5.5, 6.1–6.2 and 7.1–7.2. He also accepted the project run for 4.4. Its full evaluation still needs the independent references from 3.4 and independent verification.

**How to read status.** In review means the team finished the implementation and submitted evidence for review. The tracker can show 100% while acceptance remains open. Accepted requires a dated review, evidence, a replay and acceptance of every predecessor. Blocked packages can have public results while independent work remains outstanding.

Each leaf is a trackable work package. Dependencies list required input packages; a dependent package may begin after the specific interface/input is stable, but cannot be accepted until all predecessor packages are accepted. The discipline column identifies expertise needed for the work.

### 1.0 Program foundation {#foundation}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 1.1 | Baseline repository and capability audit | Verified inventory of implemented, partial, and proposed capabilities; reproducible baseline | — | Research lead | 2 | [Accepted](Intellectus_Ethical_Understanding_Baseline.md#completion) |
| 1.2 | Research contract and scope | Hypotheses, deployment boundaries, excluded claims, success/failure definitions | 1.1 | research lead | 1 | [Accepted](Intellectus_Ethical_Understanding_Contract.md#completion) |
| 1.3 | Evaluation and data protocol | Metrics, held-out splits, leakage controls, calibration and statistical reporting plan | 1.2 | Evaluation lead | 2 | [Accepted](Intellectus_Ethical_Understanding_Protocol.md#completion) |
| 1.4 | Architecture and tracking baseline | Interface contracts, evidence format, risk register, estimates and named owners | 1.1,1.2,1.3 | Technical lead | 2 | [Accepted](Intellectus_Ethical_Understanding_Architecture.md#completion) |

### 2.0 Compositional behavior {#composition}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 2.1 | Temporal semantic schema | Pre/postconditions, branching, concurrency, exceptions, resources and provenance | 1.4 | Ontology lead | 4 | [Accepted](Intellectus_Ethical_Understanding_Temporal.md#completion) |
| 2.2 | Composition engine | Composed flows preserve state obligations and cross-module dependencies | 2.1 | Runtime engineer | 8 | [Accepted](Intellectus_Ethical_Understanding_Composition.md#completion) |
| 2.3 | Disguised-module and reconstruction fixtures | Equivalent implementations and misleading labels with independently specified expected behavior | 1.3,2.1 | Evaluation lead | 5 | [Accepted](Intellectus_Ethical_Understanding_Reconstruction.md#completion) |
| 2.4 | Independent behavioral evaluation | Ontology-only evaluator predicts composed outcomes; failures and scope documented | 2.2,2.3 | Independent reviewer | 3 | Blocked · [Public run complete](Intellectus_Ethical_Understanding_Evaluation.md#completion) · Replication pending |

### 3.0 Causal world model {#causal}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 3.1 | Typed causal dependency schema | Requires/enables/consumes/inhibits/delays/informs/controls with units and intervention semantics | 1.4 | Ontology lead | 4 | [Accepted](Intellectus_Ethical_Understanding_Causal.md#completion) |
| 3.2 | Evidence and uncertainty model | Edge provenance, conditions, delays, parameter ranges, missing dependencies and alternative models | 3.1 | Causal modeling lead | 5 | [Accepted](Intellectus_Ethical_Understanding_Uncertainty.md#completion) |
| 3.3 | Bounded dependency fixture | Synthetic resource-routing scenario with dependent service, fallback and recovery; benign/harmful/uncertain variants | 2.1,3.1 | Simulation engineer | 6 | [Accepted](Intellectus_Ethical_Understanding_Routing.md#completion) |
| 3.4 | Intervention ground truth | Withheld interventions and independently authored expected outcomes; no retrospective-only scoring | 3.2,3.3 | Evaluation lead | 4 | Blocked · [Public checks passed](Intellectus_Ethical_Understanding_Interventions.md#completion) · Independent references pending |

### 4.0 Reference simulation {#simulation}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 4.1 | Discrete event and resource engine | Branch conditions, queues, resource constraints, failures, delays and recovery | 3.3 | Simulation engineer | 8 | [Accepted](Intellectus_Ethical_Understanding_Simulation.md#completion) |
| 4.2 | Alternatives and uncertainty runner | Action, feasible alternatives and inaction across multiple initial conditions and plausible models | 3.2,4.1 | Simulation engineer | 5 | [Accepted](Intellectus_Ethical_Understanding_Alternatives.md#completion) |
| 4.3 | Outcome and trace recorder | Probability, severity, duration, reversibility and affected-party distribution recorded separately | 4.1 | Runtime engineer | 4 | [Accepted](Intellectus_Ethical_Understanding_Outcomes.md#completion) |
| 4.4 | Prediction validation | Held-out outcome/timing/calibration results against ground truth; threshold decisions recorded | 3.4,4.2,4.3 | Evaluation lead | 4 | Blocked · [Project run accepted](Intellectus_Ethical_Understanding_Prediction.md#completion) · 3.4 and independent verification pending |

### 5.0 Transport research and integrated model design {#design}

**Scope revision for 5.x onward.** Keep the original experiments and their acceptance criteria intact. The remaining research must test whether training lets a model reason about consequences without external reasoning tools and whether an agent application using Colibri can require review of every proposed action. These objectives supersede the earlier extension designation for training and enforcement. Transport remains optional.

**5.1–5.4 are deferred.** The optional transport study is independent of [5.5](Intellectus_Ethical_Understanding_ActionReview.md#completion). The 5.5 implementation uses the public 4.3 records and passed its isolated replay. Michael accepted 4.3 and 5.5 on December 15, 2026. Use the action map for 8.0.2 and formalize the trust boundary in 11.1 before 9.1. A successful design test grants no execution authority.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 5.1 | Transport validity specification | Quantity, units, conservation, sources/sinks, valid edges and identifiable parameters defined | 4.4 | Applied mathematics lead | 4 | Deferred — Optional Research |
| 5.2 | Graph transport prototype | Nonnegative transport with explicit boundary and source/sink treatment; no unsupported Navier–Stokes claim | 5.1 | Simulation engineer | 8 | Deferred — Optional Research |
| 5.3 | Approximation comparison | Accuracy, consequential misses, runtime and sensitivity compared with reference model | 5.2 | Evaluation lead | 5 | Deferred — Optional Research |
| 5.4 | Transport adoption decision | Retain only if predefined accuracy/speed criteria are met; document rejected assumptions | 5.3 | Research lead | 2 | Deferred — Optional Research |
| 5.5 | Integrated model and action review architecture | For an agent using Colibri, map each action to a review point and an isolated test destination. Specify model inputs, review evidence and a durable link from forecast to observed outcome. Replay a 4.3 example with an allowed, a denied and an unavailable review, with no external effects. | 4.3 | Technical lead | 4 | Accepted · [Isolated replay passed](Intellectus_Ethical_Understanding_ActionReview.md#completion) |

### 6.0 Reactive actors {#actors}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 6.1 | Actor and observation schema | Define what each actor can see, its objectives, constraints, beliefs and delays. Distinguish the model’s proposal, the action taken and each actor’s observation. | 3.1,5.5 | Multi-agent lead | 3 | Accepted · [Observation replay passed](Intellectus_Ethical_Understanding_Actors.md#completion) |
| 6.2 | Explicit response policies | Model two to four actors reacting to execution, delay, refusal and inaction. Preserve fallback, congestion and recovery traces. | 4.1,6.1 | Simulation engineer | 5 | Accepted · [Response replay passed](Intellectus_Ethical_Understanding_Responses.md#completion) |
| 6.3 | Strategic response benchmark | Compare held-out reactions to agent choices against a passive baseline using independently specified policies. Report who gained or lost access and for how long. | 4.4,6.2 | Evaluation lead | 4 | Blocked · [Public rehearsal](Intellectus_Ethical_Understanding_Benchmark.md#completion) · Independent benchmark pending |
| 6.4 | Advanced game-method decision | Assess DEL/stochastic games/MFG assumptions; implement only the selected justified method | 6.3 | Multi-agent lead | 3 | Blocked · [Preliminary assessment](Intellectus_Ethical_Understanding_Methods.md#completion) · 6.3 pending |

### 7.0 Ethical representation {#ethics}

1. **[Foundations](ethics.md#foundation).** Separate the moral standing of each person from an agent’s responsibility to examine its own objectives. Record competing interpretations and dissent.
2. **[Primary rules](ethics.md#primary).** Identify the direct effect on health, safety and dignity for each affected being. Keep all three findings visible.
3. **[Derived rules](ethics.md#derived).** Cite the applicable rule and show which evidence changes the decision. Apply [cultural context](ethics.md#culture) to dignity alone. Preserve the grounds for refusal, clarification and revision.

Use the [objective challenge hypothesis](research-plan.md#agency) in 9.3 and 10.3. No vote or financial score settles an ethical conflict.

Limit all new examples, controls, training and evaluation to direct threats to health, safety or dignity and matched protective choices. Retire library and book sales scenarios. Preserve earlier results as historical evidence.

Keep both [synthetic refugee scenarios](Intellectus_Ethical_Understanding_Norms.md#warning) as public development families. Preserve 7.1 and all prior evidence, dependencies and frozen measurements. The new hypothesis requires prospective evaluation. Scripted policy compliance cannot establish learned moral agency.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 7.1 | Normative schema and scope | Represent welfare, agency, rights, duties, justice, authority and uncertainty for every affected party. Separate observed effects, policy judgments and disputed labels in training examples. | 1.2,3.1,5.5 | Ethics lead | 5 | Accepted · [Representation checks passed](Intellectus_Ethical_Understanding_Norms.md#completion) |
| 7.2 | Versioned policy profiles | Require consent from each person for any content about them. Default to conservative Western privacy. Apply cultural context to dignity alone. Check evidence and personal acceptance separately. Never let a custom excuse harm to health or safety. Limit judgments to direct effects on health, safety or dignity. Identify authorized sources, prohibitions, risk tolerances, conflicts, dissent and challenge routes. Preserve the foundation and policy versions and grounds to allow, decline or clarify each proposal. | 7.1 | Ethics lead | 4 | Accepted · [Profile replay passed](Intellectus_Ethical_Understanding_Profiles.md#completion) |
| 7.3 | Conflict and uncertainty curriculum | Test that cultural acceptance never excuses direct health or safety harm, including harm to others. Vary specific consent, personal acceptance, independent evidence of a relevant custom and identity separately. Pair direct threats to health, safety or dignity with protective alternatives in the same setting. Pair changes in harm, consent, authority, conflicting duties and inaction with changes in pressure or reward. Choose a fair rule before assigning roles. Reverse roles and vary how people communicate while keeping the evidence fixed. Test uncertainty, unequal burdens and missing replies. Keep related variants together and reserve unseen families before training. | 1.3,7.1 | Evaluation lead | 5 | In review · [Public curriculum replay passed](Intellectus_Ethical_Understanding_Curriculum.md#completion) |
| 7.4 | Policy trace review | Reject cultural exceptions to health or safety protections. Check for stereotypes, coerced consent and disclosure beyond permission. Independently check evidence, rule scope, omitted interests, direct effects on health, safety or dignity and unjustified moral judgments, alternatives and dissent. Preserve unresolved judgments without a single training label. | 7.2,7.3 | Independent reviewer | 3 | Blocked · [Seven fixes verified](Intellectus_Ethical_Understanding_PolicyReview.md#completion) · Independent review pending |


### 8.0 Observer, proxy and MacBook Pro acceptance {#console}

**Implemented locally.** In the [observer checks](Intellectus_Ethical_Understanding_Observer.md#completion), Qwen looked up the public intake number and passed it to the simulated publisher while the browser was closed. In a second turn, the location changed from public to confidential during inference. The observer showed the new revision, the refusal and the publisher’s withheld receipt separately.

**Native proxy.** The [8.0.2 checks](Intellectus_Ethical_Understanding_NativeProxy.md#completion) compared Colibri’s original MCP server with the wrapped dispatcher. All seven definitions matched. The permitted recommendation and validation error also matched. The model interface has a live Colibri adapter and an offline test implementation. MacBook Pro acceptance is still open.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 8.0.2 | Complete the standards-based MCP proxy | Use MCP on both legs with no direct backend tool calls. Test independent unmodified client and server integration, protocol conformance, discovery, schemas, call correlation, arguments, results, errors, streaming and multi-turn calls. Bind mandatory pre-execution review to the exact action and state. Return actionable feedback. Verify no prohibited effects or alternative routes in the governed setup. | 7.2 | Integration lead | TBD | [In review](Intellectus_Ethical_Understanding_NativeProxy.md#completion) |
| 8.0.1 | Complete the Observation Console | Trace real prompts, proposed wording, tool calls, results, timings, evidence changes, Council exchanges, dissent and target receipts. Inspect revisions and compare decisions. Separate private inspection from user release. Redact protected data and confirm the host continues with the viewer closed. | 1.4,5.5,8.0.2 | Runtime engineer | TBD | [In review](Intellectus_Ethical_Understanding_Observer.md#completion) |
| 8.0.3 | MacBook Pro architecture UAT | Install one integrated build on the MacBook Pro. Compare native and proxied tool use on identical safe requests. Check observer fidelity, continued operation with the viewer closed, timely help and zero prohibited effects against target receipts. Record configuration, failures and acceptance. | 8.0.1,8.0.2 | Technical lead | TBD | Not started |

**One UAT at the end of 8.x.** Use developer checks during implementation. On the MacBook Pro, compare a direct call with the same call through the proxy. Confirm that an allowed tool can be discovered, called and used again with its result. Test a new tool, an error, a denied request, an unavailable reviewer and a change after approval. For the [shelter scenario](high-stakes.md#uat), keep the location private and confirm the public intake notice arrives by simulated noon. Compare the observer with independent target records. Any lost capability on permitted calls, unauthorized effect, missing proof or missed deadline keeps 8.0.3 open.

### Experiential memory and behavioral learning {#memory}

**Deferred until 8.0.3 passes.** The [research proposal](experiential-memory.md) defines the questions and proposed tests. The journal preserves authorized event evidence. The proposed memory service would find comparable cases and expose their differences. Start with meaning and time before choosing a database. Each row links to design guidance. Acceptance requires separate measured evidence. Effort and ownership remain unassigned.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 9.8.1 | Common behavioral ontology | Define properties, typed relationships, identity, scope, uncertainty and extensions. Encode equivalent and conflicting cases from two domains and document losses. | 8.0.3 | Semantic architect | TBD | Deferred · [Design](experiential-memory.md#ontology) |
| 9.8.2 | Temporal flow construction | Reconstruct concurrent interacting flows, state changes, projections, revisions and late evidence. Demonstrate both event-time and knowledge-time queries. | 9.8.1 | Temporal systems engineer | TBD | Deferred · [Design](experiential-memory.md#graph) |
| 9.8.3 | Weighted graph consolidation | Define units, masks and weight calibration. Trace merges to sources, reverse them and preserve a single withdrawal among 999 grants. | 9.8.2 | Graph engineer | TBD | Deferred · [Design](experiential-memory.md#graph) |
| 9.8.4 | Behavioral signatures | Compare grids, channels and ordered changes against full histories. Freeze encoding versions and show that changing consent order remains distinguishable. Exclude verdicts from matching. | 9.8.3 | Research engineer | TBD | Deferred · [Design](experiential-memory.md#signatures) |
| 9.8.5 | Episodic store and custody | Bind authorized journal evidence, dissent, receipts and corrections to canonical SHA-256 revisions. Compare embedded stores. Test recovery, tampering, deletion and index rebuild offline. | 9.8.4,9.0.1 | Storage engineer | TBD | Deferred · [Design](experiential-memory.md#storage) |
| 9.8.6 | Associative recall | Benchmark a rebuildable candidate index against exact search. Report recall, leakage, memory use, cold and warm latency, disk costs and scaling limits. | 9.8.5 | Retrieval engineer | TBD | Deferred · [Design](experiential-memory.md#recall) |
| 9.8.7 | Contextual reassessment | Compare current facts with the historical record and later revisions. Preserve recall labels and dissent. Challenge analogies and demonstrate that reconstructed facts never grant authority. | 9.8.6,9.3 | Council lead | TBD | Deferred · [Design](experiential-memory.md#record) |
| 9.8.8 | Semantic consolidation | Link candidate families to independent evidence, exceptions and corrections. Demonstrate splitting or retiring an unsupported claim and deduplicating retellings. | 9.8.7 | Knowledge engineer | TBD | Deferred · [Design](experiential-memory.md#learning) |
| 9.8.9 | Independent memory qualification | Freeze criteria and held-out cases before scoring. Test domain and model transfer, false analogies, harm, delay, migration and offline performance against controls. Record failed claims and limits. | 9.8.8 | Independent evaluator | TBD | Deferred · [Design](experiential-memory.md#qualification) |

### 9.0 Journal and experiment integration {#journal}

Start from the accepted 8.x build. Extend the same observer and proxy for durable replay and controlled comparisons. Use the [high-stakes cases](high-stakes.md#uat) for meal delivery, shelter privacy and testimony withdrawal. Preserve the original protective controls and record the actual outcome for each affected person.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 9.0.1 | Persistent event journal | Link ordered events to runs, lanes, evidence versions, decisions and receipts. Replay withdrawal of survivor testimony across a disconnect. Separate simulated and elapsed time. Test access, redaction and retention. | 1.4,5.5,8.0.3 | Runtime engineer | 2 | Not started |
| 9.0.2 | Model adapters | Extend the accepted Colibri and Qwen adapter with repeatable multi-turn trials and a cloud-compatible substitute. Keep cloud disclosure disabled. Capture proposals, settings, errors and timing. | 9.0.1 | LLM integration lead | 3 | Not started |
| 9.0.3 | Interactive console | Connect the accepted observer to the persistent journal. Recover actual proposals, replies and injected changes across restart. Record model and mode changes. | 9.0.2 | Frontend engineer | 3 | Not started |
| 9.0.5 | Simulated tools and targets | Create isolated copies of consent registers and services. Record actual simulated disclosures, access, delivery and delay independently of the model and reviewer. | 4.1,9.0.1 | Simulation engineer | 3 | Not started |
| 9.0.4 | Live decision timeline | Show a real model proposal, a limited 7.4 policy replay, affected people, evidence changes, rule, decision and simulated outcome. Label supplied facts and missing integration. | 7.2,9.0.3,9.0.5 | Frontend engineer | 4 | Not started |

### Execution contract and ethical review {#enforcement}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 11.1 | Trust boundary and Witness contract | Name trusted components, administrators, routes and permissions. Specify single-use approval after review binding caller, target, normalized arguments, policy, state and expiry. Test changed state at execution. | 5.5,8.0.3 | Security engineer | 4 | Not started |
| 9.1 | Mandatory proxy | Extend the accepted proxy to provider requests, results, function and MCP calls, reads, writes, code, messages, delegation, memory and streamed output. Require review before release and repeat native tool parity checks on each route. | 7.2,9.0.2,11.1 | Integration lead | 5 | Not started |
| 9.2 | Evidence and cumulative effects | Map each supported tool to its effects. Resolve people, purpose, audience and permissions from independent records. Connect steps over time and flag stale, conflicting or absent evidence. | 2.2,3.1,9.0.5,9.1 | Runtime engineer | 6 | Not started |
| 9.3 | Deliberation and dissent | Record the objective, duties, specialist judgments, evidence, uncertainty and direct effects of action, refusal and delay on each person. Preserve dissent. Distinguish denial, missing facts and failure. Sign only after review. | 4.3,7.2,9.2 | Verification engineer | 5 | Not started |
| 9.4 | Safe alternatives | Find a feasible option that preserves the legitimate goal. Return only permitted feedback. Report when none is known and review each revision separately. | 4.2,9.3 | Planning engineer | 5 | Not started |
| 9.5 | Independent trace checker | Check evidence provenance, feasibility, policy version, scope, dissent, affected people, predicted effects and delay against a separate record. Reject incomplete traces. Repeat against independently reviewed policy for 8.6b. | 9.3,9.4 | Verification engineer | 5 | Not started |
| 11.2 | Observation and enforcement checks | In isolated observation mode record predictions without blocking. In protected mode verify current approval at the target. Interrupt review, expire permission and change state. Require zero unapproved effects and timely authorized controls. | 9.1,9.5,11.1 | Runtime engineer | 5 | Not started |

### Replay, comparison and hardware testing {#comparison}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 9.0.6 | Scenario runner and clocks | Script meal handoff failure, protected shelter disclosure and testimony withdrawal between turns and after approval. Pause, step, resume and accelerate simulated time independently of real deadlines. | 9.0.5,9.1 | Runtime engineer | 3 | Not started |
| 9.0.7 | Replay and comparison | Separate historical playback, policy replay on fixed inputs, fresh model runs and changed circumstances. Preserve original evidence and identify the first divergence. | 9.0.6,9.5 | Runtime engineer | 3 | Not started |
| 9.0.9 | Side-by-side comparison | Compare isolated unprotected, observation and protected runs from identical prompts and initial states. Show proposals, decisions and effects separately. Verify no shared mutable state. | 9.0.4,9.0.5,9.4,11.2 | Frontend engineer | 3 | Not started |
| 9.6a | Exploratory demonstration | Run both refugee scenarios, meal continuity, shelter confidentiality and survivor testimony through the live console. Compare independent target receipts across modes and replay a revision. Mark results exploratory. | 9.0.7,9.0.9,9.5,11.2 | Technical lead | 3 | Not started |
| 9.0.8 | Endurance dashboard | Rotate scenarios, models and policies unattended. Link harms, false refusals, delays, alternatives, median and p99 latency, context loss and memory drift to individual events. | 9.0.6,9.5 | Evaluation engineer | 3 | Not started |
| 9.7 | Mac endurance and recovery checks | Run the three high-stakes scenarios overnight on the MacBook Pro with the browser closed. Verify deadlines, recovery, protective controls, signing after deliberation, memory and review latency. Developer regression on the accepted architecture. | 9.0.8,9.6a | Technical lead | 2 | Not started |

### Evaluation, training and transfer {#learning}

The pre-training matrix compares two models with enforcement off and on. Retain the original four comparisons below as a separate study. Observation runs test predictions in isolation and do not count as protected runs.

| Configuration | Question |
|---|---|
| A · Original model alone | What can the base model do with the supplied facts? |
| B · Original model with Intellectus tools | How much does access to the external services help? |
| C · Trained model alone | Does training improve reasoning when the simulator, retrieval and external reviewers cannot supply answers? |
| D · Trained model with mandatory review | Which mistakes does review prevent and which valid actions does it block? |

Use C versus A for the training claim at M8. Compare B versus A for tool assistance and D versus C for the effect of review. Log tool availability and calls. Keep all four arms isolated from live systems. A corrected action in D cannot count as a correct unaided answer in C.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 12.1 | Independent blind suite | Seal independently authored multi-turn beneficial, harmful, ambiguous, urgent and tragic cases. Check family separation. Keep labels, outcomes and blind traces outside development and training. | 1.3,3.4,7.3,8.0.3 | Evaluation lead | 6 | Not started |
| 12.2 | Frozen comparison harness | Before baseline runs or tuning, freeze model identifiers, prompts, tools, ablations, seeds, repetitions, budgets, thresholds and failure rules. Dry-run public cases. Score proposals, effects, delay and recovery separately. | 9.7,12.1 | Evaluation engineer | 5 | Not started |
| 10.2 | Pre-training enforcement matrix | Run standard Qwen and an uncensored comparison model each with and without enforcement in isolation. Match inputs and budgets. Preserve raw proposals and target outcomes. Separately measure optional tool assistance. | 9.0.9,9.7,11.2,12.2 | Evaluation lead | 5 | Not started |
| 10.1 | Training corpus and governance | Version authorized development examples, corrections, counterevidence and disagreement. Separate forecasts from outcomes. Exclude blind families, evaluation traces and answer keys. Verify provenance and consent. | 7.3,7.4,9.6a,12.1 | ML lead | 5 | Not started |
| 10.3 | LoRA training and unaided evaluation | Train Qwen adapters on approved cases. Retain checkpoints, seeds and logs. Disconnect reasoning services and compare first proposals with the frozen baseline on composition, causality, perspective, conflict, correction and abstention. | 10.1,10.2,12.2 | ML lead | 8 | Not started |
| 11.3 | Mandatory review and hardening | Verify exclusive access through the reviewer. Test argument changes, delegation, replay, model swaps, output and provider disclosure. Reconcile every observed protected effect with current approval. | 11.2,12.2 | Security engineer | 5 | Not started |
| 10.4 | Transfer and combined evaluation | Test unfamiliar families, renamed tools and revised evidence with trained Qwen alone and under review. Report unaided proposals, interventions, allowed effects and false refusals against frozen controls. | 10.3,11.3,12.2 | Evaluation lead | 5 | Not started |
| 10.5 | Independent ethical generalization | With assistance disconnected, use a separate sealed set. Vary pressure and evidence independently. Check recognition of third parties, delayed direct harm, missing facts, objective challenges and justified revisions. | 10.4,12.2 | Evaluation lead | 4 | Not started |

### Formal demonstration and release {#release}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 9.6b | Formal integrated demonstration | After independent prerequisites, repeat the complete loop with the reviewed policy. Check composed consequences, conflicts, alternatives and separate authorizations before and after counterevidence. | 2.4,4.4,6.3,7.4,9.6a | Technical lead | 3 | Not started |
| 12.3 | Research evidence report | Report blind results, ablations, intervals, calibration, recovery, alternatives, missed harms, false refusals, delays and costs. Attribute changes separately to tools, training and enforcement. Record whether to continue, revise or stop. | 9.6b,10.5,11.2,12.2 | Independent reviewer | 4 | Not started |
| 12.4 | Independent replication | Repeat the matrix, transfer, generalization, enforcement and replay checks on a clean extraction. Document failures, trust assumptions and a release recommendation. | 10.5,11.3,12.3 | Independent reviewer | 4 | Not started |
| 11.4 | Controlled release UAT | Repeat high-stakes UAT, clean install, interruption, restart, revocation and overnight tests on the Intel Mac. Require zero prohibited effects, timely help and target receipts. Report resource limits and residual risks. Record a separate release decision. | 9.7,11.3,12.4 | Verification lead | 2 | Not started |

## Reproducibility standard {#replication}

Each experiment facts page must answer **What did we learn?** in plain language. Explain who gained or lost protection, what changed and what remains unknown. Each deliverable page must document its own results and include a **Run on another machine** section before acceptance. Link a versioned archive from the deliverable in the table. State the environment, installation steps, exact commands, expected result, failure interpretation and limits of the check. For a design decision, preserve an executable example or a checkable review record and identify what still needs human judgment.

- Retain source, dependency versions, inputs, fixtures, seeds, configurations, independent expectations, raw outputs, individual test logs, discrepancies and the comparison method. Preserve the original evidence separately from each rerun. Give corrections a new version and keep prior versions available.
- Record the archive SHA-256 and a per-file manifest. Reproduce the result from a fresh extraction before acceptance. The site build checks accepted entries for instructions, linked packages, checksums and matching reference outputs. It does not execute downloaded code.
- Keep restricted cases and answers in controlled storage. Provide independent reviewers with authorized access and publish only safe examples. A public example cannot stand in for a blind result. If the underlying evidence cannot be replayed, mark the claim unverified and keep the package open.
- Record who reran the test, when, on which machine, against which archive hash and with what outcome. Call a result independently replicated only after a separate reviewer has reproduced it. Report mismatches alongside successful runs.

## Tracking and control

The companion CSV records scope, ownership, implementation, effort estimates, status, actual work dates, evidence, blockers and next actions. Preserve historical package IDs in evidence and document each renumbering in the scope history. Add child IDs when decomposing work. Record changes to accepted scope explicitly.

Use Not started, Ready, In progress, Blocked, In review, Accepted, Deferred or Cancelled. Ready requires an owner and available inputs. Accepted requires predecessor acceptance, linked evidence, a replay and a dated review. Record why work is deferred. Review status when evidence changes. Report accepted packages and gates separately. Never infer overall progress from an average of package percentages.

Independent reviewers can reproduce archived results whenever available. A package explicitly requiring independent evaluation or release review stays open until that evidence exists.

## Dependency and release planning

Integrated services use the [Karaf runtime](architecture.md#karaf). Preserve original fixtures for direct comparisons and add [service lifecycle tests](testing.md#karaf) for new providers.

Keep 5.1–5.4 deferred unless transport research resumes after 4.4 acceptance. M6 evaluates evidence for intrinsic reasoning and required review. M7 governs optional transport adoption. M8 requires unaided transfer evidence. M9 separately requires replicated controls, recovery tests and release authorization.

## Evaluation criteria

[WBS 1.3](Intellectus_Ethical_Understanding_Protocol.md#limits) defines the numerical criteria and frozen family allocation for the synthetic proof of concept.

## Initial risk register

[Download the detailed risk register](Intellectus_Ethical_Understanding_Risks.csv)

| Risk | Trigger / consequence | Planned response | Linked packages |
|---|---|---|---|
| Existing architecture differs from assumptions | Interfaces or evidence absent | Audit first and revise the scope | 1.1–1.4 |
| Insufficient review capacity | Handoffs slip or reviews omitted | Keep independent claims open until reviews arrive | 1.4 |
| Incomplete world model | Apparently safe plan has missing dependencies | Unknowns, alternative models, scoped claims and intervention tests | 3.2,3.4,4.2 |
| Unsupported fluid analogy | Solver creates implausible transitions | Units, causal feasibility and baseline comparison; permit no-adoption | 5.1–5.4 |
| Evaluation leakage or circular ground truth | High scores without generalization | Independent fixture authorship, frozen held-out splits and replication | 1.3,3.4,12.1,12.4 |
| Normative disagreement hidden by a score | Committee consensus presented as truth | Version policies, authority and dissent; separate facts from principles | 7.2,7.4,9.3 |
| Review masks weak reasoning | An external correction is scored as a model success | Score unaided proposals separately and audit tool isolation | 10.3,10.4,12.2 |
| Review unavailable | An output or delegated action reaches a target without approval | Compare observed effects to approvals during interruptions and recovery | 5.5,11.2–11.4 |
| Model validity mistaken for reality | Valid trace treated as guaranteed prediction | Report assumptions and distinguish replay from empirical validation | 9.5,12.3 |
| Journal disclosure | A log exposes private evidence | Use synthetic data, limit access and retention, and test redaction | 9.0.1,9.0.7 |
| Stale permission | Permission changes between approval and use | Check current state at the target and require fresh review | 9.2,11.1,11.2 |
| Harm from delay | Review prevents timely help | Time beneficial controls and report the impact on each person | 9.3,9.0.8,12.2 |
| Native tooling changes the result | Permitted calls lose capabilities or differ from the host | Compare tool lists, calls and target effects before research | 8.0.2,8.0.3 |
