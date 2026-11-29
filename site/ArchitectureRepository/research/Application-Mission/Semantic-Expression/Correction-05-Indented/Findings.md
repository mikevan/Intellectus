# Evidence-driven implementation correction

The original reconstruction and synthesis qualification attempts remain blocked by the unspecified operation field. Their separate behavior diagnostics remain 7/8 and 8/10. Mission v3 and its preservation obligations are unchanged. The follow-up explicitly requires the top-level JSON string field op. The evaluator retained the original behavioral cases. Colibri received only its generated implementations, the qualified obligations, and independently observed counterexamples. No original application source was used. The operator did not edit either generated implementation.

| Condition | Reconstruction | Synthesis |
| --- | --- | --- |
| Initial full-source revision | Truncated at 4,096 total tokens | Truncated at 4,096 total tokens |
| Larger request token budget | Truncated at the same cutoff | Truncated at the same cutoff |
| Full-context exact edit array | Truncated. No edits applied. | Truncated. No edits applied. |
| Sliced source with line edits | Compiled. Explicit op request rejected before behavioral checks. | Edits rejected by syntax check. |
| Sliced source with line indentation preserved | Compiled. Explicit op request rejected. Separate operation diagnostic passed all 8 behavioral checks. | Model requested a line outside the supplied editable set. Edits were not applied. |

The larger-budget condition changed the requested maximum from 4,096 to 8,192. The reported cutoff stayed at 4,096 total tokens. This is an observed serving behavior, with its internal cause unresolved. The later conditions changed the response protocol to make corrections representable within that limit. The final condition mechanically selected generated-source excerpts based on the dispatcher and implicated operations. The applier added each original line's indentation. It performed no logical repair. Restricting the final edits to those excerpts helped bound the response and also limited the permitted editing surface. It did not constrain what an independently designed implementation must look like.

## Behavioral correction and regressions

The final reconstruction edits eliminated newline conversion in the tested LF fixture. The separate field-adapted diagnostic ran all eight original behavioral checks. Each of the seven previously passing checks still passed. Applying the earlier state now produced the required exact bytes. No regression or new behavioral restriction was observed within those tests. The source decodes file bytes with replacement on invalid UTF-8. The protocol covers UTF-8 text, so that behavior remains outside the measured contract. No performance or complexity optimization was attempted.

Reconstruction did not satisfy the clarified external interface. It still used operation and refused op. Synthesis never produced an admissible corrected program, so a full post-correction regression suite could not run. No behavioral claims are made for its rejected edits. Its expressed suggestion to store excluded files and later restore them would need an independent check against the unchanged requirement to preserve those files' current live bytes.

The original exact-byte and excluded-file expectations were established before expression. They are implementation obligations, not missing semantic knowledge. The original request-field failure came from an incomplete interface specification. Once the field was explicit, the remaining rejection was failure to implement a known interface. Truncation and invalid edits are expression and tooling failures. The reconstruction diagnosis demonstrates an evidence-driven correction of one behavior, with end-to-end qualification still unmet for both applications.

- [Original expression findings](../Findings.md)
- [Initial correction and freeze](../Correction-01/)
- [Larger-budget condition](../Correction-02-Budget/)
- [Full-context edit condition](../Correction-03-Edits/)
- [Sliced-edit condition](../Correction-04-Sliced/)
- [Final correction, raw SSE and verification](../Correction-05-Indented/)
