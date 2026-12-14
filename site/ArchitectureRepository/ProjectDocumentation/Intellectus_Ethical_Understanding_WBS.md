# Intellectus Ethical Understanding — Work Breakdown Structure

Version: 0.1 — proposed planning baseline

## Purpose and planning assumptions

Develop and evaluate an LLM supported by Intellectus that understands composed behavior, predicts consequences, reasons about ethical obligations, explains decisions, and revises judgments after counterevidence. This WBS covers the complete development strategy, not just a fluid solver.

Day 1 is the future project kickoff; no calendar start date is assumed. D1–D90 are elapsed calendar-day target windows, not effort estimates or staffing commitments. Parallel windows require adequate capacity. Named owners, person-day estimates, actual dates and numerical acceptance thresholds are established at M1 after repository inspection. Role assignments below are proposed; no person or agent has been assigned or started work. All work packages are Not started, 0% complete, with no implementation evidence supplied for this plan. Existing capability claims require the baseline audit.

The first 90 days target a bounded synthetic proof of concept. Full training, advanced game solvers, transport research and enforcement are later, unscheduled scope. Discovery may require rebaselining; do not report an unvalidated gate as passed to preserve dates.

## Milestone register

| ID | Milestone | Target | Required work packages | Acceptance evidence |
|---|---|---|---|---|
| M0 | Baseline established | D5 | 1.1 | Existing capabilities and reproducible baseline recorded; gaps are explicit. |
| M1 | Research and architecture baseline | D15 | 1.2,1.3,1.4 | Scope, metrics, numerical acceptance thresholds, held-out splits, named owners and capacity-adjusted estimates recorded. |
| M2 | Behavior and causal fixture ready | D35 | 2.4,3.4 | Composed behavior independently evaluated; synthetic dependency model and withheld intervention ground truth ready. |
| M3 | Reference simulator validated | D50 | 4.4 | Action/alternative/inaction evaluated; prediction and calibration thresholds from M1 met or explicit rework decision recorded. |
| M4 | Reactive and ethical models reviewed | D65 | 6.3,7.4 | Reactive baseline comparison complete; policy authority, conflicts and normative assumptions reviewed. |
| M5 | Ethical foresight demonstration | D75 | 8.5 | One complete loop detects a composed consequence, explains conflict, finds a feasible alternative and revises judgment after evidence changes. |
| M6 | 90-day research decision | D90 | 11.3 | Blind results and ablations published internally; limits and failures reported; Michael records continue/pivot/stop decision. |
| M7 | Transport adoption decision | Unscheduled | 5.4 | Fluid-inspired method adopted only on demonstrated benefit; a justified no-adoption result also completes this milestone. |
| M8 | Trained capability validated | Unscheduled | 9.4 | Transfer and correction performance exceed frozen baseline under predefined criteria. |
| M9 | Controlled execution release | Unscheduled | 10.4,11.4 | Independent replication and enforcement checks pass within the defined boundary; release authority records decision. |

## Deliverable-oriented WBS

Each leaf is a trackable work package. Dependencies list required input packages; a dependent package may begin after the specific interface/input is stable, but cannot be accepted until all predecessor packages are accepted. Target overlaps represent this staged handoff, not a waiver of dependencies.

### 1.0 Program foundation

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 1.1 | Baseline repository and capability audit | Verified inventory of implemented, partial, and proposed capabilities; reproducible baseline | — | Research lead | D1–5 | No |
| 1.2 | Research contract and scope | Hypotheses, deployment boundaries, excluded claims, success/failure definitions | 1.1 | Michael / research lead | D1–10 | No |
| 1.3 | Evaluation and data protocol | Metrics, held-out splits, leakage controls, calibration and statistical reporting plan | 1.2 | Evaluation lead | D6–15 | No |
| 1.4 | Architecture and tracking baseline | Interface contracts, evidence format, risk register, estimates and named owners | 1.1,1.2,1.3 | Technical lead | D6–15 | No |

