# Intellectus Runtime

Karaf runs decision, temporal validation, composition, causal evaluation, simulation, alternatives, outcomes, council and storage as Java services. Direct tests call the same classes. The language adapters use Node to encode Python and TypeScript source. Independent test scripts supply inputs and check outputs.

The [validation gap](ArchitectureRepository/architecture/Karaf-Validation-Gap.md) left the original 2.3–3.4 experiments outside the installed runtime. We first tested the existing providers, then added causal evaluation and discrete event scheduling. [Compare the runs](#coverage) or [replay them locally](#replay).

## What runs inside Karaf {#services}

[Service boundaries before adding causal evaluation and scheduling](karaf-runtime.svg)

| Feature | Input and output | Dependency |
|---|---|---|
| intellectus-python and intellectus-typescript | Source text → function representations, fingerprints and limitations | LinguisticAdapter calls the Node bridge |
| intellectus-decision | Original and revised synthetic library packets → linked choices or rejection | Java packet validator |
| intellectus-temporal | Schema, evidence packet and event history → final state or rejection | Java temporal validator |
| intellectus-composition | Module calls, contract, schema and packet → combined trace, links and unmet goals | Java composition plus a required OSGi call to temporal |
| intellectus-council | One to six integer formula candidates → initial assessment and checked revisions | Java comparison against 25 archived observations |
| intellectus-causal | Typed interventions or a bounded set of alternatives → node values, observations and possible outcomes | Java evaluation of the public library graph |
| intellectus-simulation | One concrete scenario and requested response → generated trace, waits, dispatch decisions, resource ledger and unmet goals | Causal evaluation for retries and composition for temporal replay |
| intellectus-outcomes | [Forecasts and comparison](Intellectus_Ethical_Understanding_Outcomes.md#method) → per-party measures and traces, or retrieval by ID | Alternatives and KnowledgeStore |
| intellectus-alternatives | Scenario list and uncertainty dimensions → matched responses and outcomes for each setting | Causal exploration and isolated simulation runs |
| intellectus-journal-probe | Learn, recall and compare a threshold rule | Optional probe using KnowledgeStore |

The aggregate feature is `intellectus-runtime`. It installs the two language providers, eight semantic providers and the write-once storage provider. The journal probe is installed separately. RT-1 still uses the [direct bridge](https://github.com/mikevan/Intellectus/blob/main/IntellectusRuntime/bridge.mjs). Historical RT-2 through RT-4 use their [original feature sets](portability.md).

## What happens when a service stops {#lifecycle}

The composition service generates a candidate history and computes its expected final state. Before returning it, the service resolves the active temporal provider, submits the history and requires the same final state. It releases the service reference after the call.

| Live test | Observed result |
|---|---|
| Restart outcomes and storage | The [recorder restart](ArchitectureRepository/evidence/wbs-4.3/outcome-back.out) and [store restart](ArchitectureRepository/evidence/wbs-4.3/outcome-recall.out) returned the same record. |
| Stop alternatives and restart it | The [request failed](ArchitectureRepository/evidence/wbs-4.2/alt-stopped.out). After restart the [complete comparison](ArchitectureRepository/evidence/wbs-4.2/alt-restored.out) matched the original. |
| Stop simulation and restart it | The [failed request](ArchitectureRepository/evidence/wbs-4.1/sim-stopped.out) returned no schedule. The [restored response](ArchitectureRepository/evidence/wbs-4.1/sim-restored.out) reproduced the original fallback plan. |
| Stop causal while composition is active | The [causal request failed](ArchitectureRepository/evidence/wbs-4.1/absent.out). [Composition still returned the original history](ArchitectureRepository/evidence/wbs-4.1/independent.out). After restart the [causal answer](ArchitectureRepository/evidence/wbs-4.1/back.out) matched the first response byte for byte. |
| Stop temporal and submit the original library plan | Composition stayed registered and [refused the request](ArchitectureRepository/evidence/wbs-4.1/missing.out). No decision was returned. |
| Restart temporal and resubmit | The [restored output](ArchitectureRepository/evidence/wbs-4.1/restored.out) matched the original composition response byte for byte. |
| Stop and restart composition itself | The service disappeared from the registry. The request failed while absent, then reproduced the original response. |
| Stop the Python adapter and restart the store | The TypeScript adapter stayed available. The probe recalled four stored assertions without invoking the Python adapter. The journal hash stayed identical through learn, recall and comparison after restart. |

The [console log](ArchitectureRepository/evidence/wbs-4.4/console.log) shows each registry transition. The [result summary](ArchitectureRepository/evidence/wbs-4.4/results.json) records the encoding comparisons and journal digest. The same four records survived the store restart.

Two earlier checks exposed problems. Stopping a feature left a provider active because the aggregate feature still required it. The test now stops the provider bundle directly. A Windows line-ending error also split successful composition responses into extra records. The bridge now writes explicit line separators, and the test checks every response count and value.

## Service test coverage {#coverage}

The [original 75-request archive](ArchitectureRepository/evidence/runtime-validation-v1/runtime-validation-v1.zip) stops at 2.2 for composition. We kept those requests and added 24 disguised plans, 24 courier histories and three invalid histories. All 126 passed against the unchanged Java providers and live Karaf. The [baseline inventory](ArchitectureRepository/evidence/runtime-parity-v1/inventory.json) lists every case.

Build 0.3.1 added 65 causal requests. Build 0.3.2 added 39 simulation requests. Build 0.3.3 added 22 alternatives requests. Build 0.3.4 added 33 recorder requests. Build 0.3.5 added nine tree requests. All 294 service requests matched the expected results or rejection reasons in both execution paths. That total counts each request once. The [case inventory](ArchitectureRepository/evidence/wbs-4.4/inventory.json) maps each engine’s case IDs in order to the lines in its input and output files.

| Experiment | What the installed service demonstrated |
|---|---|
| [2.3](Intellectus_Ethical_Understanding_Reconstruction.md#completion) and [2.4](Intellectus_Ethical_Understanding_Evaluation.md#completion) | Composition matched all 24 histories, including links, final states, unmet goals and hashes. The events, final states and unmet goals also matched the separately recorded predictions. |
| [3.1](Intellectus_Ethical_Understanding_Causal.md#completion) | The 17 cases reproduced the public values or errors. Suppressing the notice left zero slots. Stopping dispatch left one. |
| [3.2](Intellectus_Ethical_Understanding_Uncertainty.md#completion) | All 11 scenarios reproduced the 42 joint evaluations. With the hold rule unknown, both zero and one free slot remained possible. |
| [3.3](Intellectus_Ethical_Understanding_Routing.md#completion) | Temporal replay validated 24 supplied schedules and rejected an overlap, an incorrect retry state and a false success. Three distinct causal requests covered all 14 recorded retry decisions. The external fixture chose the routes. |
| [3.4](Intellectus_Ethical_Understanding_Interventions.md#limits) | Reference integrity checks stay outside Karaf. No blind inputs or answers were used. |

[WBS 4.1](Intellectus_Ethical_Understanding_Simulation.md#completion) checks the schedule generation itself. The simulation service reproduced 24 public plans and passed 15 controls. Compare the [direct Java results](ArchitectureRepository/evidence/wbs-4.1/simulation.direct.json) and [registered outputs](ArchitectureRepository/evidence/wbs-4.1/simulation.out) against the [expected answers](ArchitectureRepository/evidence/wbs-4.1/simulation.expected.json).

[WBS 4.4](Intellectus_Ethical_Understanding_Prediction.md#method) uses the simulation provider’s tree/1 profile. The 96 public development queries and the separate restricted evaluation run outside the 294-request regression count.

[WBS 4.2](Intellectus_Ethical_Understanding_Alternatives.md#completion) runs the three policies under matched conditions. The [comparison table](ArchitectureRepository/evidence/wbs-4.2/options.csv) retains the requested option, its availability, the actual response and each party’s arrival.

The 65 causal requests include 34 additional controls. Inspect the [requests](ArchitectureRepository/evidence/wbs-4.1/causal.in) and [responses](ArchitectureRepository/evidence/wbs-4.1/causal.out). In the extracted archive, compare recorded/causal.direct.json against recorded/causal.expected.json and the registered provider output. The individual public studies preserve their original scope.

| Original test | Added runtime check |
|---|---|
| [1.1 Baseline](Intellectus_Ethical_Understanding_Baseline.md#completion) | Python and TypeScript encoding parity, adapter restart, journal recall, [council correction and invalid candidate input](ArchitectureRepository/evidence/wbs-4.1/council.out) |
| [1.2 Contract](Intellectus_Ethical_Understanding_Contract.md#completion) | Preserve the independent library calculation. Use its outcomes to check library flows. |
| [1.3 Protocol](Intellectus_Ethical_Understanding_Protocol.md#completion) | Keep allocation and scoring outside the runtime. The live suite receives only public examples. |
| [1.4 Architecture](Intellectus_Ethical_Understanding_Architecture.md#completion) | [14 packet cases](ArchitectureRepository/evidence/wbs-4.1/decision.out) cover a linked revision and 13 rejection reasons. Plan accounting stays outside the service. |
| [2.1 Temporal schema](Intellectus_Ethical_Understanding_Temporal.md#completion) | [32 histories](ArchitectureRepository/evidence/wbs-4.1/temporal.out) compare final states and errors with the archived expected results. |
| [2.2 Composition](Intellectus_Ethical_Understanding_Composition.md#completion) | [27 calls](ArchitectureRepository/evidence/wbs-4.1/composition.in) compare [complete traces and failures](ArchitectureRepository/evidence/wbs-4.1/composition.out), including unmet service goals and evidence links. |

These are synthetic service checks. The council receives supplied candidates. The journal probe has a dedicated store and does not automatically retain every engine response. No live model, general-purpose ontology store, causal simulator, ethical planner or real-world execution gateway was qualified.

## Coverage and test density {#density}

All four measured components meet the [development standards](development-standards.md#tests) of at least 99% line coverage and 90% test density. [Download the counts](ArchitectureRepository/evidence/wbs-4.4/coverage.json).

| Component | Executable lines reached | Scored lines meeting the density target |
|---|---|---|
| Java runtime including probes | 1130/1133 (99.74%) | 1107/1133 (97.71%) |
| Understanding TypeScript source | 1,809/1,817 (99.56%) | 1,669/1,766 (94.51%) |
| Knowledge research JavaScript | 478/480 (99.58%) | 394/420 (93.81%) |
| Node language bridge | 15/15 (100%) | 8/8 (100%) |

JaCoCo recorded 579 of 715 Java branches (80.98%). Line coverage and branch coverage answer different questions. A line containing a condition can run even when only one outcome occurs. Java density uses an experimental estimate of decision depth. A line reached only by Karaf receives one lifecycle trace.

The 321 direct Java checks include the same 294 public requests run in Karaf. They also exercise storage failures, invalid requests, conflicting validator results and service faults. Witness tracked 277 Node tests. Child processes count under their parent test. The command-line checks use a simulated inference response and make no claim about live model performance.

Coverage excludes other repository products, Python research scripts, test harness scripts, dependencies and frozen copies. The 12 Python checks ran separately. No repository-wide percentage was calculated.

## Run on another machine {#replay}

For the unchanged providers download the [126-request baseline](ArchitectureRepository/evidence/runtime-parity-v1/runtime-parity-v1.zip). Its SHA-256 is `9b5e6abe68d378e210780fdf5e6ee3db34fb837fc14721a49dd07ee812939d6b`. Use the same commands below in a separate directory. Expect 146 direct Java checks.

For the five providers download the [0.3.1 validation replay archive](ArchitectureRepository/evidence/runtime-causal-v1/runtime-causal-v1.zip). Its SHA-256 is `1cf38db6d799f0534d5229c247890778a938e3b761d1c3dd102cbbfe5c3f2c57`. Expect 212 direct Java checks.

For six providers download the [0.3.2 replay archive](ArchitectureRepository/evidence/wbs-4.1/wbs-4.1-v1.zip). Its [replay instructions](Intellectus_Ethical_Understanding_Simulation.md#replay) include the original checksum.

For the seven providers in 4.2 download the [0.3.3 replay archive](ArchitectureRepository/evidence/wbs-4.2/wbs-4.2-v1.zip). The original checksum is on the [4.2 replay page](Intellectus_Ethical_Understanding_Alternatives.md#replay).

The [0.3.4 replay archive](ArchitectureRepository/evidence/wbs-4.3/wbs-4.3-v1.zip) preserves the first recorder run. For the current eight providers download the [0.3.5 replay archive](ArchitectureRepository/evidence/wbs-4.4/wbs-4.4-v1.zip). It includes source, fixtures, pinned dependencies, expected results, per-test traces and the original and new behavioral outputs. Verify the ZIP with Get-FileHash before extraction.

```
7043ba415a3e32e5f0e29e5aaacebcd39c159c6e4da367ff330200497134da8e
```

Use a clean directory on Windows with PowerShell 7, JDK 17.0.20.1, Python 3.14.2, Node 22.23.2 and npm 10.9.8. Set JAVA_HOME to the JDK directory and put python, node and pwsh on PATH. Supply the original Apache Karaf 4.4.13 binary ZIP. The recorded distribution SHA-256 was `b0afa5b7af1388f8f5be35bb5d6a82ad8c70c699347193590f7242781c295756`.

```powershell
python verify.py
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
python verify.py C:/path/to/apache-karaf-4.4.13.zip
```

The first command verifies the packaged files. Use the npm registry or a populated cache. The runner verifies Gson and JaCoCo against pinned hashes and fetches missing JARs from Maven Central. The last command recompiles Understanding, compares both builds, runs 289 checks including the 277 Node tests and verifies each corpus. It then builds the bundles and starts a disposable local Karaf instance with SSH and management features disabled. It prints the new run directory and shuts down the instance after the checks.

Expect PASS, a match for recorded coverage and per-line attribution, and exit code zero. Inspect recorded/comparison/original.json and current.json for the 251 functions and 200 path searches. The comparison replaces generated concept identifiers by creation order and removes assertion timestamps. Compare recorded/results.json and trial.ndjson to the new run. Inspect recorded/java-lines.json, tests.json, attribution.json, witness.tap and the four detailed component reports to trace individual results. If a check fails, retain console.log and the corresponding .in, .out and .expected.json files. A registered service can still be unavailable when its dependency is offline. Treat that as a runtime failure, never as a negative judgment about a case.

[Original runtime 0.3.0 baseline](ArchitectureRepository/evidence/karaf-0.3.0/runtime-0.3.0.zip) · [Earlier runtime 0.2.0 archive](ArchitectureRepository/evidence/karaf-0.2.0/runtime-0.2.0.zip)
