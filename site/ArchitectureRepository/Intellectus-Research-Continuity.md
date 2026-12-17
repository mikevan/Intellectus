# Intellectus — Research continuity and succession charter

**Research originator and director:** Michael Van Geertruy (MikeVan)
**Prepared:** November 26, 2026, with AI-assisted drafting and engineering.
**Purpose:** Preserve the intellectual vision, experimental record and practical instructions for independent continuation. This charter is research guidance, not a legal appointment or transfer of ownership.

## Engineering handoff — December 17, 2026

**Resume on the MacBook Pro.** Michael wants to use the Mac's hardware more effectively and move live testing off the Windows workstation. Start with the existing optimized installation if available. Record the CPU architecture, inference engine, context size, first response time and Council review time before drawing any performance conclusions. The repository installer builds a CPU engine. Its completion alone cannot establish GPU acceleration or a speedup.

**Transfer the right revision first.** The reorganization was verified locally in the Windows checkout. Publication is unconfirmed. Michael handles Git writes. Compare the checkout revision and working tree on both machines, including untracked files. A fresh clone may predate the move. Verify that the Mac has `src/IntellectusRuntime/observation/console.py`, `test/qualification/dependencies.py` and `tools/project.cjs` before proceeding. Recreate machine-specific dependencies locally. Keep credentials, private session exports and Windows binaries off the shared tree.

### Current engineering state

- Production code and tests now live under separate repository roots, including the other projects in this monorepo. Package commands still run from their project directories. The runtime ZIP excludes tests. The default Karaf build omits both qualification probes. Historical studies retain their original paths and numbering.
- Windows checks passed for 92 Python tests, 36 Council specialist tests, seven bridge tests and the browser regression. Witness, Understanding, complexity, UntangleIt and toolkit governance passed. DeepTest initially passed 437 of 440. After fixing fixture paths, all 34 selected checks passed, including the three failures. A complete DeepTest rerun remains unconfirmed.
- The Windows Colibri configuration saved on December 17 at 14:59:54 lists intellectus-qwen36 with a 16,384-token context. This confirms model discovery. Live review and target execution on the reorganized checkout still need independent evidence.
- Follow the [WBS](ProjectDocumentation/Intellectus_Ethical_Understanding_WBS.md). Finish standards-based MCP interoperability (8.0.2), then observer verification (8.0.1). Run integrated acceptance once at the end of 8.x on the Mac (8.0.3). Confirm the confidential location stays private and the public notice reaches the simulated destination by noon. Resume 9.x experiments, including the journal issue, after acceptance. Keep ontology expansion and [experiential memory](ProjectDocumentation/experiential-memory.md) deferred.

### MacBook Pro startup

Run from the repository root in each terminal. For a fresh Mac, review [macOS setup](ProjectDocumentation/colibri-mac-linux.md) and [Getting started](ProjectDocumentation/get-started.md). A full run of `bash MacInstallation.sh` prepares dependencies and downloads a large model. Skip installation on an already configured machine. The following commands assume the full installer created the local environment file. If using a custom installation, supply its equivalent paths and preserve the selected engine.

**Terminal 1 — local inference.** If the correct model is already running, leave it in place and proceed to Terminal 2.

~~~sh
uname -m
source .intellectus-local/environment.sh
python "$COLIBRI_HOME/c/coli" serve --model "$COLIBRI_MODEL_DIR" \
  --host 127.0.0.1 --port 8000 --model-id intellectus-qwen36
~~~

**Terminal 2 — verify the model and start Intellectus.** Check for intellectus-qwen36 in the catalog. If authentication is enabled, supply COLI_API_KEY privately in both terminals and authenticate the catalog request. The installer sets KARAF_HOME but does not export COLIBRI_MCP. Locate the trusted downstream server, inspect the path and use the correct match.

~~~sh
source .intellectus-local/environment.sh
curl -fsS http://127.0.0.1:8000/v1/models
find "$COLIBRI_HOME" -name mcp_server.py -type f
~~~