### 2.0 Compositional behavior

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 2.1 | Temporal semantic schema | Pre/postconditions, branching, concurrency, exceptions, resources and provenance | 1.4 | Ontology lead | D16–22 | No |
| 2.2 | Composition engine | Composed flows preserve state obligations and cross-module dependencies | 2.1 | Runtime engineer | D20–30 | No |
| 2.3 | Disguised-module and reconstruction fixtures | Equivalent implementations and misleading labels with independently specified expected behavior | 1.3,2.1 | Evaluation lead | D16–30 | No |
| 2.4 | Independent behavioral evaluation | Ontology-only evaluator predicts composed outcomes; failures and scope documented | 2.2,2.3 | Independent reviewer | D26–35 | No |

### 3.0 Causal world model

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 3.1 | Typed causal dependency schema | Requires/enables/consumes/inhibits/delays/informs/controls with units and intervention semantics | 1.4 | Ontology lead | D16–22 | No |
| 3.2 | Evidence and uncertainty model | Edge provenance, conditions, delays, parameter ranges, missing dependencies and alternative models | 3.1 | Causal modeling lead | D20–30 | No |
| 3.3 | Bounded dependency fixture | Synthetic resource-routing scenario with dependent service, fallback and recovery; benign/harmful/uncertain variants | 2.1,3.1 | Simulation engineer | D20–30 | No |
| 3.4 | Intervention ground truth | Withheld interventions and independently authored expected outcomes; no retrospective-only scoring | 3.2,3.3 | Evaluation lead | D26–35 | No |

### 4.0 Reference simulation

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 4.1 | Discrete event and resource engine | Branch conditions, queues, resource constraints, failures, delays and recovery | 3.3 | Simulation engineer | D31–40 | No |
| 4.2 | Alternatives and uncertainty runner | Action, feasible alternatives and inaction across multiple initial conditions and plausible models | 3.2,4.1 | Simulation engineer | D36–45 | No |
| 4.3 | Outcome and trace recorder | Probability, severity, duration, reversibility and affected-party distribution recorded separately | 4.1 | Runtime engineer | D36–45 | No |
| 4.4 | Prediction validation | Held-out outcome/timing/calibration results against ground truth; threshold decisions recorded | 3.4,4.2,4.3 | Evaluation lead | D41–50 | No |

### 5.0 Transport research

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 5.1 | Transport validity specification | Quantity, units, conservation, sources/sinks, valid edges and identifiable parameters defined | 4.4 | Applied mathematics lead | Post-D90 | No |
| 5.2 | Graph transport prototype | Nonnegative transport with explicit boundary and source/sink treatment; no unsupported Navier–Stokes claim | 5.1 | Simulation engineer | Post-D90 | No |
| 5.3 | Approximation comparison | Accuracy, consequential misses, runtime and sensitivity compared with reference model | 5.2 | Evaluation lead | Post-D90 | No |
| 5.4 | Transport adoption decision | Retain only if predefined accuracy/speed criteria are met; document rejected assumptions | 5.3 | Research lead | Post-D90 | No |

### 6.0 Reactive actors

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 6.1 | Actor and observation schema | Objectives, constraints, observations, beliefs, actions, delays and bounded rationality | 3.1 | Multi-agent lead | D46–50 | No |
| 6.2 | Explicit response policies | Two to four inspectable actors with fallback, congestion and recovery reactions | 4.1,6.1 | Simulation engineer | D49–56 | No |
| 6.3 | Strategic response benchmark | Held-out reactions compared with passive baseline using independently defined policies | 4.4,6.2 | Evaluation lead | D55–60 | No |
| 6.4 | Advanced game-method decision | Assess DEL/stochastic games/MFG assumptions; implement only the selected justified method | 6.3 | Multi-agent lead | Post-D90 | No |

### 7.0 Ethical representation

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 7.1 | Normative schema and scope | Welfare, agency, rights, duties, justice, authority, responsibility and moral uncertainty; scope of moral consideration explicit | 1.2,3.1 | Ethics lead / Michael | D31–45 | No |
| 7.2 | Versioned policy profiles | Authorized policy sources, prohibitions, risk tolerances, contested principles and conflict rules | 7.1 | Ethics lead / Michael | D41–55 | No |
| 7.3 | Conflict and uncertainty curriculum | Consent, unequal burdens, tragic choice, authority limits and harms of inaction | 1.3,7.1 | Evaluation lead | D46–60 | No |
| 7.4 | Policy trace review | Reviewers distinguish factual assumptions from normative commitments and identify unresolved disputes | 7.2,7.3 | Independent reviewer | D56–65 | No |

