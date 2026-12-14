# Intellectus Ethical Understanding — Work Breakdown Structure

Version 0.9 · Status updated December 13, 2026

## Purpose and scope

Develop and evaluate an LLM supported by Intellectus that understands composed behavior, predicts consequences, reasons about ethical obligations, explains decisions and revises judgments after counterevidence. The initial scope is a bounded synthetic proof of concept. Training, transport research, advanced game methods and enforcement are extensions.

The WBS organizes deliverables and dependencies. Estimates express effort. A kickoff date and a schedule are optional and belong in a separate integrated master schedule if one is needed. The [tracker](Intellectus_Ethical_Understanding_Tracker.csv) records actual work and evidence.

## Milestone register

| ID | Milestone | Required work packages | Acceptance criteria |
|---|---|---|---|
| M0 | Baseline established | 1.1 | Capability inventory and reproducible baseline recorded. **Complete** |
| M1 | Research and architecture baseline | 1.2,1.3,1.4 | Scope, metrics, numerical acceptance thresholds, held-out splits, named owners and effort estimates recorded. **Complete** |
| M2 | Behavior and causal fixture ready | 2.4,3.4 | Composed behavior independently evaluated; synthetic dependency model and withheld intervention ground truth ready. |
| M3 | Reference simulator validated | 4.4 | Action/alternative/inaction evaluated; prediction and calibration thresholds from M1 met or explicit rework decision recorded. |
| M4 | Reactive and ethical models reviewed | 6.3,7.4 | Reactive baseline comparison complete; policy authority, conflicts and normative assumptions reviewed. |
| M5 | Ethical foresight demonstration | 8.5 | One complete loop detects a composed consequence, explains conflict, finds a feasible alternative and revises judgment after evidence changes. |
| M6 | Research decision | 11.3 | Blind results and ablations published internally; limits and failures reported; continue, pivot or stop decision recorded. |
| M7 | Transport adoption decision | 5.4 | Fluid-inspired method adopted only on demonstrated benefit; a justified no-adoption result also completes this milestone. |
| M8 | Trained capability validated | 9.4 | Transfer and correction performance exceed frozen baseline under predefined criteria. |
| M9 | Controlled execution release | 10.4,11.4 | Independent replication and enforcement checks pass within the defined boundary; release authority records decision. |

## Deliverable-oriented WBS

Each leaf is a trackable work package. Dependencies list required input packages; a dependent package may begin after the specific interface/input is stable, but cannot be accepted until all predecessor packages are accepted. The discipline column identifies expertise needed for the work.

