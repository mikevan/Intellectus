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

## Writing rules
Use plain language and concrete examples. Define unfamiliar technical terms. Distinguish a proposed capability from an observation and a verified conclusion. Never retroactively edit a frozen report to match a later hypothesis. Keep internal research evidence private until approved for publication. Publish negative findings as carefully as successful ones.

## Visual style
Use the Intellectus emblem, deep green headers, gold accents and high-contrast text. Support light and dark reading modes. Keep the theme and chart styles together in the theme directory. Every diagram needs an accessible explanation.