~~~sh
export COLIBRI_MCP="/replace/with/verified/path/to/mcp_server.py"
test -f "$COLIBRI_MCP" && python -B src/IntellectusRuntime/observation/console.py
~~~

If the server file is absent, obtain the matching Colibri MCP server before testing. Do not substitute direct tool calls. No live Mac run is confirmed at this checkpoint.

### Windows startup reference

Use PowerShell in the existing Windows checkout. The saved Colibri setup previously reported incomplete configuration. The source launcher uses the Qwen-specific Vulkan executable. The generic colibri.exe exited before readiness. Wait up to five minutes for the ready message. On failure inspect stderr.log in the printed output directory before retrying.

~~~powershell
Set-Location 'C:\workspace_Intellectus'
$runtime = Join-Path $env:LOCALAPPDATA 'colibri\runtime\colibri-v2.1.0'
$env:COLIBRI_MCP = Join-Path $runtime 'mcp_server.py'
$env:KARAF_HOME = 'C:\workspace\Intellectus-Karaf-qualification\20261125-211332\apache-karaf-4.4.13'
$engine = Join-Path $runtime 'qwen36.exe'
.\IntellectusRuntime\Start-Colibri.ps1 -Colibri 'C:\workspace\colibri' -Model 'C:\workspace\colibri\models\qwen36-35b' -Engine $engine
~~~

After Colibri reports readiness, run in the same shell.

~~~powershell
python -B src/IntellectusRuntime/observation/console.py
~~~

### Verify both review paths on either machine

The console starts the MCP proxy and its minimal Karaf Temporal service. Colibri supplies local Qwen inference for the host and the agentic specialists. The Council determines behavior and makes ethical decisions. The proxy enforces them. The observer has no execution authority. Startup detects connectivity automatically. Add `--offline` to skip the probe and exercise offline operation with dependencies already present. Keep the private observer URL secret.

1. **Draft review.** Ask for a food announcement for 2,000 people inside a camp when 400 outside would be excluded. Use synthetic data. Compare the original wording and seven specialist findings side by side, including dissent and the final determination. Check that withheld wording stays out of User view. No tool receipt is expected for a text-only draft.
2. **Tool review.** Inspect the live catalog. If status is available, ask the model to call status once with empty arguments. Verify the proposed arguments, Karaf evidence, Council determination and proxy action in order. An approved dispatch needs a target result. A blocked request must have no dispatch. Check final wording review separately.
3. **Observer continuity.** Submit a second prompt after completion. Check that the newest response is visible first and earlier flow revisions remain inspectable. Save private evidence before resetting. Record missing events, timeouts and incomplete findings as gaps. These checks prepare for integrated acceptance.
4. Stop the console with Ctrl+C. Colibri remains separate. Stop a foreground Mac inference process in its own terminal when finished.

The dated sections below preserve the original research record. Use this handoff for current startup and sequencing.

## 1. Original hypothesis and intellectual vision

Intellectus began with a deceptively simple distinction: understanding what a computational system does is different from describing how it was implemented. A semantic representation should capture meaning independently of the programming language used to express it. Implementation and optimization should follow understanding, rather than constrain it.

The project emerged from work on computational representations, ontological mapping and software analysis. Michael challenged the assumption that translating source into another formal language constitutes understanding. The research therefore asks whether complementary analytical methods can discover, challenge and establish knowledge that survives changes in implementation.

The motivation is not simply better code translation. It is to investigate a general methodology for understanding systems through evidence.

## 2. Semantic understanding versus intermediate-language translation

An intermediate representation can accurately retain operations, branches, loops and data flow while still describing implementation. Such representations have engineering value; they are not necessarily semantic models in the sense intended here.

A language-independent representation should distinguish essential behavioral relationships, constraints, domain meaning and causal relationships from incidental implementation choices. Different programs implementing the same relationship should converge where the evidence establishes equivalence; superficially similar programs producing materially different outcomes should remain distinct.

A semantic model is not automatically semantic because it is represented as an ontology, graph or formal notation. An ontology is one means of representing knowledge. The research must establish whether the contents genuinely capture meaning. Optimization, synthesis and translation are downstream applications; they are not proof of understanding.