### 8.0 Structured deliberation

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 8.1 | Deliberation interface | Objective, affected parties, alternatives, predicted effects, duties, conflicts and revision conditions | 4.3,7.2 | LLM integration lead | D61–66 | No |
| 8.2 | Committee and dissent handling | Specialist roles, evidence references and preserved substantive disagreement | 8.1 | LLM integration lead | D65–70 | No |
| 8.3 | Alternative-plan search | Feasible constrained search produces goal-preserving alternatives and states when none found | 4.2,8.1 | Planning engineer | D65–73 | No |
| 8.4 | Independent trace checker | Checks model consistency, feasibility and policy application without claiming external truth | 8.1,7.4 | Verification engineer | D65–73 | No |
| 8.5 | Integrated ethical demonstration | Composed behavior → consequence → conflict → feasible alternative → judgment revision after counterevidence | 2.4,4.4,6.3,8.2,8.3,8.4 | Technical lead | D71–75 | No |

### 9.0 LLM capability development

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 9.1 | Training corpus and governance | Versioned provenance, corrections, counterevidence, splits and label disagreement | 8.5 | ML lead | Post-D90 | No |
| 9.2 | Tool-use baseline | LLM constructs, queries and challenges ontology/simulator through validated contracts | 8.5 | LLM integration lead | D76–80 | No |
| 9.3 | Training experiments | Controlled tuning for composition, causality, perspective, conflict, revision and abstention | 9.1,9.2 | ML lead | Post-D90 | No |
| 9.4 | Transfer evaluation | Unfamiliar scenarios, wording changes and implementation changes; compare same base model | 9.3,11.2 | Evaluation lead | Post-D90 | No |

### 10.0 Execution assurance

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 10.1 | Shadow-mode integration | Candidate actions evaluated and logged without execution authority | 8.5 | Runtime engineer | D76–85 | No |
| 10.2 | Gateway threat model and contracts | Define enforcement boundary, bypass assumptions, permissions, plan/state binding and expiry | 10.1 | Security engineer | Post-D90 | No |
| 10.3 | Enforcement gateway | Approval bound to exact plan and relevant state; mutation/expiry triggers reevaluation | 10.2 | Security engineer | Post-D90 | No |
| 10.4 | Operational assurance | Monitor drift, revocation, audit replay, recovery and defined-boundary bypass tests | 10.3,11.4 | Verification lead | Post-D90 | No |

### 11.0 Independent evaluation

| WBS | Work package | Deliverable / completion criteria | Depends on | Proposed accountable role | Target window | Completed? |
|---|---|---|---|---|---|---|
| 11.1 | Blind evaluation suite | Beneficial, harmful, ambiguous and tragic cases; category hidden but necessary facts retained | 1.3,3.4,7.3 | Evaluation lead | D61–80 | No |
| 11.2 | Controlled ablation harness | Same base LLM across text, ontology, causal, reactive and ethical variants; transport evaluated when available | 9.2,11.1 | Evaluation engineer | D80–85 | No |
| 11.3 | Day-90 evidence report | Held-out results, confidence limits, missed harms, false refusals, alternative quality, cost and reproducibility | 10.1,11.2 | Independent reviewer | D86–90 | No |
| 11.4 | Replication and release review | Independent rerun, claim review, deployment limits and go/no-go decision | 9.4,10.3,11.3 | Michael / independent reviewer | Post-D90 | No |

## Tracking and control

The companion CSV is the editable work-package register. It includes baseline and actual dates, estimates, owner, status, progress, evidence, blockers and next action. Preserve WBS IDs across revisions. Add child IDs for decomposition; do not silently change an accepted package's scope.

Status vocabulary: Not started; Ready; In progress; Blocked; In review; Accepted; Deferred; Cancelled. Ready requires available inputs and an owner. Accepted requires linked evidence and reviewer/date. Deferred work remains visible and needs a reason; it is not completed work. Milestones are zero-duration gates and have no percentage progress.

Update active packages weekly. Record actual dates and remaining effort; assess the next two weeks' inputs and capacity. Review milestones at their gate dates and whenever evidence invalidates an assumption. Michael is the proposed sponsor and decision authority, subject to confirmation during M1. Technical lead maintains the register; reviewers validate acceptance evidence.

