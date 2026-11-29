# CU-2 initial findings

The deterministic arm matched all four frozen predictions on each subject. Both applications retained the same two history identifiers in order. KeepSafe successfully selected the second state after selecting the first and recovered the second note and extra file. MVS refused the second selection with a pending-workspace-changes error. The first note remained and the extra file stayed absent. The visible history alone does not establish whether another state is reachable under default behavior.

The local endpoint refused connections during readiness checks. No inference was sent and Colibri's capability discovery, predictive accuracy and explanatory contribution remain unmeasured. Use the existing launcher configured with the 3 GiB GPU cap. The frozen requests and deterministic evidence are under Run-01. The CU-1 resource contention note is recorded separately with its original telemetry retained.

## Completed SSE comparison

After Michael verified that Colibri was online with the existing 3 GiB cap, both frozen requests ran to completion with stop and an SSE DONE event. The earlier endpoint failure preceded inference. Raw streams and assembled responses are preserved for [KeepSafe](KeepSafe/) and [MVS](MVS/).

| Subject and arm | Second selection | Final note | Extra file | IDs retained | Correct |
| --- | --- | --- | --- | --- | --- |
| KeepSafe observed and deterministic | Success | Second | Present | Two | 4/4 |
| KeepSafe Colibri | Success | Second | Present | Two | 4/4 |
| MVS observed and deterministic | Failure | First | Absent | Two | 4/4 |
| MVS Colibri | Success | Second | Present | Two | 1/4 |

**KeepSafe.** Colibri combined restoration and retained history into a candidate capability it named Non-Destructive History Navigation. Its derivation predicted the tested round trip, including the reappearance of the extra file. The baseline already predicted all four obligations. The claim that users can switch freely after any number of selections is unsupported at that breadth. Its proposed falsifier tested identifier retention alone, even though listed identifiers can remain while a selection fails. The answer also misstated R4's never-recorded-file observation.

**MVS.** Colibri proposed bidirectional navigation with a safety check and distinguished restoration from history retention. It then misread the dirty-workspace guard as a target-versus-current comparison that rejects redundant restores. The supplied R4 stated that the check concerns differences from the latest recorded state, and the omitted-recording observation involved changed live files. The frozen execution contradicted the predicted success and file outcomes. The retained-history prediction matched. The same failure exemplifies the response's own proposed falsifier.

**Capability and incremental value.** Colibri produced a supported, scoped synthesis for the tested KeepSafe sequence and an incorrect navigation hypothesis for MVS. Its KeepSafe framing makes the distinction between live state and retained history readable, but the baseline already separated those and predicted the round trip. No distinct explanatory boundary or incremental prediction was verified. Transfer was not tested. The strongest result is that retaining addressable history and being able to restore a listed state under default conditions are distinct properties. The independent workflow checks establish that boundary.

| Subject | Inference seconds | Prompt tokens | Completion tokens | Total tokens |
| --- | ---: | ---: | ---: | ---: |
| KeepSafe | 257.6 | 807 | 1,408 | 2,215 |
| MVS | 327.1 | 820 | 2,219 | 3,039 |

Total inference took 584.7 seconds and used 5,254 tokens. Latency is descriptive telemetry. One response per subject leaves repeatability unresolved.
