# CU-3 findings

The [persistent model](../Models.json) composes state recording, application, and history retention into shared, implementation-independent relationships. The [qualified revision](Model-Revision.json) records what governs subsequent application for each profile. A target can be listed, pass admission checks, and still fail to apply. These are distinct observable obligations.

| Subject | Latest C bytes relative to A | Baseline predicted B | Observed B |
| --- | --- | --- | --- |
| KeepSafe | Same | Success | Success and B bytes |
| KeepSafe | Different | Success | Success and B bytes |
| MVS | Same | Success | Write failed with PermissionError |
| MVS | Different | Failure | Guard rejected the operation |

All four cases retained the same three identifiers in order. The deterministic baseline matched three of four end-to-end predictions. The matching-byte case exposed an omitted condition. MVS got past the default workspace guard despite the distinct A and C identifiers. The first restoration had left a read-only destination, and the second restoration could not overwrite it on the tested Windows host. Source inspection found that MVS marks stored objects read-only and restores using copy2, which copies metadata. A separate diagnostic repeated the failure after observing the read-only flag. Clearing only that flag in a fresh matched-byte fixture allowed the second restore and wrote B's bytes. Application source and the frozen verification record were preserved. The diagnostic isolates a destination writability dependency for this case.

## Colibri contribution

Colibri predicted both KeepSafe successes and the MVS dirty-workspace rejection. It named both identity and content as alternatives for the MVS matching-byte case and withheld a definite prediction. The contribution was three correct definite predictions, one unresolved, and no independently verified addition beyond the baseline. It did not separate workspace guard admission from actual write completion. Its suggestion that a failure in the matching-byte case would establish identifier sensitivity was insufficient. The stage and cause of failure mattered. The observed write error and single-attribute intervention established a relationship absent from both initial accounts.

This qualifies shared history retention and conditional recorded-state application in the tested workflows. Default consecutive restoration differs across the profiles. The Windows writability result does not establish behavior under other permissions, platforms, or destinations. One response cannot establish model repeatability.

Inference completed over SSE in 143.7 seconds with 1,976 total tokens. See the [freeze](Freeze.json), [response](Conceptual/Response.json), [raw SSE](Conceptual/Raw.sse), [verification](Verification.json), and the [read-only](ReadOnly.json) and [writable](Writable.json) diagnostic records. CU-2's original evidence and scoring were retained.
