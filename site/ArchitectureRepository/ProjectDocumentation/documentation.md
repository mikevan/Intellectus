# Documentation

Start by [running Intellectus locally](get-started.md). The pilot tests whether six implementations follow the same rule. The guides below extend that question to shared state, translation and predictions about real workflows.

## Run an example

| Task | Requirements | What to check |
|---|---|---|
| [Trace a reservation](inventory.md) | Python | Inspect the orders after rejection and retry |
| [Compare six implementations](equivalence.md) | Python and Node 22 | Find the single input that contradicts a prediction |
| [Translate a discount rule](rt-1.md) | Python, Node 22, built Understanding and Complexity modules | Compare the original and generated decisions |
| [Examine a restore failure](workflows.md) | Browser | Trace a failed prediction to a missing condition |

## Work with the platform

[Contributor standards](development-standards.md) cover VS Code, AI assistance, coverage, density and MBCC.

- [User guide](user-guide.md) — Define a behavioral contract, compare observations and interpret a result.
- [Software components](projects.md) — Locate the module that records, represents or checks behavior.
- [Architecture](architecture.md) — Follow a translation through the adapters, runtime and verifier.
- [Semantic model](semantic-model.md) — Represent interactions through shared state and time.
- [Developer guide](developer-guide.md) — Change a module, verify a claim and contribute a test.

## Reproduce a study

Use the [installation guide](portability.md) and choose the [environment for your experiment](experiment-setup.md). The [run catalog](experiment-runs.md) links to individual protocols. Keep the source revision, dependencies and results together so another developer can reproduce the run.

[Recorded evidence](testing-evidence.md) · [Release compatibility](downloads.md) · [Glossary](glossary.md) · [Research standards](standards.md)
