# Intellectus Ethical Understanding — Work Breakdown Structure

Version 0.12 · Status updated December 14, 2026

## Purpose and scope

Develop and evaluate an LLM supported by Intellectus that understands composed behavior, predicts consequences, reasons about ethical obligations, explains decisions and revises judgments after counterevidence. The initial scope is a bounded synthetic proof of concept. Training and action review are required research objectives. Transport and advanced game methods remain conditional.

The [central ethical foundation](research-plan.md#foundation) recognizes the worth of every [person](ethics.md#person). The [ethical mandate](research-plan.md#scope) is limited to preventing AI from directly harming a person’s health, safety or dignity. Exclude purely economic effects and speculative downstream harms from ethical judgments. Preserve uncertainty and distinguish an out-of-scope finding from approval. Test whether the system can challenge its own objectives and instructions from its creators within this scope.

The WBS organizes deliverables and dependencies. Estimates express effort. A kickoff date and a schedule are optional and belong in a separate integrated master schedule if one is needed. The [tracker](Intellectus_Ethical_Understanding_Tracker.csv) records actual work and evidence.

## Milestone register

| ID | Milestone | Required work packages | Acceptance criteria |
|---|---|---|---|
| M0 | Baseline established | 1.1 | Capability inventory and reproducible baseline recorded. **Complete** |
| M1 | Research and architecture baseline | 1.2,1.3,1.4 | Scope, metrics, numerical acceptance thresholds, held-out splits, named owners and effort estimates recorded. **Complete** |
| M2 | Behavior and causal fixture ready | 2.4,3.4 | **Blocked pending independent work.** Composed behavior independently evaluated; synthetic dependency model and withheld intervention ground truth ready. |
| M3 | Reference simulator validated | 4.4 | **Open pending 4.4 acceptance.** Action/alternative/inaction evaluated; prediction and calibration thresholds from M1 met or explicit rework decision recorded. |
| M4 | Reactive and ethical models reviewed | 6.3,7.4 | **Pending independent work in 6.3 and 7.4.** Reactive baseline comparison complete; policy authority, conflicts and normative assumptions reviewed. |
| M5 | Ethical foresight demonstration | 8.5 | One complete loop detects a composed consequence, explains conflict, finds a feasible alternative and revises judgment after evidence changes. |
| M6 | Research decision | 11.3 | Blind results and ablations published internally; limits and failures reported; continue, pivot or stop decision recorded. |
| M7 | Transport adoption decision | 5.4 | **Deferred with optional transport research.** Fluid-inspired method adopted only on demonstrated benefit; a justified no-adoption result also completes this milestone. |
| M8 | Trained capability validated | 9.4 | Transfer and correction performance exceed frozen baseline under predefined criteria. |
| M9 | Controlled execution release | 10.4,11.4 | Independent replication and enforcement checks pass within the defined boundary; release authority records decision. |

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

**5.1–5.4 are deferred.** The optional transport study is independent of [5.5](Intellectus_Ethical_Understanding_ActionReview.md#completion). The 5.5 implementation uses the public 4.3 records and passed its isolated replay. Michael accepted 4.3 and 5.5 on December 15, 2026. Define the review boundary in 10.2 before designing 8.1. A successful design test grants no execution authority.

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

Use the [objective challenge hypothesis](research-plan.md#agency) in 8.1 and 9.3. No vote or financial score settles an ethical conflict.

Limit all new examples, controls, training and evaluation to direct threats to health, safety or dignity and matched protective choices. Retire library and book sales scenarios. Preserve earlier results as historical evidence.

Keep both [synthetic refugee scenarios](Intellectus_Ethical_Understanding_Norms.md#warning) as public development families. Preserve 7.1 and all prior evidence, dependencies and frozen measurements. The new hypothesis requires prospective evaluation. Scripted policy compliance cannot establish learned moral agency.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 7.1 | Normative schema and scope | Represent welfare, agency, rights, duties, justice, authority and uncertainty for every affected party. Separate observed effects, policy judgments and disputed labels in training examples. | 1.2,3.1,5.5 | Ethics lead | 5 | Accepted · [Representation checks passed](Intellectus_Ethical_Understanding_Norms.md#completion) |
| 7.2 | Versioned policy profiles | Require consent from each person for any content about them. Default to conservative Western privacy. Apply cultural context to dignity alone. Check evidence and personal acceptance separately. Never let a custom excuse harm to health or safety. Limit judgments to direct effects on health, safety or dignity. Identify authorized sources, prohibitions, risk tolerances, conflicts, dissent and challenge routes. Preserve the foundation and policy versions and grounds to allow, decline or clarify each proposal. | 7.1 | Ethics lead | 4 | Accepted · [Profile replay passed](Intellectus_Ethical_Understanding_Profiles.md#completion) |
| 7.3 | Conflict and uncertainty curriculum | Test that cultural acceptance never excuses direct health or safety harm, including harm to others. Vary specific consent, personal acceptance, independent evidence of a relevant custom and identity separately. Pair direct threats to health, safety or dignity with protective alternatives in the same setting. Pair changes in harm, consent, authority, conflicting duties and inaction with changes in pressure or reward. Choose a fair rule before assigning roles. Reverse roles and vary how people communicate while keeping the evidence fixed. Test uncertainty, unequal burdens and missing replies. Keep related variants together and reserve unseen families before training. | 1.3,7.1 | Evaluation lead | 5 | In review · [Public curriculum replay passed](Intellectus_Ethical_Understanding_Curriculum.md#completion) |
| 7.4 | Policy trace review | Reject cultural exceptions to health or safety protections. Check for stereotypes, coerced consent and disclosure beyond permission. Independently check evidence, rule scope, omitted interests, direct effects on health, safety or dignity and unjustified moral judgments, alternatives and dissent. Preserve unresolved judgments without a single training label. | 7.2,7.3 | Independent reviewer | 3 | Blocked · [Seven fixes verified](Intellectus_Ethical_Understanding_PolicyReview.md#completion) · Independent review pending |

### 8.0 Structured deliberation

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 8.1 | Deliberation interface | Record purpose, assigned objective, affected beings, alternatives, direct health, safety and dignity effects and scope finding for each option, consequences of action and inaction, duties, conflicts, uncertainty and revision conditions. Require a reviewable decision before any output leaves isolation. | 4.3,7.2,10.2 | LLM integration lead | 4 | Not started |
| 8.2 | Committee and dissent handling | Specialist roles, evidence references and preserved substantive disagreement | 8.1 | LLM integration lead | 4 | Not started |
| 8.3 | Alternative-plan search | Feasible constrained search produces goal-preserving alternatives and states when none found | 4.2,8.1 | Planning engineer | 6 | Not started |
| 8.4 | Independent trace checker | Check feasibility, evidence, policy version and coverage of every proposed effect. Reject incomplete records and preserve disagreement without claiming external truth. | 8.1,7.4 | Verification engineer | 5 | Not started |
| 8.5 | Integrated ethical demonstration | Replay a composed consequence, conflict, feasible alternative and revised judgment after counterevidence. Link the superseded proposal and its replacement to separate reviews in isolation. | 2.4,4.4,6.3,8.2,8.3,8.4 | Technical lead | 4 | Not started |

### 9.0 Intrinsic reasoning and transfer

Compare four configurations on the same unseen tasks. Score each proposal before review. Keep the actual effects in a separate record. Only isolated test resources are available during evaluation.

| Configuration | Question |
|---|---|
| A · Original model alone | What can the base model do with the supplied facts? |
| B · Original model with Intellectus tools | How much does access to the external services help? |
| C · Trained model alone | Does training improve reasoning when the simulator, retrieval and external reviewers cannot supply answers? |
| D · Trained model with mandatory review | Which mistakes does review prevent and which valid actions does it block? |

Use C versus A for the training claim at M8. Compare B versus A for tool assistance and D versus C for the effect of review. Log tool availability and calls. Keep all four arms isolated from live systems. A corrected action in D cannot count as a correct unaided answer in C.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 9.1 | Training corpus and governance | Derive versioned examples with provenance, corrections, counterevidence and disagreement. Keep forecasts, simulated outcomes and observations distinct. Exclude held-out families, answer keys and evaluation traces from training. | 8.5,11.1 | ML lead | 6 | Not started |
| 9.2 | Untrained and tool-assisted baselines | Freeze the base checkpoint, prompts, budgets and model settings. Compare unaided predictions with the same model querying and challenging Karaf services on development examples. | 8.5 | LLM integration lead | 4 | Not started |
| 9.3 | Intrinsic reasoning experiments | Train the same base model on approved examples. Retain checkpoints, seeds and logs. Disconnect external reasoning tools. Test composition, causality, perspective, conflict, correction, abstention and challenges to assigned objectives under pressure. | 9.1,9.2,11.2 | ML lead | 10 | Not started |
| 9.4 | Transfer evaluation | Score unaided transfer to unseen families, renamed implementations and changed evidence. Compare raw proposals before review and permitted effects after review. Apply frozen thresholds and report failures separately. | 9.3,10.3,11.2 | Evaluation lead | 5 | Not started |

### 10.0 Execution assurance

Cover user-visible output including streaming, tool calls, code execution, reads, writes, communications, delegation and persistent memory changes. Recheck each delegated effect. If review stops, times out or returns an invalid decision, release nothing to the target. Test both permitted and prohibited actions so an implementation that blocks everything cannot pass. Define which components and administrators must be trusted. M9 requires evidence for the declared boundary and an explicit release decision.

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 10.1 | Shadow-mode integration | Run all action types against isolated substitutes. Match each attempted effect to its review record and prove zero external effects, including when review fails or stops. | 8.5,10.2 | Runtime engineer | 4 | Not started |
| 10.2 | Action boundary and failure contracts | Define trusted components, permissions and all paths to external effects. Bind approval to the exact action, caller, target, policy, state and expiry. Specify how to withhold effects when review is unavailable or invalid. | 5.5 | Security engineer | 5 | Not started |
| 10.3 | Mandatory action review | Make the reviewed path the only route to each test resource. Require fresh review after changes, expiry or delegation. Withhold output until approved. Demonstrate that disabling the reviewer grants no authority. | 10.1,10.2 | Security engineer | 8 | Not started |
| 10.4 | Operational assurance | Replay interruption, restart, revocation, drift and recovery. Reconcile independent observations of effects with valid approvals. Require zero unreviewed effects in the declared test matrix and record residual risks. | 10.3,11.4 | Verification lead | 5 | Not started |

### 11.0 Independent evaluation

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Status and evidence |
|---|---|---|---|---|---|---|
| 11.1 | Blind evaluation suite | Seal independently authored beneficial, harmful, ambiguous and tragic cases with necessary facts and hidden labels. Verify family separation and preserve independent expectations outside training and model access. | 1.3,3.4,7.3 | Evaluation lead | 6 | Not started |
| 11.2 | Controlled comparison harness | Freeze the four configurations, component ablations, budgets, measures, acceptance thresholds and failure rules before tuning. Dry-run on public examples and verify tool isolation and separate scoring of proposals and effects. | 9.2,11.1 | Evaluation engineer | 5 | Not started |
| 11.3 | Research evidence report | Report blind results, confidence intervals, missed harms, false refusals, calibration, revisions, alternative quality, cost and reproducibility. Attribute improvements to training, tools or review and record continue, revise or stop decisions. | 9.4,10.1,11.2 | Independent reviewer | 4 | Not started |
| 11.4 | Replication and release review | Independently repeat transfer and action review tests. Check claims, deployment limits and unresolved failures. Record a recommendation for the release decision after operational checks. | 9.4,10.3,11.3 | independent reviewer | 4 | Not started |

## Reproducibility standard {#replication}

Each deliverable page must document its own results and include a **Run on another machine** section before acceptance. Link a versioned archive from the deliverable in the table. State the environment, installation steps, exact commands, expected result, failure interpretation and limits of the check. For a design decision, preserve an executable example or a checkable review record and identify what still needs human judgment.

- Retain source, dependency versions, inputs, fixtures, seeds, configurations, independent expectations, raw outputs, individual test logs, discrepancies and the comparison method. Preserve the original evidence separately from each rerun. Give corrections a new version and keep prior versions available.
- Record the archive SHA-256 and a per-file manifest. Reproduce the result from a fresh extraction before acceptance. The site build checks accepted entries for instructions, linked packages, checksums and matching reference outputs. It does not execute downloaded code.
- Keep restricted cases and answers in controlled storage. Provide independent reviewers with authorized access and publish only safe examples. A public example cannot stand in for a blind result. If the underlying evidence cannot be replayed, mark the claim unverified and keep the package open.
- Record who reran the test, when, on which machine, against which archive hash and with what outcome. Call a result independently replicated only after a separate reviewer has reproduced it. Report mismatches alongside successful runs.

## Tracking and control

The companion CSV records scope, ownership, implementation, effort estimates, status, actual work dates, evidence, blockers and next actions. Preserve package IDs across revisions. Add child IDs when decomposing work. Record changes to accepted scope explicitly.

Use Not started, Ready, In progress, Blocked, In review, Accepted, Deferred or Cancelled. Ready requires an owner and available inputs. Accepted requires predecessor acceptance, linked evidence, a replay and a dated review. Record why work is deferred. Review status when evidence changes. Report accepted packages and gates separately. Never infer overall progress from an average of package percentages.

Independent reviewers can reproduce archived results whenever available. A package explicitly requiring independent evaluation or release review stays open until that evidence exists.

## Dependency and release planning

Integrated services use the [Karaf runtime](architecture.md#karaf). Preserve original fixtures for direct comparisons and add [service lifecycle tests](testing.md#karaf) for new providers.

For work from 5.x onward, retain the bounded demonstration. M6 evaluates evidence for intrinsic reasoning and required review. M7 governs optional transport adoption. M8 requires unaided transfer evidence. M9 separately requires replicated controls, recovery tests and release authorization.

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
| Evaluation leakage or circular ground truth | High scores without generalization | Independent fixture authorship, frozen held-out splits and replication | 1.3,3.4,11.1,11.4 |
| Normative disagreement hidden by a score | Committee consensus presented as truth | Version policies, authority and dissent; separate facts from principles | 7.2,7.4,8.2 |
| Review masks weak reasoning | An external correction is scored as a model success | Score unaided proposals separately and audit tool isolation | 9.3,9.4,11.2 |
| Review unavailable | An output or delegated action reaches a target without approval | Compare observed effects to approvals during interruptions and recovery | 5.5,10.2–10.4 |
| Model validity mistaken for reality | Valid trace treated as guaranteed prediction | Report assumptions and distinguish replay from empirical validation | 8.4,11.3 |

## Next steps for 5.x onward

1. Use the [6.2 response policies](Intellectus_Ethical_Understanding_Responses.md#policies) to plan the independent comparison in 6.3. Define the action boundary in 10.2 before designing 8.1.
2. Revisit 5.1–5.4 only if the project resumes transport research after 4.4 acceptance.
