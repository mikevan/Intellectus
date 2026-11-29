# A3 Run-01 independent assessment evidence

The index covers the five completed stages and the incomplete Consolidation stage. It points to the preserved records. No inference was run for this package.

## Stage records

Each request stores the exact system and user messages, their order, the complete input source and carried-forward records, the model alias, and inference settings. The supplied stage instructions are the system message in each request. The run freeze and protocol document how those instructions were constructed. There is no separate skill attachment in the saved request envelope.

| Stage | Exact prompts, evidence, settings | Raw inference stream | Complete saved visible response | Parsed output | Validation and telemetry | Provenance |
| --- | --- | --- | --- | --- | --- | --- |
| 01-Flow | [Request](../Run-01/01-Flow/Request.json) | [SSE](../Run-01/01-Flow/Raw.sse) | [Response](../Run-01/01-Flow/Response.json) | [JSON](../Run-01/01-Flow/Acquired-Knowledge.json) | [Operational record](../Run-01/01-Flow/Operational-Results.json) | [Input hashes](../Run-01/01-Flow/Input-Hashes.json) · [Artifact hashes](../Run-01/01-Flow/Artifact-Hashes.json) |
| 02-Concept | [Request](../Run-01/02-Concept/Request.json) | [SSE](../Run-01/02-Concept/Raw.sse) | [Response](../Run-01/02-Concept/Response.json) | [JSON](../Run-01/02-Concept/Acquired-Knowledge.json) | [Operational record](../Run-01/02-Concept/Operational-Results.json) | [Input hashes](../Run-01/02-Concept/Input-Hashes.json) · [Artifact hashes](../Run-01/02-Concept/Artifact-Hashes.json) |
| 03-Relation | [Request](../Run-01/03-Relation/Request.json) | [SSE](../Run-01/03-Relation/Raw.sse) | [Response](../Run-01/03-Relation/Response.json) | [JSON](../Run-01/03-Relation/Acquired-Knowledge.json) | [Operational record](../Run-01/03-Relation/Operational-Results.json) | [Input hashes](../Run-01/03-Relation/Input-Hashes.json) · [Artifact hashes](../Run-01/03-Relation/Artifact-Hashes.json) |
| 04-Invariant | [Request](../Run-01/04-Invariant/Request.json) | [SSE](../Run-01/04-Invariant/Raw.sse) | [Response](../Run-01/04-Invariant/Response.json) | [JSON](../Run-01/04-Invariant/Acquired-Knowledge.json) | [Operational record](../Run-01/04-Invariant/Operational-Results.json) | [Input hashes](../Run-01/04-Invariant/Input-Hashes.json) · [Artifact hashes](../Run-01/04-Invariant/Artifact-Hashes.json) |
| 05-Verification | [Request](../Run-01/05-Verification/Request.json) | [SSE](../Run-01/05-Verification/Raw.sse) | [Response](../Run-01/05-Verification/Response.json) | [JSON](../Run-01/05-Verification/Acquired-Knowledge.json) | [Operational record](../Run-01/05-Verification/Operational-Results.json) | [Input hashes](../Run-01/05-Verification/Input-Hashes.json) · [Artifact hashes](../Run-01/05-Verification/Artifact-Hashes.json) |
| 06-Consolidation | [Request](../Run-01/06-Consolidation/Request.json) | [SSE](../Run-01/06-Consolidation/Raw.sse) | [Response](../Run-01/06-Consolidation/Response.json) | Unavailable after token cutoff | [Operational record](../Run-01/06-Consolidation/Operational-Results.json) | [Input hashes](../Run-01/06-Consolidation/Input-Hashes.json) · [Artifact hashes](../Run-01/06-Consolidation/Artifact-Hashes.json) |

Stage validation is the scaffold's transport and serialization record. The Verification specialist's response is preserved as research evidence for independent assessment. It has not been independently adjudicated here.

## Subject and independent reference material

- [Reference application presented to Intellectus](../../Reference/app.py)
- [Frozen reference specification](../../Control/Specification.md)
- [Executable evaluation criteria](../../Control/qualify.py) and [recorded reference qualification](../../Control/Qualification.json)
- [Reference freeze and hashes](../../Freeze.json)

## Comparison experiments

| Experiment | Request | Raw stream | Complete saved response | Other records |
| --- | --- | --- | --- | --- |
| A1 source only | [Request](../../A1-Source-Only/Request.json) | [SSE](../../A1-Source-Only/Raw.sse) | [Response with telemetry](../../A1-Source-Only/Response.json) | [Freeze](../../A1-Source-Only/Freeze.json) · [Serving record](../../A1-Source-Only/Serving-Configuration.json) · [Independent assessment](../../Control/A1-Assessment.md) |
| A2 systematic source acquisition | [Request](../../A2/Request.json) | [SSE](../../A2/Raw.sse) | [Response](../../A2/Response.json) | [Parsed JSON](../../A2/Acquired-Knowledge.json) · [Telemetry](../../A2/Operational-Results.json) · [Freeze](../../A2/Freeze.json) · [Hashes](../../A2/Artifact-Hashes.json) · [Serving record](../../A2/Serving-Configuration.json) · [Independent assessment](../../Control/A2-Assessment.md) |

A1 has a complete saved response and raw stream. A separate parsed-output file and standalone operational report were not present in the A1 directory.

## Scaffold and context capacity

- [A3 scaffold](../run.py) and [protocol](../Protocol.md)
- [Run freeze](../Run-01/Freeze.json) and [artifact hashes](../Run-01/Artifact-Hashes.json)
- [Run operational results](../Run-01/Operational-Results.json)
- [Saved serving configuration and model catalog](../Run-01/Serving-Configuration.json)

The saved model catalog reports the 16,384-token context capacity and the per-stage requests record the requested limit. A separate Colibri launch command or server startup configuration is not part of the preserved A3 evidence. The GPU cap is recorded as retained and was not independently measured by the runner.

## Deterministic measurements and completeness

- [Measurements table](Measurements.md)
- [Machine-readable context composition, lineage, and hash checks](Measurements.json)
- [Reproducible measurement script](measure.py)

The measurements identify each embedded predecessor and distinguish original file bytes from reserialized JSON values. All embedded predecessor values match their saved artifacts. Duplicate counts compare JSON records under the documented exact equality rule. These counts do not establish semantic redundancy.

Consolidation returned a partial stream at the 16,384-token total and produced no parsed knowledge artifact. Its complete recorded stream and partial assembled response are indexed above. No partial output was repaired. No semantic assessment was performed and no recovery run was initiated.
