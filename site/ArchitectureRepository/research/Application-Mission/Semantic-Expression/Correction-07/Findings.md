# Correction-07 | Evidence-driven implementation correction

Synthesis and reconstruction ran in that order. The local Colibri catalog reported Qwen3.6 with a 16,384-token context. The existing 3 GiB GPU cap was retained. Both streams completed normally. The evidence packets contained the corresponding prior generated program, unchanged semantic obligations, the explicit op interface, and independently observed failures. Original application source did not enter either request. Mission v3 and all frozen input digests were verified after execution.

| Condition | Direct verification | Change from starting program | Prompt / completion / total tokens | Elapsed |
| --- | --- | --- | --- | --- |
| Synthesis | 9/10 | Same failure, no observed regressions | 3,339 / 2,899 / 6,238 | 924.6 s |
| Reconstruction | 8/8 | Corrected the op interface and preserved all eight measured behaviors | 2,755 / 1,904 / 4,659 | 702.8 s |

The synthesis program still deleted the excluded live file while applying the earlier record. The returned explanation explicitly endorsed removing paths absent from a record. The established obligation requires leaving the matching path's live bytes untouched. All other checks passed, including exact restoration of the included file and both live-inspection checks. The model included prose before its single complete Python block. The exact block was extracted for execution and the full assembled text was retained. No executable lines were manually changed.

Reconstruction passed all eight original checks directly with op, without a field adapter. The prior program failed the first direct request but passed the separate field-adapted behavioral diagnostic. All eight behaviors remained intact. The generated source also changed invalid UTF-8 decoding from replacement to strict decoding with an existing skip handler. That behavior is outside the UTF-8 fixture scope and was not evaluated.

The synthesis finding concerns failure to implement an already established preservation obligation. Reconstruction demonstrates correction of the known interface failure. Claims are limited to the independent checks. No further correction was initiated.

The runner operated from C:/workspace-Intellectus and saved all artifacts here. Colibri served inference at localhost:8000. Its server process working directory was not used as an artifact location. The verifier executed generated source in disposable directories under C:/workspace-Intellectus/.git/cu1-research.

- Synthesis [exact request](Synthesis/Request.json), [raw SSE](Synthesis/Raw.sse), [full response](Synthesis/Response.json), [generated program](Synthesis/app.py), [verification](Synthesis/Verification.json)
- Reconstruction [exact request](Reconstruction/Request.json), [raw SSE](Reconstruction/Raw.sse), [full response](Reconstruction/Response.json), [generated program](Reconstruction/app.py), [verification](Reconstruction/Verification.json)
- [Frozen inputs](Freeze.json) and [serving configuration](Serving-Configuration.json)