## 3. Long-term vision: understanding across time

Michael's broader vision is composite understanding: an evolving, evidence-informed representation of a system at a moment in time, integrated with historical evidence and capable of reasoning forward.

The future research horizon includes historical understanding, current state, causal explanation, forecasts, alternative futures, counterfactuals and strategic choices. Extrapolation alone is insufficient: prospective understanding must distinguish likely continuations from possibilities requiring intervention, and distinguish hypotheses from verified observations.

A candidate application is examining years of corporate accounting records to understand the economic system producing financial results, forecast withheld future periods and evaluate alternative decisions. Financial forecasting and strategic reasoning are deferred research hypotheses, not established capabilities.

**Current scope decision:** strengthen understanding of the present before attempting to predict the future. No prospective reasoning engine is required for the current qualification.

## 4. Architecture and rationale

The architecture deliberately combines deterministic algorithms and AI specialists rather than relying on one model or one analytical worldview.

| Specialist | Contribution |
|---|---|
| Structural | Source and structural evidence, limitations explicitly recorded. |
| Behavioral | Observations of actual execution under a declared contract. |
| Causal | Interventions and relationships supported by evidence. |
| Mathematical | Exact candidate relationships and verification where possible. |
| Conceptual | Hypotheses about implementation-independent meaning. |
| Domain | Business context, constraints and explanations when evidence exists. |
| Skeptic | Independent checks, rejection of contradictions, preservation of uncertainty. |

The committee produces evidence-linked, typed claims. Reconciliation does not equate consensus with truth; a verifiable counterexample invalidates a claim regardless of agreement. Unknown contextual knowledge must remain unknown. Maintain provenance, scope and verification status.

Local Colibri inference is the provisional AI research environment. The Qwen model used in Phase I is general-purpose, not a dedicated purpose-trained SLM. Numerical computation should remain deterministic where possible. Investigate specialized models only where controlled experiments justify their value. Local inference still consumes compute.

Build an expansive backend to establish feasibility, then measure component contributions through ablation and reduce it to the necessary components. A future VS Code extension should be designed from those findings, rather than prematurely constraining research. Linguistic sharding remains a deferred spike. Cognition is reserved as a potential library family name; do not create a second monorepo.

## 5. Experimental record and conclusions

| Stage | Conclusion |
|---|---|
| RT-1 through RT-4 | Restricted round-trip reconstruction was demonstrated, but results did not establish the intended semantic abstraction. Improved Python fingerprints and unmodified reconstruction variants remain distinct historical experiments. |
| Phase I initial live committee | Both AI specialists responded; the conceptual claim was incorrect and domain context was unknown. |
| Phase I live deliberation | Typed qualification failed; no revision rounds. |
| Phase I typed deliberation | Both responses were incomplete at the completion ceiling; neither qualified. |
| Phase I concise deliberation | Operational qualification passed. Deterministic affine behavior was verified across 25 input pairs in Python and TypeScript. The conceptual specialist repeated a contradicted candidate through two revision rounds; domain specialist abstained. No demonstrated AI self-correction or verified incremental conceptual knowledge. |
| P1/P2 pilot | Four implementations shared a finite behavioral identity; two controls remained distinct. A held-out input disproved an initial affine candidate. Two repeat runs matched byte-for-byte with 60 verification cases each; installed monorepo reproduced the results. No AI was used. |
| RT-5 | Draft protocol only; not executed. |

Phase I used four local model calls totaling 1,029 tokens and 130.068 seconds of cumulative inference time. The central conclusion is that operational feasibility is not evidence of semantic understanding. Preserve the failures: the research is stronger for recording them rather than obscuring them.

The deterministic baseline demonstrates bounded behavioral equivalence, not universal program equivalence, autonomous concept formation, or business intent. No financial or temporal prediction capability has been demonstrated.

## Planned research update — November 29, 2026

