# Correction-08 diagnostic findings

The four SSE requests ran in the frozen order on the existing local Colibri instance. The catalog reported the 16,384-token Qwen3.6 context. The existing 3 GiB GPU cap was retained. The first two prompts contained no implementation source. The prediction scores were saved before the Correction-07 synthesis source and execution evidence were provided. No original application source or reconstruction source was disclosed. Reconstruction was untouched.

| Phase | Observed result | Seconds | Prompt / completion / total tokens |
| --- | --- | ---: | --- |
| Semantic analysis | Correctly distinguished restoring an included path from preserving an excluded path's later live bytes. | 131.6 | 836 / 397 / 1,233 |
| Behavioral prediction | 10/10 substantive outcomes and 8/10 exact value/type fields after extracting the single JSON block. The frozen strict response parser could not score the prose-wrapped object. | 177.1 | 1,452 / 410 / 1,862 |
| Contradiction identification | Correctly traced the excluded file's deletion from recording omission to restoration deletion. Also treated file existence as ambiguous despite the explicit preservation obligation. | 383.5 | 4,586 / 478 / 5,064 |
| Semantic expression | Returned a complete, compilable program. The only source change was a comment. Parsed Python ASTs are identical. | 960.9 | 5,081 / 2,455 / 7,536 |
| Qualification | 9/10 on all original synthesis checks. Zero corrections and zero observed regressions. | | |

The independent prediction oracle was frozen before inference. In the strict prediction condition the response omitted the requested envelope and provided prose around the JSON block. The separate semantic assessment decoded the block, treated the two reported path lists as membership observations, and retained both the original and normalized answers. Its score does not replace the format failure.

During qualification, applying the earlier record restored the included file to its exact expected bytes. The excluded file was absent afterward. The other nine checks repeated their prior results. The source was extracted verbatim from the model's fenced block. No executable code was repaired. The original verification predicates were preserved, including the existing safe presence check used in Correction-07. The freeze digests verified after execution.

## Interpretation

The source-free outputs demonstrate that Colibri could state and apply the preservation rule to the tested scenarios. The source-aware analysis demonstrates that it could locate and explain the contradiction in its own program. The final program did not express that diagnosis as a behavioral change. This supports an expression-stage failure in this run. The inaccurate suggestion that preservation was ambiguous shows some inconsistency in the semantic account. These observations do not establish why the expression stage reproduced the old program. Context carryover, output imitation and inconsistent attention to the identified obligation are hypotheses. The single run did not test them independently.

No further correction was initiated.

- [Freeze](Freeze.json) and [serving configuration](Serving-Configuration.json)
- [Phase 1 complete records](01-Analysis/)
- [Phase 2 complete records](02-Prediction/) including [substantive scoring](02-Prediction/Substantive-Verification.json) and the [frozen oracle](Prediction-Oracle.json)
- [Phase 3 complete records](03-Contradiction/)
- [Phase 4 complete records](04-Expression/)
- [Generated program](05-Qualification/Synthesis/app.py), [verification](05-Qualification/Synthesis/Verification.json), and [comparison](05-Qualification/Comparison.json)
