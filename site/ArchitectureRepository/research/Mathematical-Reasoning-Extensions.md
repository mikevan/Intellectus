# Mathematical reasoning extensions

Date: December 4, 2026. Research director: Michael Van Geertruy. Status: exploratory proposal; not an approved implementation or frozen experiment.

## Purpose

Investigate whether constraint optimization, discrete dynamical systems and statistical pattern discovery improve the acquisition and qualification of a flow-based semantic model represented by a temporal ontology. The mathematical results motivate the questions; they do not establish that the proposed models are appropriate for arbitrary experiences.

The integrated MVS experiment and its independent assessment remain the active milestone. Do not modify its frozen artifacts, acquisition prompts or qualification criteria. These candidates are subsequent, separately controlled investigations. No additional specialist role is proposed initially.

## MR-1 — Constraint-based knowledge reconciliation (Unique Games)

The announced Unique Games proof concerns hardness of approximation for specific permutation-constraint systems. It supplies no general-purpose efficient solver. The Intellectus problem is broader and is more naturally expressed using weighted constraint satisfaction or MaxSAT.

Represent each candidate claim by a Boolean selection variable x_i and scoped provenance. Establish hard constraints H for independently verified observations, contradictions and incompatible claims under the same conditions. A soft constraint has a weight w_j and satisfaction indicator s_j. Find an assignment satisfying H while maximizing the sum of w_j s_j.

Keep verified, contradicted, hypothetical and unknown states distinct. Selection is a candidate reconciliation, not verification. If verified claims conflict, report an inconsistent evidence set rather than silently choosing one. Include an abstention option; do not reward unsupported consensus. Never treat confidence scores as calibrated probabilities without testing.

Integration: mathematical specialist constructs constraints; Skeptic verifies scopes and counterevidence; committee retains alternatives and unresolved claims in the native hierarchy. An established solver remains replaceable behind a narrow interface. Use exact solving for small fixtures and bounded optimization for larger ones, report termination and optimality gaps.

Qualification candidate: freeze synthetic claim sets including mutually consistent, contradictory, redundant, underdetermined and inconsistent-evidence cases. Compare existing reconciliation, exact bounded enumeration and weighted solving using identical inputs. Measure unsupported promotion, contradiction handling, correct retention, runtime, memory and model tokens. Require zero verified-fact violations; improvement over baseline must be demonstrated rather than assumed.

## MR-2 — Interacting behavioral flows (Navier–Stokes)

Fluid dynamics motivates modeling collective behavior rather than isolated trajectories. The announced finite-time singularity result does not imply singularities in software or other discrete systems. Begin with graph-based dynamical systems and discrete-event state transitions; only introduce continuum equations when meaningful variables, units and assumptions can be justified.

For a directed flow graph define state S_t, inflow a_i(t), completion d_i(t), backlog q_i(t) and capacity c_i(t), at a declared time resolution or event boundary. For a single queue:

    q_i(t+1) = q_i(t) + a_i(t) - d_i(t)
    0 <= d_i(t) <= min(c_i(t), q_i(t) + a_i(t))

A flow may change shared state, enable other flows or consume a bounded resource. Use explicit transition guards for discrete cases and preserve ordering when transitions do not commute. The graph topology is evidence-linked; observed overlap alone is not a causal edge.

Integration: Witness supplies observed intervals and before/after state; behavioral and structural specialists identify candidates; causal specialist tests dependencies; mathematical specialist checks conservation laws and scoped state transitions; native engine stores verified relations without promoting hypotheses.

Qualification candidate: use independently specified synthetic producer/consumer examples with bounded resources, reordered events, feedback and rejection. Compare single-flow models, graph models and independent discrete-event reference results. Score state and invariant agreement, not visual resemblance to fluid dynamics. Hold out sequences; require explicit uncertainty when evidence cannot determine outcomes.

## MR-3 — Emergent interaction and stability (Navier–Stokes)