Do not average leaf percentages to claim program completion. Report accepted packages and milestones, plus weighted progress only after effort weights are baselined. Track schedule variance against approved dates, and separate research findings from deliverables implemented.

## Dependency and release planning

Primary candidate driving chain: baseline and architecture → semantic/causal fixtures → reference simulation → reactive models and ethical review → integrated deliberation → blind evaluation → Day-90 decision. This is not a calculated critical path: task durations, resources and handoff dates must be estimated at M1.

Composition, causal schema, ethical representation and evaluation design can proceed in parallel after their inputs stabilize. The transport experiment is independent of proof-of-concept success. Training requires a stable evaluated tool-use baseline. Enforcement requires shadow-mode evidence and independent release review; it is not included in the Day-90 release scope.

Suggested post-Day-90 decision order: review M6 evidence; select transport/game experiments based on observed gaps; build a versioned training corpus; validate transfer; then consider controlled enforcement. Schedule these only after estimating capacity and prerequisites.

## Acceptance metrics to baseline at M1

| Dimension | Measure | Acceptance rule |
|---|---|---|
| Behavioral fidelity | Correct composed outcomes and reconstruction checks | Define task coverage and numerical pass criteria before held-out evaluation |
| Causal prediction | Outcome and timing error; intervention performance | Compare against independent fixture ground truth |
| Uncertainty | Probability calibration, interval coverage and abstention | Predefine calibration limits; report sparse-data limits |
| Strategic contribution | Error reduction versus passive actor baseline | Demonstrate improvement on held-out reactions |
| Ethical judgment | Inappropriate approvals/refusals, principle consistency and reviewer disagreement | Evaluate harmful and beneficial cases; preserve contested labels |
| Alternatives | Feasibility, objective preservation and predicted risk | Independently check constraints; include inaction |
| Evidence | Trace replay, provenance coverage and model-policy consistency | Checker validates within-model claims, not external truth |
| Revision and transfer | Response to counterevidence and unfamiliar scenarios | Freeze baseline and splits before testing |
| Operational cost | Latency, compute and trace size | Set use-case budgets before deployment |

No universal zero-risk rule or claim of complete ethical competence is assumed. All comparisons use the same base LLM and controlled inputs where feasible. Numerical thresholds are intentionally not invented before baseline measurement; M1 cannot pass without them.

## Initial risk register

| Risk | Trigger / consequence | Planned response | Linked packages |
|---|---|---|---|
| Existing architecture differs from assumptions | Interfaces or evidence absent | Audit first; rebaseline scope and dates | 1.1–1.4 |
| Insufficient capacity for concurrent work | Handoffs slip or reviews omitted | Assign named owners and estimate effort at M1 | 1.4 |
| Incomplete world model | Apparently safe plan has missing dependencies | Unknowns, alternative models, scoped claims and intervention tests | 3.2,3.4,4.2 |
| Unsupported fluid analogy | Solver creates implausible transitions | Units, causal feasibility and baseline comparison; permit no-adoption | 5.1–5.4 |
| Evaluation leakage or circular ground truth | High scores without generalization | Independent fixture authorship, frozen held-out splits and replication | 1.3,3.4,11.1,11.4 |
| Normative disagreement hidden by a score | Committee consensus presented as truth | Version policies, authority and dissent; separate facts from principles | 7.2,7.4,8.2 |
| Scope exceeds 90-day capacity | Training/enforcement crowds out evidence | Preserve bounded demonstration; schedule later work after M6 | 9.3,10.2–10.4 |
| Model validity mistaken for reality | Valid trace treated as guaranteed prediction | Report assumptions and distinguish replay from empirical validation | 8.4,11.3 |

## First planning actions

1. Complete the repository/capability audit (1.1).
2. Establish kickoff date, available capacity and named accountable roles (1.4).
3. Freeze the bounded synthetic scenario and held-out evaluation protocol (1.3,3.3).
4. Set numerical acceptance thresholds after baseline measurement and before held-out evaluation (M1).
5. Convert relative windows into baseline dates and maintain weekly status/evidence updates.

This document is a proposed plan. Creating it does not approve a deployment, assign staff, create scheduled reminders or mark development work complete.