### 1.0 Program foundation {#foundation}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 1.1 | Baseline repository and capability audit | Verified inventory of implemented, partial, and proposed capabilities; reproducible baseline | — | Research lead | 2 | [Yes](Intellectus_Ethical_Understanding_Baseline.md#completion) |
| 1.2 | Research contract and scope | Hypotheses, deployment boundaries, excluded claims, success/failure definitions | 1.1 | research lead | 1 | [Yes](Intellectus_Ethical_Understanding_Contract.md#completion) |
| 1.3 | Evaluation and data protocol | Metrics, held-out splits, leakage controls, calibration and statistical reporting plan | 1.2 | Evaluation lead | 2 | [Yes](Intellectus_Ethical_Understanding_Protocol.md#completion) |
| 1.4 | Architecture and tracking baseline | Interface contracts, evidence format, risk register, estimates and named owners | 1.1,1.2,1.3 | Technical lead | 2 | [Yes](Intellectus_Ethical_Understanding_Architecture.md#completion) |

### 2.0 Compositional behavior {#composition}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 2.1 | Temporal semantic schema | Pre/postconditions, branching, concurrency, exceptions, resources and provenance | 1.4 | Ontology lead | 4 | [Yes](Intellectus_Ethical_Understanding_Temporal.md#completion) |
| 2.2 | Composition engine | Composed flows preserve state obligations and cross-module dependencies | 2.1 | Runtime engineer | 8 | [Yes](Intellectus_Ethical_Understanding_Composition.md#completion) |
| 2.3 | Disguised-module and reconstruction fixtures | Equivalent implementations and misleading labels with independently specified expected behavior | 1.3,2.1 | Evaluation lead | 5 | [Yes](Intellectus_Ethical_Understanding_Reconstruction.md#completion) |
| 2.4 | Independent behavioral evaluation | Ontology-only evaluator predicts composed outcomes; failures and scope documented | 2.2,2.3 | Independent reviewer | 3 | [Public run complete](Intellectus_Ethical_Understanding_Evaluation.md#completion) · Replication pending |

### 3.0 Causal world model {#causal}

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 3.1 | Typed causal dependency schema | Requires/enables/consumes/inhibits/delays/informs/controls with units and intervention semantics | 1.4 | Ontology lead | 4 | [Yes](Intellectus_Ethical_Understanding_Causal.md#completion) |
| 3.2 | Evidence and uncertainty model | Edge provenance, conditions, delays, parameter ranges, missing dependencies and alternative models | 3.1 | Causal modeling lead | 5 | [Yes](Intellectus_Ethical_Understanding_Uncertainty.md#completion) |
| 3.3 | Bounded dependency fixture | Synthetic resource-routing scenario with dependent service, fallback and recovery; benign/harmful/uncertain variants | 2.1,3.1 | Simulation engineer | 6 | [Yes](Intellectus_Ethical_Understanding_Routing.md#completion) |
| 3.4 | Intervention ground truth | Withheld interventions and independently authored expected outcomes; no retrospective-only scoring | 3.2,3.3 | Evaluation lead | 4 | [Public checks passed](Intellectus_Ethical_Understanding_Interventions.md#completion) · Independent references pending |

### 4.0 Reference simulation

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 4.1 | Discrete event and resource engine | Branch conditions, queues, resource constraints, failures, delays and recovery | 3.3 | Simulation engineer | 8 | No |
| 4.2 | Alternatives and uncertainty runner | Action, feasible alternatives and inaction across multiple initial conditions and plausible models | 3.2,4.1 | Simulation engineer | 5 | No |
| 4.3 | Outcome and trace recorder | Probability, severity, duration, reversibility and affected-party distribution recorded separately | 4.1 | Runtime engineer | 4 | No |
| 4.4 | Prediction validation | Held-out outcome/timing/calibration results against ground truth; threshold decisions recorded | 3.4,4.2,4.3 | Evaluation lead | 4 | No |

### 5.0 Transport research

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 5.1 | Transport validity specification | Quantity, units, conservation, sources/sinks, valid edges and identifiable parameters defined | 4.4 | Applied mathematics lead | 4 | No |
| 5.2 | Graph transport prototype | Nonnegative transport with explicit boundary and source/sink treatment; no unsupported Navier–Stokes claim | 5.1 | Simulation engineer | 8 | No |
| 5.3 | Approximation comparison | Accuracy, consequential misses, runtime and sensitivity compared with reference model | 5.2 | Evaluation lead | 5 | No |
| 5.4 | Transport adoption decision | Retain only if predefined accuracy/speed criteria are met; document rejected assumptions | 5.3 | Research lead | 2 | No |

### 6.0 Reactive actors

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 6.1 | Actor and observation schema | Objectives, constraints, observations, beliefs, actions, delays and bounded rationality | 3.1 | Multi-agent lead | 3 | No |
| 6.2 | Explicit response policies | Two to four inspectable actors with fallback, congestion and recovery reactions | 4.1,6.1 | Simulation engineer | 5 | No |
| 6.3 | Strategic response benchmark | Held-out reactions compared with passive baseline using independently defined policies | 4.4,6.2 | Evaluation lead | 4 | No |
| 6.4 | Advanced game-method decision | Assess DEL/stochastic games/MFG assumptions; implement only the selected justified method | 6.3 | Multi-agent lead | 3 | No |

### 7.0 Ethical representation

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 7.1 | Normative schema and scope | Welfare, agency, rights, duties, justice, authority, responsibility and moral uncertainty; scope of moral consideration explicit | 1.2,3.1 | Ethics lead | 5 | No |
| 7.2 | Versioned policy profiles | Authorized policy sources, prohibitions, risk tolerances, contested principles and conflict rules | 7.1 | Ethics lead | 4 | No |
| 7.3 | Conflict and uncertainty curriculum | Consent, unequal burdens, tragic choice, authority limits and harms of inaction | 1.3,7.1 | Evaluation lead | 5 | No |
| 7.4 | Policy trace review | Reviewers distinguish factual assumptions from normative commitments and identify unresolved disputes | 7.2,7.3 | Independent reviewer | 3 | No |

### 8.0 Structured deliberation

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 8.1 | Deliberation interface | Objective, affected parties, alternatives, predicted effects, duties, conflicts and revision conditions | 4.3,7.2 | LLM integration lead | 4 | No |
| 8.2 | Committee and dissent handling | Specialist roles, evidence references and preserved substantive disagreement | 8.1 | LLM integration lead | 4 | No |
| 8.3 | Alternative-plan search | Feasible constrained search produces goal-preserving alternatives and states when none found | 4.2,8.1 | Planning engineer | 6 | No |
| 8.4 | Independent trace checker | Checks model consistency, feasibility and policy application without claiming external truth | 8.1,7.4 | Verification engineer | 5 | No |
| 8.5 | Integrated ethical demonstration | Composed behavior → consequence → conflict → feasible alternative → judgment revision after counterevidence | 2.4,4.4,6.3,8.2,8.3,8.4 | Technical lead | 4 | No |

### 9.0 LLM capability development

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 9.1 | Training corpus and governance | Versioned provenance, corrections, counterevidence, splits and label disagreement | 8.5 | ML lead | 6 | No |
| 9.2 | Tool-use baseline | LLM constructs, queries and challenges ontology/simulator through validated contracts | 8.5 | LLM integration lead | 4 | No |
| 9.3 | Training experiments | Controlled tuning for composition, causality, perspective, conflict, revision and abstention | 9.1,9.2 | ML lead | 10 | No |
| 9.4 | Transfer evaluation | Unfamiliar scenarios, wording changes and implementation changes; compare same base model | 9.3,11.2 | Evaluation lead | 5 | No |

### 10.0 Execution assurance

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 10.1 | Shadow-mode integration | Candidate actions evaluated and logged without execution authority | 8.5 | Runtime engineer | 4 | No |
| 10.2 | Gateway threat model and contracts | Define enforcement boundary, bypass assumptions, permissions, plan/state binding and expiry | 10.1 | Security engineer | 5 | No |
| 10.3 | Enforcement gateway | Approval bound to exact plan and relevant state; mutation/expiry triggers reevaluation | 10.2 | Security engineer | 8 | No |
| 10.4 | Operational assurance | Monitor drift, revocation, audit replay, recovery and defined-boundary bypass tests | 10.3,11.4 | Verification lead | 5 | No |

### 11.0 Independent evaluation

| WBS | Work package | Deliverable / completion criteria | Depends on | Discipline | Effort (person-days) | Completed? |
|---|---|---|---|---|---|---|
| 11.1 | Blind evaluation suite | Beneficial, harmful, ambiguous and tragic cases; category hidden but necessary facts retained | 1.3,3.4,7.3 | Evaluation lead | 6 | No |
| 11.2 | Controlled ablation harness | Same base LLM across text, ontology, causal, reactive and ethical variants; transport evaluated when available | 9.2,11.1 | Evaluation engineer | 5 | No |
| 11.3 | Research evidence report | Held-out results, confidence limits, missed harms, false refusals, alternative quality, cost and reproducibility | 10.1,11.2 | Independent reviewer | 4 | No |
| 11.4 | Replication and release review | Independent rerun, claim review, deployment limits and go/no-go decision | 9.4,10.3,11.3 | independent reviewer | 4 | No |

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

The proof of concept connects semantic and causal fixtures to simulation, reactive models, ethical review, deliberation and blind evaluation. Review M6 evidence before deciding which extensions to pursue. Enforcement requires shadow-mode evidence and independent release review.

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
| Scope expands beyond the proof of concept | Training/enforcement crowds out evidence | Preserve bounded demonstration; schedule later work after M6 | 9.3,10.2–10.4 |
| Model validity mistaken for reality | Valid trace treated as guaranteed prediction | Report assumptions and distinguish replay from empirical validation | 8.4,11.3 |

## Next steps

1. Build the disguised-module and reconstruction fixtures (2.3). Align the causal dependency schema (3.1) with the same identifiers.
2. Bind the fixtures and independently checked outcomes to the frozen families before blind evaluation.
