<div align="center">
  <a href="https://mikevan.github.io/Intellectus/">
    <img src="site/ArchitectureRepository/ProjectDocumentation/theme/intellectus.png" alt="Intellectus logo" width="128">
  </a>
  <h1>Intellectus</h1>
  <p><strong>Semantic Software Engineering Platform</strong></p>
  <p>Semantic understanding beyond implementation.</p>
  <p><a href="https://mikevan.github.io/Intellectus/"><strong>Visit the Intellectus website</strong></a></p>
</div>

## Repository layout

[Production source](src/) and [tests](test/README.md) have separate roots. The runtime entry point is [console.py](src/IntellectusRuntime/observation/console.py). See the [runtime guide](IntellectusRuntime/README.md) for prerequisites and the separate Karaf bundle build.

To assemble the local observation console, MCP proxy, Council, host and temporal service, prepare the pinned dependencies, then create a new ZIP from the repository root.

~~~powershell
python -B test/qualification/dependencies.py
python -B tools/package_runtime.py intellectus-runtime.zip
~~~

Extract the ZIP to an empty directory and run `python -B src/IntellectusRuntime/observation/console.py` there. The archive includes the runtime files, the Windows Colibri launcher and the pinned Gson library. Supply Python, Node.js, a JDK, Karaf, Colibri and Qwen separately. The archive excludes the development workspace, test suites and historical studies. It does not include the separate editor extensions or the full Karaf feature distribution.

## Our mission

The mission of Intellectus is to develop and maintain an open-source Semantic Software Engineering Platform that enables artificial intelligence systems to understand the purpose, behavior, and methods of software systems by applying a flow-based semantic model represented through a temporal ontology.
Through independently operating specialist models, deterministic analysis, LoRA training, and Colibri-based inference, Intellectus seeks to acquire, verify, preserve, and apply that understanding independently of the original implementation.

[Source code](https://github.com/mikevan/Intellectus/tree/main)

## Install and verify

On Windows, run `pwsh -NoProfile -File ./Bootstrap-Intellectus.ps1` from your checkout. See the [fresh-machine setup guide](site/ArchitectureRepository/ProjectDocumentation/portability.md) for prerequisites, Linux and macOS commands, and optional experiment dependencies.

## Why Intellectus?

Modern artificial intelligence systems can examine software, describe its behavior, and explain how individual functions and application flows interact. Intellectus does not seek to recreate that capability.

Instead, Intellectus investigates whether an understanding of software can be acquired, explicitly represented, preserved, independently verified, and applied independently of the artificial intelligence system and implementation from which it was derived.

The research explores a temporal, flow-based ontology that represents what an application accomplishes, how its state changes over time, and how individual flows compose into a broader functional purpose.

Our central research hypothesis is that this representation can contain sufficient semantic knowledge for an independent intelligence to understand individual flows, explain their relationships, predict application behavior, and produce a coherent narrative of its functional purpose without access to the original implementation.

We evaluate understanding through independently observable evidence rather than the plausibility of an explanation or the confidence of the intelligence producing it. To test that hypothesis, we will compare ontology-based understanding with conventional AI analysis of source code and ordinary semantic summaries, using the same behavioral questions and previously unseen scenarios.

Intellectus does not presume that its approach offers an advantage over existing artificial intelligence systems. Establishing whether such an advantage exists is itself a research objective.

## Explore the project

| Explore | What you’ll find |
| --- | --- |
| [Projects and modules](https://mikevan.github.io/Intellectus/projects.html) | the modular runtime and research components. |
| [Get started](https://mikevan.github.io/Intellectus/get-started.html) | begin with the research model and reproduction prerequisites. |
| [Documentation](https://mikevan.github.io/Intellectus/documentation.html) | user, developer and architecture guides. |
| [Research](https://mikevan.github.io/Intellectus/research.html) | questions, methods, results and future work. |
| [Architecture Repository](https://mikevan.github.io/Intellectus/archive.html) | original research records and source documents. |
| [Analytics](https://mikevan.github.io/Intellectus/analytics.html) | measured historical results and their interpretation. |
| [Downloads](https://mikevan.github.io/Intellectus/downloads.html) | releases, compatibility and verification. |
| [Community](https://mikevan.github.io/Intellectus/community.html) | contribute and participate. |

## Understanding through reconstruction

[The round-trip experiment](https://mikevan.github.io/Intellectus/round-trip.html) starts with Python, acquires a temporal ontology, generates TypeScript, then independently acquires a new ontology from TypeScript and reconstructs Python without the original source. Independent verification compares the two Python applications.

## Semantic-first development

[The semantic-first workflow](https://mikevan.github.io/Intellectus/semantic-first.html) starts with a developer-authored semantic model rather than existing source. The model expresses required behavior; languages become implementation choices.

[Charter](https://mikevan.github.io/Intellectus/charter.html) · [Standards](https://mikevan.github.io/Intellectus/standards.html) · [Validation](https://mikevan.github.io/Intellectus/testing.html) · [Glossary](https://mikevan.github.io/Intellectus/glossary.html) · [Semantic model](https://mikevan.github.io/Intellectus/semantic-model.html)

<details>
<summary>Research findings and evidence</summary>

## Research at a glance

| Finding | Evidence | Interpretation |
|---|---|---|
| Cross-language reconstruction | RT-1 through RT-4 | Demonstrated within declared obligations |
| Implicit optimization | Paired explicit/disabled optimization trials | Not demonstrated; motivated redesign |
| Heterogeneous committee | Four live qualifications | Operational feasibility, not successful AI understanding |
| Behavioral convergence | P1/P2; four equivalent implementations, two controls | Demonstrated on bounded arithmetic fixtures |
| Deliberative correction | [P3 runs](site/ArchitectureRepository/research/P3-P4-Research-Record.md#p3--deliberative-correction) | Two live runs missed qualification |
| Domain contribution | [P4 pilots](site/ArchitectureRepository/research/P3-P4-Research-Record.md#p4--contribution-of-domain-context) | Context improved explanations. Strict verified claims remained at 0/8. |

[Research analytics](site/ArchitectureRepository/analytics/README.md) · [Testing curriculum](site/ArchitectureRepository/research/Testing-Curriculum.md) · [Decision register](site/ArchitectureRepository/research/Research-Decision-Register.md) · [Architecture Repository](site/ArchitectureRepository/README.md)

![MBCC comparison across round-trip experiments](site/ArchitectureRepository/analytics/mbcc.svg)

The paired experiments showed that the existing representation preserves redundant structure unless explicitly transformed. This finding led to a redesign of the knowledge model, not a retrospective change to experimental criteria.

## Research program

```mermaid
flowchart TD
 A["RT-1–4: reconstruction and controls"] --> B["Finding: structural identity is not meaning"]
 B --> C["Phase I: heterogeneous committee"]
 C --> D["P1/P2: deterministic baseline"]
 D --> E["P3/P4: correction and context"]
 E --> F["RT-5 onward: formal convergence and ablation"]
 F --> G["Future: synthesis and prospective understanding"]
```

Read the [continuity charter](site/ArchitectureRepository/Intellectus-Research-Continuity.md) for the intellectual vision, attribution, and instructions for future researchers. All historical reports, original evidence and source remain preserved. No claim of general semantic understanding or production readiness is made.

The monorepo retains constituent projects at its root; [snapshot provenance](snapshot-sources.json) records their origin. See the [architecture decision](site/ArchitectureRepository/architecture/ADR-001-Intellectus-Architecture.md) for the consolidation. Individual component licensing applies.

</details>
