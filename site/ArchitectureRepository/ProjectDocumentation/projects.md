# Software components

Intellectus combines program analysis, execution records and independent checks. Each component has a different role in establishing what a program does.

## Translation and representation

| Component | Responsibility | Inspect |
|---|---|---|
| [Understanding](understanding.html) | Store evidence, concepts and executable representations | [Recorded decision tree](ArchitectureRepository/experiments/RT-1/run-01/semantic-1.json) |
| [Linguistic adapters](linguistic.html) | Encode supported Python and TypeScript functions | [Translation example](rt-1.md) |
| [Intellectus Runtime](runtime.html) | Coordinate language providers and manage services | [Runtime architecture](architecture.md) |
| [Complexity](complexity.html) | Measure structural changes in functions | [Paired trials](analytics.md#translation) |

## Observation and development tools

| Component | Responsibility | Where to start |
|---|---|---|
| [Witness](witness.html) | Record which code executes during a test | [Observation and verification](architecture.md) |
| [DeepTest](deeptest.html) | Identify gaps in test coverage | [Behavioral checks](user-guide.md) |
| [UntangleIt](untangleit.html) | Review changes to complex functions | [Comparing implementations](equivalence.md) |
| [KeepSafe](keepsafe.html) | Monitor code changes and restore saved work | [Restore workflows](workflows.md) |
| [MADTPackage](madt.html) | Distribute the companion VS Code extensions | [Package source](https://github.com/mikevan/Intellectus/tree/main/MADTPackage) |

## Model inference

[Colibri](colibri-setup.md) runs local inference for selected experiments. The deterministic [comparison pilot](equivalence.md) runs without a model server. See the [specialist model plan](models.md) for the proposed training and evaluation procedure.

## Test applications

[HelloWorlds](https://github.com/mikevan/Intellectus/tree/main/test/HelloWorlds) contains small example applications. [JS Framework UAT](https://github.com/mikevan/Intellectus/tree/main/test/JS_Framework_UAT) contains framework-specific test subjects. Refer to the [experiment catalog](experiment-runs.md) for the exact subject and setup used in a study.
