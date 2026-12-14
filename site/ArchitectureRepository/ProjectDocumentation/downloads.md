# Downloads and release compatibility

For a first run, use the [local comparison](get-started.md). The Python and TypeScript pilot needs no model weights. The [translation experiment](rt-1.md) also requires built modules. For language-model experiments, follow the [Colibri setup guide](colibri-setup.md).

## Source and compatibility
Use the [source checkout](https://github.com/mikevan/Intellectus) and record your revision when reproducing an experiment. This table lists the configurations used in specific studies.

| Item | Historical experiment configuration | Supported release status |
|---|---|---|
| Karaf | 4.4.13 tested in the [Windows replay](runtime.md#replay) | Release qualification pending |
| Java | JDK 17.0.20.1 tested with Karaf | Release qualification pending |
| Python and TypeScript | Restricted round-trip adapters | Version and construct matrix to qualify |
| Colibri | Interface inventoried | Serving compatibility to qualify |

## Reproduction
[Check the setup instructions](portability.md) and follow the version requirements for your [selected experiment](experiment-runs.md).
