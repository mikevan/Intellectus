# Weekend spike experiment register

December 5, 2026. Existing S1 records below are retrospective; S1-C, S2 and S3 are prospective. See [required experiment protocol](Experiment-Protocol.md). The [spike roadmap](README.md) retains the original research questions.

## S1-01 — Synthetic manufacturing: discrete dynamical augmentation

- **Purpose:** Test whether mathematical representation of interacting flows improves behavioral prediction beyond an acquired temporal ontology.
- **Proposition:** Adding discrete dynamics improves exact transition agreement and reduces invariant violations; degradation or no improvement weakens the proposition.
- **Method:** Same ontology, 36 discovery observations and 12 withheld sequences (46 transitions); compare ontology-only A against augmented B. Evaluate six fields per transition, complete sequences, conservation and capacity.
- **Process:** `Understanding/research/weekend-spikes/prepare_s1.py`, `run_s1_comparison.py`, and the documented format-only continuation `continue_s1_comparison.py`. Historical commands and paths are in the roadmap and assessment.
- **Evidence:** S1-comparison-freeze-20261204-162650, S1-live-20261204-163654, S1-continuation-20261204-164811, S1-independent-assessment-20261204.
- **Observed response:** A 26/46 and B 32/46 exact transitions; conservation violations 16 versus 4; B introduced two finished-capacity violations; both misclassified all five blocked outcomes. See [assessment](S1-Assessment.md).
- **Outcome:** Partially supported. The augmented model improved prediction and conservation on this fixture while failing other constraints. The original exchange required format adaptation and this was exploratory assessment, not independent replication or a Navier–Stokes solution.
- **Decision:** Continue transfer and mathematical discovery; no production architecture change.

## S1-02 — MVS: discrete dynamical augmentation

- **Purpose:** Test transfer of discrete dynamical augmentation to an existing logical-flow subject.
- **Proposition:** B should outperform A on exact transitions and field agreement, with improved temporal consistency; equal or worse results would not support the improvement proposition.
- **Method:** Shared November 29 acquired knowledge projection and historical observations, 10 withheld sequences, 50 operations, 150 fields (exit code, revision, working-file state). Only B gets inferred dynamics. No reference answers supplied to either.
- **Process:** `prepare_s1_mvs.py`, `run_s1_mvs_comparison.py`, and `recover_s1_mvs_b.py` (exact B request replay, not cache continuation); all under Understanding/research/weekend-spikes.
- **Evidence:** S1-MVS-freeze-20261204-183138, S1-MVS-live-20261204-184942, S1-MVS-recovery-20261205-025643.
- **Observed response:** Extension completed in 2,961.19 s (21,268 tokens); A in 12,447.11 s (23,650 tokens); first B interrupted at 7,527.59 s without final response; recovery B completed in 1,786.95 s (26,215 tokens). Restart confounds timing comparisons.
- **Outcome:** Inconclusive pending independent semantic assessment. Both responses exist, but no accuracy conclusion is established by operational completion alone.
- **Decision:** Preserve all attempts and assess separately. Do not repeat merely to obtain a different answer.

## S1-03 — MVS: blind Navier–Stokes logical-flow discovery (S1-C)

- **Purpose:** Discover numerical relationships in logical-flow behavior across diverse experiences that may support a Navier–Stokes-derived model.
- **Discovery objective:** Collect rich, reproducible observations without assuming that a particular fluid analogue applies. Determine candidate flow quantities and operators after discovery. This phase does not test prediction accuracy or prove transfer of Navier–Stokes.
- **Method:** Same MVS source, 24 seeded isolated sequential workloads, 49 input events each. Vary operation ordering, file content/size, edit and deletion activity, checkpoint, restore, verification and inspection. Use Witness internal activity spans and before/after repository snapshots. No prior semantic ontology, Colibri, or predetermined success hypothesis about emergent patterns.
- **Collection gate:** All 24 experiences retain their workload, raw trace, paired spans, boundary observations and graph projection; report recorder errors and incomplete runs. Coverage is limited to selected Python call/exit and external operation boundaries. Concurrent execution is not yet included.
- **Process:** From repository root on macOS, execute:

```bash
source .intellectus-local/environment.sh
caffeinate -ims python3 -B \
  Understanding/research/weekend-spikes/capture_s1c.py \
  .intellectus-local/TFO/TFO-1/mvs-Igk7jzEV/source \
  ".intellectus-local/weekend-spikes/S1-C-Discovery-$(date -u +%Y%m%d-%H%M%S)" \
  --experiences 24
```

- **Evidence:** Campaign.json (source hashes and workloads), per-experience Witness-Raw.jsonl, Observations.json, Flow-Graph.json, and Complete.json; retain incomplete runs. Candidate velocity, acceleration, density, advection, pressure, viscosity, divergence, vorticity, conservation and external forcing are interpretations to investigate, not measured physical quantities.
- **Observed response:** Pending. Runner CLI checked; full execution not yet verified.
- **Outcome:** Pending discovery. No mathematical finding or predictive qualification asserted.
- **Decision:** After discovery, define and implement candidate numerical operators, preserve fits and residuals, then freeze a separate predictive experiment with unseen workloads and matched non-Navier–Stokes controls. No solver is implemented in this capture runner.

## S2 — Cooperative specialist contribution

- **Purpose:** Determine whether measuring individual specialist contribution improves collective semantic acquisition.
- **Proposition:** Independent acquisition/reconciliation with a fixed contribution selection rule improves verified novel claims and justified corrections without increasing unsupported claims relative to controls.
- **Method:** A existing committee; B independent acquisition/reconciliation; C B plus fixed contribution rule. Same tasks, observations, model/settings; independent frozen labels; quantify contradictions, redundancy, tokens and time.
- **Process:** Fixture, rubric and runner pending; freeze exact commands before execution.
- **Evidence:** Individual proposals, contribution measurements, reconciliation records, final knowledge, independent assessment and operational metrics.
- **Observed response / outcome:** Not executed; no conclusion.
- **Decision:** Prepare after S1 discovery work.

## S3 — Strategic behavioral understanding

- **Purpose:** Determine whether a temporal ontology supports evidence-grounded hypotheses about objectives of synthetic independent actors.
- **Proposition:** Objective hypotheses improve withheld behavioral predictions beyond behavior-only descriptions while preserving uncertainty where objectives are observationally indistinguishable.
- **Method:** Bounded synthetic choices with documented withheld payoff functions, observationally equivalent pairs and discriminating conditions. Compare behavior-only and objective-hypothesis treatments; measure predictions, identifiability, unsupported inference and abstention.
- **Process:** Fixture, rubric and runner pending; freeze exact commands before execution.
- **Evidence:** Recorded actions, choices, outcomes, frozen reference payoffs, hypotheses and independent results.
- **Observed response / outcome:** Not executed; no conclusion.
- **Decision:** Prepare after S2. Scope is synthetic, not real-person intent inference or influence.