Study whether individually valid flows produce qualitatively different collective behavior under resource constraints or nonlinear feedback. For a differentiable aggregate model, examine local stability near an equilibrium using the Jacobian of the transition map; discrete-time eigenvalue magnitudes below one indicate local asymptotic stability under standard regularity assumptions. For purely discrete systems, prefer reachable-state analysis and bounded exhaustive testing.

Qualification candidate: matched synthetic workload traces containing stable queues, bounded bursts and sustained overload in an isolated resource model. Determine whether the ontology identifies the responsible interactions, rather than just the aggregate symptom. Distinguish verified observed effects from inferred mechanisms. Measure classification, false positives and whether inferred relationships withstand withheld conditions.

This is an investigation of observed and bounded experimental behavior, not authorization to implement general prospective forecasting or arbitrary autonomous intervention.

## MR-4 — Statistical behavioral pattern discovery (Riemann Hypothesis)

The Riemann Hypothesis concerns the distribution of prime numbers and does not provide error bounds for arbitrary event streams. Its relevance here is methodological: separate a baseline distribution from structured deviations. Existing spectral and point-process methods are the engineering basis.

For a binned event series n_t, define residual r_t = n_t - estimated_baseline_t. Estimate candidate recurring components with autocorrelation or frequency-domain analysis; for irregular event timestamps use methods suited to irregular sampling. Report sample size, sampling bias and uncertainty. A recurring component proposes a hypothesis, not a causal relationship.

Qualification candidate: independently generate traces containing known recurrence, irregular background and nonperiodic controls; freeze the generator and criteria, then compare ordinary counting, statistical pattern discovery and ontology-assisted interpretation. Measure detection accuracy, false discoveries and resource cost. Preserve provenance and verify candidate patterns against independent observations.

## Related Vixen research (outside this repository's implementation scope)

- Statistical baseline characterization: compare passive observations to a local, aggregate activity baseline; measure false alarms using benign labeled traces. Do not treat unusual activity as proof of an intrusion.
- Multi-sensor evidence reconciliation: compare passive reports for consistency, distinguish corroboration from duplicate observations and preserve uncertainty. Validate with synthetic measurement disagreement and benign passive recordings. No active probing or offensive functionality is proposed.

## Sequencing and acceptance

1. Complete independent assessment of the existing integrated MVS acquisition.
2. Qualify the planned TFO/NSR source-independent reasoning baseline.
3. Freeze MR-1 as the first candidate extension if the baseline exposes reconciliation problems.
4. Investigate MR-2 and MR-3 with independently specified benign synthetic systems.
5. Investigate MR-4 where observed traces contain sufficient timing evidence.
6. Measure component contributions through matched ablation before consolidating the architecture.

Do not change resource budgets to conceal deficiencies. Keep model identity, settings, input evidence and scoring fixed within comparisons. Preserve original outputs and negative results. Separate experimental operation from independent assessment. No experiment in this proposal has been executed.

## References

- Clay Mathematics Institute, [Millennium Prize Problems Update, December 4, 2026](https://www.claymath.org/news/millennium-prize-problems-update/): status and distinction between formal verification and broader understanding.
- Clay Mathematics Institute, [Riemann Hypothesis](https://www.claymath.org/millennium/riemann-hypothesis/): mathematical statement and prime distribution.
- Michael Rubinstein, [Alpöge/Claude proof of the Generalized Riemann Hypothesis](https://math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/): expository resources and proof checks.
- OpenAI, [On the Navier–Stokes Millennium Prize Problem](https://openai.com/index/navier-stokes-solution/), September 8, 2026: announced finite-time singularity proof.
- OpenAI, [The Unique Games Theorem](https://github.com/openai/math/tree/main/preprints/The-Unique-Games-Theorem-September-23-2026), September 23, 2026: claimed positive resolution and reduction.

The announcements are recent; proof checking, independent scrutiny and broader mathematical acceptance are distinct. None of the proposed engineering improvements depends on accepting a recent proof as settled.
