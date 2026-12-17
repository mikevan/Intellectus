# Set up the Intellectus experiment environment

[Start the local console with automatic offline mode](get-started.md).

Start with the [fresh-machine installation and portability guide](portability.md) for the Windows bootstrap, Linux and macOS commands, and portable archive replay.

Install the shared tools once, then follow the run instructions for the experiment you want to reproduce.

- [Windows 10/11 environment setup](experiment-setup-windows.md)
- [macOS and Linux environment setup](experiment-setup-mac-linux.md)
- [Experiment run instructions](experiment-runs.md)

| Experiment | Components |
| --- | --- |
| [Current runtime replay](runtime.md#replay) | Windows, PowerShell 7, JDK 17, Karaf 4.4.13 ZIP, Python 3.14, Node 22.23.2, npm and the pinned Gson and JaCoCo dependencies |
| RT-1 | Python, Node.js, npm, Understanding, Complexity |
| RT-2 through RT-4 | RT-1 tools for verification. Fresh OSGi lifecycle replay also requires JDK 17, Karaf 4.4.13, and the original experiment bundles and configuration. |
| P1/P2 | Python and Node.js |
| Phase I live trials | Python, Node.js, Understanding, and Colibri |
| P3 and P4 | Python for preflight. Colibri for live requests. |
| NSR-1–8 | Planned: MacBook Pro, C++17, independent evidence; Colibri where required. [Native Semantic Reasoning research programme](ArchitectureRepository/research/Native-Semantic-Reasoning-Research-Plan.md) |
| TFO-1–7 | TFO-1 is under investigation. Later studies are planned. Use optimized MacBook Pro, Colibri streaming inference where required, independent Controlled Inventory oracle; see [Temporal Flow Ontology research programme](ArchitectureRepository/research/Temporal-Flow-Ontology-Research-Plan.md). |
| RT-5 | Draft. See its protocol for prerequisites and approval gates. |
