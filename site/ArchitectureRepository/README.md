# Intellectus | Architecture Repository

**Research director: Michael Van Geertruy**

The research program seeks an evidence-grounded representation of computational meaning that is not dictated by programming language or implementation. Its findings are published openly, including unsuccessful hypotheses.

## Research portfolio

| Read | Purpose |
|---|---|
| [Analytics and charts](analytics/README.md) | Quantitative results, complexity, local inference overhead, verified behavior |
| [Compositional understanding](research/Compositional-Understanding/README.md) | KeepSafe and MVS source inventory, specialist architecture and CU-1 protocol draft |
| [Inter-specialist communication](research/Inter-Specialist-Communication/Findings.md) | Controlled comparison of evidence representation and instruction alignment |
| [Application flow and mission discovery](research/Application-Mission/README.md) | Flow-level evidence, mission and preservation obligations |
| [Testing curriculum](research/Testing-Curriculum.md) | Research questions, controls, gates, sequence and status |
| [Research decision register](research/Research-Decision-Register.md) | Evidence supporting each architectural direction |
| [Research continuity charter](Intellectus-Research-Continuity.md) | Intellectual vision, authorship, roadmap and reproduction |
| [Current scope](research/Current-Research-Scope.md) | Contemporary understanding first; future reasoning deferred |
| [Architecture and implementation plan](architecture/Intellectus-Architecture-and-Implementation-Plan.md) | Research backend and technical roadmap |
| [Semantic knowledge contract](architecture/Semantic-Knowledge-Contract.md) | Claim, evidence and specialist interfaces |
| [Style manual](standards/Intellectus-Style-Manual.md) | Documentation and engineering conventions |

![Round-trip complexity](analytics/mbcc.svg)

Start with the [experiment environment setup](ProjectDocumentation/experiment-setup.md), then choose the [run instructions for the experiment](ProjectDocumentation/experiment-runs.md).

## Planned current research

| Experiment | Research question | Proposed method / acceptance evidence | Status |
|---|---|---|---|
| TFO-1 | Representational adequacy | Map all six verified flows, including rejection precedence, state changes, and cross-flow dependencies; record any semantic loss. | Planned |
| TFO-2 | Independent semantic acquisition | Acquire the ontology from application evidence without the reference ontology or oracle answers; measure flow and claim accuracy separately from serialization. | Planned |
| TFO-3 | Temporal comprehension | Predict behavior without source code; compare no knowledge, prior representation, complete temporal ontology, and ontology with explicit inter-flow links removed. | Planned |
| TFO-4 | Mission comprehension | Explain individual flows, their cooperation, invariants, failure outcomes and application mission using only the acquired ontology; check factual claims independently. | Planned |
| TFO-5 | Evidence qualification | Measure strict P4 field-level verification against the unchanged rubric; separate supported, contradicted and unresolved claims. | Planned |
| TFO-6 | Knowledge retention and transfer | Reuse qualified knowledge in a fresh independent model session without source or prior conversation; repeat prediction and mission checks. | Planned |
| TFO-7 | Language-independent reconstruction | Encode the qualified ontology in Python and TypeScript and compare both against independent behavioral evidence; differing structural complexity is permitted. | Planned |

[Temporal Flow Ontology research programme](research/Temporal-Flow-Ontology-Research-Plan.md)

## Experimental record

| Stage | State | Reports |
|---|---|---|
| RT-1 | Complete | [Report](experiments/RT-1/RT-1-Experiment-Report.md) |
| RT-2 | Complete | [Protocol](experiments/RT-2/RT-2-Experiment-Protocol.md), [report](experiments/RT-2/RT-2-Experiment-Report.md) |
| RT-3 | Complete | [Report](experiments/RT-3/RT-3-Experiment-Report.md) |
| RT-4 | Complete | [Report](experiments/RT-4/RT-4-Experiment-Report.md) |
| RT-1–4 interpretation | Complete | [Research summary](research/Intellectus-RT-1-4-Research-Summary.md) |
| Phase I | Qualified operationally | [Foundation](research/Phase-I-Research-Foundation.md), [findings](research/Phase-I-Live-Deliberation-Findings.md) |
| P1/P2 | Engineering pilots passed | [Findings](research/P1-P2-Pilot-Findings.md) |
| P3/P4 | P3 did not qualify. P4 completed two exploratory pilots. | [Research record](research/P3-P4-Research-Record.md) |
| RT-5 | Draft; not executed | [Draft protocol](experiments/RT-5/RT-5-Draft-Protocol.md) |

## Design and evidence

- [Research direction and owner decisions](architecture/Research-Direction.md)
- [Architecture ADR](architecture/ADR-001-Intellectus-Architecture.md)
- [Future linguistic sharding spike](research/Intellectus-Linguistic-Sharding-Spike.md)
- [Raw qualification evidence](evidence/phase-I/)
- [Historical artifact manifest](evidence/historical-manifest.json)
- [Research implementation](../Understanding/research/knowledge/)

Historical documents retain their original wording, former internal classification and machine paths. The owner authorized open research publication. The supplied artifact directories are selected preserved evidence, not a complete standalone build environment. New analyses interpret, but do not modify, frozen experiment records.