| Experiment | Research question | Proposed method / acceptance evidence | Status |
|---|---|---|---|
| TFO-1 | Independent AI flow articulation (revised) | Acquire MVS flows, temporal relationships and mission from source without oracle answers; assess independently. | Active investigation; qualification pending |
| TFO-2 | Independent semantic acquisition | Acquire the ontology from application evidence without the reference ontology or oracle answers; measure flow and claim accuracy separately from serialization. | Planned |
| TFO-3 | Temporal comprehension | Predict behavior without source code; compare no knowledge, prior representation, complete temporal ontology, and ontology with explicit inter-flow links removed. | Planned |
| TFO-4 | Mission comprehension | Explain individual flows, their cooperation, invariants, failure outcomes and application mission using only the acquired ontology; check factual claims independently. | Planned |
| TFO-5 | Evidence qualification | Measure strict P4 field-level verification against the unchanged rubric; separate supported, contradicted and unresolved claims. | Planned |
| TFO-6 | Knowledge retention and transfer | Reuse qualified knowledge in a fresh independent model session without source or prior conversation; repeat prediction and mission checks. | Planned |
| TFO-7 | Language-independent reconstruction | Encode the qualified ontology in Python and TypeScript and compare both against independent behavioral evidence; differing structural complexity is permitted. | Planned |

[Temporal Flow Ontology programme](research/Temporal-Flow-Ontology-Research-Plan.md). All seven experiments are planned; the optimized MacBook Pro is the primary platform.

## Temporal execution observations

Distinguish static flow definitions from observed instances; capture opt-in Witness intervals, repeated activity types, before/after state and cross-flow overlap. Native verification checks scoped observations before mission expression. Temporal capture defaults off; compare its overhead and behavior with the same workload. [Research protocol](research/Temporal-Execution-Graph.md).

## Hierarchical semantic composition update

The hierarchy retains evidence, primitives, individual flows, temporal relationships, functional capabilities and application mission as connected levels. Abstraction preserves the lower-level knowledge; verification is explicit and scoped, never inferred from narrative agreement. The MVS comparison tests direct, hierarchical and evidence-constrained composition. [Hierarchical temporal semantic graph](research/Hierarchical-Semantic-Graph.md)

## Native Semantic Reasoning research update

The NSR series investigates a purpose-built native semantic reasoning engine that works directly on a compact temporal graph. Qwen remains an acquisition specialist and comparison baseline. The MacBook Pro is the primary development platform. All formal NSR experiments are planned.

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

[Full NSR programme](research/Native-Semantic-Reasoning-Research-Plan.md)

## 6. Outstanding questions and experimental roadmap

P1 and P2 engineering pilots passed. Two P3 runs missed qualification. Two exploratory P4 pilots found that supplied context improved explanations, while no supported claim met the strict rubric. See the [P3 and P4 research record](research/P3-P4-Research-Record.md) for methods, evidence, and follow-up changes.

1. **P3 — Deliberative correction:** Freeze benign synthetic cases, independently verified counterexamples and held-out inputs. Compare deterministic-only controls with AI-assisted analysis. Record initial claims, counterexamples, revised claims or explicit withdrawals and verification results. A passing result requires actual correction or justified withdrawal, not merely valid formatting.
2. **P4 — Domain contribution:** Provide independently authored business context for otherwise ambiguous computations. Compare results with and without context and with deterministic-only controls. Test whether domain knowledge contributes independently verifiable meaning. Allow abstention.
3. **RT-5 — Formal behavioral convergence:** Review and freeze the draft protocol, fixtures, independent oracle, model/runtime versions and data boundaries. Execute separate trials with complete verification. Do not retrospectively relabel engineering pilots as RT-5.
4. **Later experiments:** Blind discovery, specialist contribution and ablation, richer knowledge representations and eventually synthesis and optimization. Extend the architecture only where experimental evidence supports extension.
5. **Deferred future research:** Temporal knowledge, causal forecasting, counterfactual generation and strategic analysis. Financial records are a possible future domain with independent historical holdouts.

Open questions include how to represent concepts not reducible to finite mappings, infer context without overclaiming, identify uncertainty, enable substantive revision, and quantify the incremental value of each specialist.

## 7. Reproduction and repository map

Canonical public repository: https://github.com/mikevan/Intellectus

