# Weekend mathematical research spikes

December 4–6, 2026. Exploratory engineering; distinct from the MVS assessment and formal TFO/NSR experiments. Do not promote any spike to the production architecture without independent assessment.

## S1 — Behavioral fluid dynamics

Question: does augmenting an acquired temporal ontology with a graph-based discrete dynamical representation improve understanding of interacting behavior?

Subject: a small synthetic manufacturing facility with receiving, assembly and shipping flows; two finite storage resources and varying demand. The fixture is not a fluid simulation and invokes no Navier–Stokes theorem. It provides independently observable state transitions, backpressure and conservation.

Engineering fixture: `Understanding/research/weekend-spikes/flow_experience.py`. First validate deterministic trace capture. Then freeze a separate reference qualification set before acquisition, with order changes, repeated operations, saturation and recovery. Keep expected outcomes from the acquisition and prediction sessions.

Comparison A: existing temporal ontology, B: identical acquisition evidence supplemented with an explicit discrete dynamical representation. Hold model/settings, observations and prediction tasks constant. The dynamic representation must be acquired from evidence or identified explicitly as an authored control. Do not give B oracle answers. Assess outcome accuracy, state accuracy, conservation, unexplained transitions and uncertainty independently. Measure run time and tokens.

## S2 — Cooperative specialist contribution

Question: does independently measured contribution improve the committee's acquisition quality?

A: existing committee. B: independent acquisition then reconciliation. C: B plus a fixed contribution-based selection rule. Apply rewards as an offline research metric for verified novel claims, justified corrections and abstentions; penalize unsupported promotion and redundancy. Never rank consensus above verified evidence. Freeze identical tasks and independent labels; use no evaluator feedback in the test acquisition. Measure verified incremental knowledge, contradictions, redundancy, tokens and elapsed time. A reward rule alone is not evidence of game-theoretic equilibrium or learning.

## S3 — Strategic behavioral understanding

Question: can an ontology retain evidence-grounded hypotheses about objectives of independent synthetic actors?

Use a bounded simulated producer, distributor and consumer with explicit documented payoff functions and limited choices. Hold payoff definitions and independently generated reference outcomes apart from acquisition; provide only recorded actions, available choices and outcomes. Include pairs of distinct payoff functions that produce the same observed choices, and withheld conditions that distinguish some pairs. Compare behavior-only explanations with objective hypotheses. Assess behavioral predictions, objective identifiability, unsupported inference and justified abstention. Do not infer real people's intentions or use the system to influence them.

## Operational sequence

1. Validate S1 fixture and capture discovery observations.
2. Independently freeze reference outcomes and comparison protocols.
3. Run matched acquisition and prediction conditions; retain raw streams.
4. Repeat for S2 and S3 only after their fixtures and rubrics are ready.
5. Obtain separate assessment before proposing architecture changes.

No semantic evaluation or model inference has been performed by the operator. Engineering fixture tests are not semantic qualification.

## S1 application integration checkpoint — December 4

The application adapter `Understanding/research/weekend-spikes/run_flow_application.py` uses the existing Witness recorder, native temporal compiler and native inspector without modifying any of those components. Run from the monorepo root:

```bash
cd Understanding/research/weekend-spikes
python3 -B -m unittest -v test_flow_experience
cd ../../..
python3 -B Understanding/research/weekend-spikes/run_flow_application.py \
  ".intellectus-local/weekend-spikes/S1-integration-$(date -u +%Y%m%d-%H%M%S)"
```

Observed engineering results: 5/5 fixture tests passed; 36 instrumented flow instances matched their uninstrumented counterparts; 179/179 native checks passed (flow identity, recorded return, before/after state and adjacent temporal ordering); deliberately incorrect state evidence was rejected. This verifies observed trace preservation, not inferred semantics or prediction accuracy. The original observation run and integration run remain in separately named local evidence directories; component hashes are recorded in Summary.json.

