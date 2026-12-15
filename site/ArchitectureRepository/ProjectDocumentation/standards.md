# Documentation and research standard

Canonical sources live in ArchitectureRepository. The website presents a generated view of these records. Submit changes through a branch and pull request.

See [development standards for contributors](development-standards.md) for implementation, testing and repeatable evidence.

## Required records
| Record | Required fields |
|---|---|
| Architecture | Context, boundaries, interfaces, ADRs, dependencies |
| Experiment | Question, hypotheses, protocol, oracle, controls, falsifiers, results |
| Evidence | Run ID, environment, source revision, raw artifact hashes, scope |
| Metric | Definition, unit, sampling, baseline, repetitions, limitations |
| Model/dataset | Version, provenance, license, training/evaluation separation |
| Release | Version, build, test results, checksums, notices, approval |

## Experiment facts pages

Include a **What did we learn?** section on every new experiment facts page and whenever revising one. Use the heading `## What did we learn? {#lessons}` after the results and before the replay instructions.

Explain the main finding in plain language and point to the observation or comparison that supports it. Say who benefits or bears a cost when the evidence allows. Distinguish measured effects from possible consequences. Explain what remains uncertain and which decision or next test follows. If the result was negative or inconclusive, say what it ruled out or why the question remains open.

## Writing rules
Use plain language and concrete examples. Define unfamiliar technical terms. Distinguish a proposed capability from an observation and a verified conclusion. Never retroactively edit a frozen report to match a later hypothesis. Keep internal research evidence private until approved for publication. Publish negative findings as carefully as successful ones.

## Visual style
Use the Intellectus emblem, deep green headers, gold accents and high-contrast text. Support light and dark reading modes. Keep the theme and chart styles together in the theme directory. Every diagram needs an accessible explanation.
