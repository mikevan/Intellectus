# Semantic reconstruction and synthesis

Mission v3 and the preservation contract were copied byte-for-byte into Acquisition and pinned in the freeze manifest. Reconstruction used KeepSafe's qualified obligations. Synthesis used the common obligations plus the qualified KeepSafe policy and MVS live-addition reporting. Colibri independently chose both designs. The expression inputs supplied behavioral obligations and a generic interface. They excluded source, source structure, method inventory, traces, evaluator cases, and the other generated program. Reconstruction was independently evaluated before synthesis was submitted. The verifier used distinct, freshly constructed disposable workspace fixtures. The frozen requests, raw SSE, full visible responses and unedited generated programs are retained.

## Behavioral evaluation

| Experiment | Frozen interface result | Complete diagnostic using the generated request field | Observed limitations |
| --- | --- | --- | --- |
| KeepSafe reconstruction | 0 credited of 8. Stopped before behavioral checks. | 7/8 | Applying earlier text changed LF to CRLF. |
| Combined synthesis | 0 credited of 10. Stopped before behavioral checks. | 8/10 | Applying earlier text changed LF to CRLF and deleted the excluded live file. |

The frozen verifier used the JSON field op. Both programs used operation. The prompt named the operations but did not specify the discriminator field. This is an interface specification defect. The diagnostic changed the field spelling without editing either implementation. A separate diagnostic preserved the missing-file failure and continued to the remaining history check, which passed. The frozen scores remain intact.

Both programs recorded and exposed distinct identifiers, compared distinct and same records as expected, and suppressed the excluded path during comparison. The synthesis also reported a newly added live path without changing measured files or identities. That capability coexisted with historical comparison in the observed workflow. The full combination failed because its restoration deleted the path it was required to preserve. Both restored the hex bytes 636f707065720d0a where the contract required 636f707065720a. The exact-byte obligation fails even though the text is readable.

## Structural divergence and assumptions

| Implementation | Python files | Lines | Functions | Selected control constructs |
| --- | ---: | ---: | ---: | ---: |
| Original KeepSafe src | 5 | 1,634 | 77 | 207 |
| Original MVS src | 5 | 1,012 | 57 | 164 |
| Reconstruction | 1 | 253 | 11 | 30 |
| Synthesis | 1 | 290 | 13 | 46 |

Counts are descriptive AST measures across different feature scopes. Selected constructs are if, conditional expressions, for, while, try, match and boolean operators. They are not path counts or evidence of optimization. Reconstruction chose UUID references and JSON state with a second text copy of the content. Synthesis chose UUID-addressed snapshot directories with label files and inferred the newest record from filesystem enumeration order, which the frozen checks did not distinguish from chronological order. That assumption remains unsupported. Treating excluded paths as safe to remove during application contradicted the supplied synthesis obligation. Text-mode I/O also failed byte-exact preservation on the Windows host.

The experiment demonstrates independent expression from acquired obligations and partial behavioral preservation. It leaves qualified full reconstruction and synthesis unresolved. Untested paths include nontrivial filesystem fixtures, invalid inputs, concurrent edits and application errors. Neither program was qualified for production use or broad equivalence.

Both streams ended normally. Reconstruction used 2,387 tokens in 342.5 seconds. Synthesis used 3,028 tokens in 395.3 seconds. The existing 3 GiB cap was retained.

- [Frozen manifest](Freeze.json)
- [Acquisition](Acquisition/)
- [Reconstruction request, program, SSE and verification](Reconstruction/)
- [Synthesis request, program, SSE and verification](Synthesis/)

[Evidence-driven correction](Correction-05-Indented/Findings.md) is a separate follow-up condition. The original expression scores above remain frozen.