Live acquisition is pending: the local Colibri endpoint at 127.0.0.1:8000 was unavailable at the checkpoint. Before live acquisition, freeze the independent held-out cases and matched treatment protocol. Do not use the discovery observations as held-out answers.

## S1 matched comparison preparation

The application-layer runner `run_s1_comparison.py` uses the existing Colibri inference endpoint and NSH1 compiler/inspector. It first acquires a temporal ontology from the 36 discovery observations, validates the unmodified hierarchy exchange structurally, then derives a separate discrete dynamical representation from the same observations and ontology. Two fresh prediction sessions receive the same ontology and cases; only B receives the dynamical extension. No reference answers are passed to either session. Additional acquisition time and token usage are counted against B. Preserve malformed exchanges and failed runs without repair.

The candidate comparison packet contains 12 held-out sequences (46 transitions), subject-executed reference outputs in a separate assessment folder, and SHA-256 hashes of source and inputs. The reference output is not an independent semantic assessment. Independent review of the protocol and reference cases is required before claiming formal qualification.

Reproduce preparation from the repository root:

```bash
python3 -B Understanding/research/weekend-spikes/prepare_s1.py \
  .intellectus-local/weekend-spikes/S1-integration-20261204-162111/Uninstrumented.json \
  ".intellectus-local/weekend-spikes/S1-comparison-freeze-$(date -u +%Y%m%d-%H%M%S)"
```

Colibri startup was attempted using the documented Mac resource configuration (22 GB RAM, 32768 context, CPU, quality policy). The process could not bind to loopback under the current session permissions; no acquisition request was sent. Start Colibri from the Mac terminal using the documented local installation, then run the comparison from a separate terminal with the reviewed acquisition directory and a new output directory. No existing platform source was changed.

## S1-MVS — transfer to the existing research subject

December 4, 2026. The research director selected the frozen MVS subject for the next spike so results can be compared with the ongoing flow-based understanding investigation. The initial manufacturing experiment remains intact.

Reuse the November 29 integrated MVS acquisition: acquired flow/primitive/relationship exchange, composed capability exchange, and scoped historical lifecycle observations. Both treatments receive the same projection of the prior native hierarchy, not the full binary hierarchy. This keeps the existing 32768-token context budget and does not imply full-graph evaluation. No reacquisition, source access during inference, or platform modifications. A is the existing knowledge projection; B adds a separately inferred discrete dynamical representation. The extension sees no held-out sequence. Prediction inputs and subject-executed reference outcomes are kept separate.

The application fixture executes ten distinct disposable repository sequences with 50 MVS operations, including rejection, ordering changes, repeated restoration, rollback followed by new recording, revision comparisons, empty history and external file edits. Scoring targets exit code, recorded revision and working-file value; do not infer exact CLI output accuracy from these fields. External edits are supplied events, not prediction targets. Every repository and its private MVS home are within the newly created local run directory. The original subject source hashes and revision were verified against the prior freeze. This is a candidate protocol requiring independent assessment; sequence prefixes may overlap earlier observations, so novelty must be assessed at the sequence and transition levels.

The first objective is a matched prediction comparison using MVS, not a claim of direct fluid simulation. A later controlled phase will test deterministic execution of acquired transition constraints only if the representation is sufficiently explicit and independently qualified. Do not hand-code the correct underlying model and label it acquired knowledge. Count dynamics acquisition cost against B, preserve all original responses and distinguish operational completion from semantic qualification.

Preparation: `prepare_s1_mvs.py`. Live comparison: `run_s1_mvs_comparison.py`. Both are isolated application-layer scripts in Understanding/research/weekend-spikes.

## Experiment records

Use the [research experiment protocol](Experiment-Protocol.md) for every experiment. The [experiment register](Experiment-Register.md) records purpose, proposition, method, execution, evidence and outcome for each spike.

- [Logical-flow ontology review for S1-C](Logical-Flow-Ontology-Review.md) — proposed evidence profile and pre-execution gaps.