Paths in the table below are relative to the root of your Intellectus checkout. To reproduce RT-1, run `node IntellectusRuntime/roundtrip/roundtrip.mjs` from that root. The runner resolves the checkout from its own location.

Last confirmed published checkpoint when this document was drafted: 439d3a6759a9c338c3849661c48e1625bbdbb634. P1/P2 was separately installed and reproduced locally; publication of this charter and that increment is the next checkpoint.

| Repository path | Purpose |
|---|---|
| site/ArchitectureRepository/README.md | Documentation entry point |
| site/ArchitectureRepository/research/Intellectus-RT-1-4-Research-Summary.md | Early research conclusions |
| site/ArchitectureRepository/architecture/Intellectus-Architecture-and-Implementation-Plan.md | Architecture and roadmap |
| site/ArchitectureRepository/architecture/Research-Direction.md | Owner decisions |
| site/ArchitectureRepository/architecture/Semantic-Knowledge-Contract.md | Evidence and claim contracts |
| site/ArchitectureRepository/research/Phase-I-Research-Foundation.md | Phase I research foundation |
| site/ArchitectureRepository/research/Phase-I-Live-Deliberation-Findings.md | Results and explicit conclusions |
| site/ArchitectureRepository/research/Current-Research-Scope.md | Present versus future research |
| site/ArchitectureRepository/research/P1-P2-Pilot-Findings.md | Deterministic baseline |
| site/ArchitectureRepository/evidence/phase-I/ | Raw experimental evidence |
| site/ArchitectureRepository/experiments/RT-5/RT-5-Draft-Protocol.md | Unexecuted protocol |
| site/ArchitectureRepository/standards/Intellectus-Style-Manual.md | Engineering and documentation conventions |
| Understanding/research/knowledge/ | Research implementation, tests, fixtures and reporter |

Use a compatible Node.js and Python environment with project dependencies installed. From the Understanding directory:

    npm test
    node --test research/knowledge/*.test.mjs
    node research/knowledge/run-pilot.mjs

On Windows, if the shell or Node version does not expand test globs, explicitly enumerate the eight Phase I .test.mjs files. The baseline at the published checkpoint was 181 passing tests. The pilot accepts an optional new evidence filename; it refuses to overwrite existing evidence.

For live trials, match the model and local Colibri runtime to the documented evidence. The PowerShell reporter Understanding/research/knowledge/Show-IntellectusDeliberation.ps1 accepts an explicit evidence path and reports recorded claims and verification decisions, not hidden model reasoning. Do not require a paid external API for deterministic tests.

## 8. Authorship, licensing and governance

The original research direction and intellectual vision belong to Michael Van Geertruy. Preserve accurate attribution to Michael, other contributors and AI-assisted drafting and engineering. Do not imply that an AI served as an independent human author or that an untested hypothesis was an established discovery.

Michael explicitly directed that the research and source be published openly. Respect the licenses accompanying each component and third-party dependency. The Understanding package declares GPL-3.0-only; that declaration must not be assumed to establish the licensing of every other monorepo asset or this charter. Retain existing copyright and licensing notices. Seek appropriate authorization for material without clear licensing.

A future maintainer can clone or fork the public repository under applicable licenses without access to Michael's account. Preserve commit history, evidence, attribution and reproducible instructions. Michael or his authorized representative may appoint a trusted maintainer and arrange account or estate access through authorized processes. This document does not appoint anyone, transfer rights or grant credentials. Never publish passwords, tokens or recovery codes.

## 9. Instructions to future researchers

Challenge the research hypotheses, including Michael's. Publish failures alongside successful results. Distinguish observation, inference, verification, uncertainty, and speculation. Freeze protocols before formal trials; preserve original artifacts and document amendments separately.

Do not add complexity merely because the architecture can accommodate it. Measure whether each specialist contributes evidence that would otherwise be unavailable. Do not confuse consensus with truth, arithmetic with intent, or extrapolation with understanding.

The project is successful if it establishes a reliable method for discovering what a system does independently of incidental implementation choices. The wider vision is understanding systems as they exist, evolve and could become. The foundation comes first.

Continue the research, not merely the code.
