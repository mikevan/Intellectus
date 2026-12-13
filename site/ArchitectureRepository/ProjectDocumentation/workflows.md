# Predicting workflow outcomes

Two programs can restore a saved file under ordinary conditions and respond differently when the workspace contains an unsaved change. The CU-1 study tested whether Intellectus could predict that difference in KeepSafe and MVS.

## Omit one operation

The investigators recorded a file, changed the workspace and tried to restore an earlier version. They ran the complete workflow and then repeated it without the second recording step.

| Workflow | KeepSafe | MVS |
|---|---|---|
| Complete sequence | Restored the earlier contents | Restored the earlier contents |
| Omit the second recording | Restored the recorded file and left the extra file in place | Refused restoration and left both files in place |

The omission revealed a dependency. In MVS, pending changes affected whether the restore could proceed. A model that only records what the restore operation does on a clean workspace misses that condition.

## Check the predictions

The deterministic analysis met the prediction criterion for both applications. All 18 held-out workflows passed the independent checks. Colibri met the first criterion for KeepSafe. Neither application yielded an additional verified relationship from Colibri beyond the deterministic analysis.

[Review the CU-1 findings](ArchitectureRepository/research/Compositional-Understanding/CU-1-Run-01/Findings.md) · [Inspect the scores](ArchitectureRepository/research/Compositional-Understanding/CU-1-Run-01/Scores.json)

## When a prediction fails

In CU-3, the baseline predicted three of four outcomes correctly. In the fourth case, MVS accepted the restore request but could not write the file. The preceding restore had left the destination read-only on the Windows test machine.

In a fresh comparison, clearing only the read-only flag allowed the write. The model needed to distinguish permission to begin the operation from successful completion. That distinction matters to anyone replacing a restore service or designing a regression test.

[Read the CU-3 diagnostic](ArchitectureRepository/research/Compositional-Understanding/CU-3/Run-01/Findings.md) · [Inspect the model revision](ArchitectureRepository/research/Compositional-Understanding/CU-3/Run-01/Model-Revision.json) · [Compare experimental results](analytics.md)
