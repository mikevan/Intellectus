# A3 — Incremental semantic acquisition protocol

Purpose: compare specialist decomposition against A1 and A2 using the identical frozen reference subject. A3 is a new experimental condition; the intervention includes the staged assignments and cumulative context, not merely a prompt change. No claim of statistical significance from a single run.

## Separation of responsibilities
- Research coordinator: authors this scaffold and later evaluates frozen outputs independently.
- Codex: executes the prepared runner and reports operational progress only. No code or knowledge evaluation, prompt editing, manual repair, or control access.
- Colibri: performs all semantic acquisition, cross-flow reasoning, internal consistency review and consolidation.
- Control specification and tests: remain withheld from acquisition and from Codex. A1/A2 outputs and assessments are also withheld.

## Conditions
Same exact reference bytes, model, 16,384-token server context and existing 3 GiB GPU cap. Six sequential calls; each receives the source and unmodified structured artifacts from earlier successful stages. Each may correct or qualify an earlier claim with evidence while retaining provenance. Do not copy source into the final semantic dataset except short evidence citations. No application generation. No model changes or token-budget experiments in this condition. Requests ask for compact nonredundant claims; no arbitrary per-stage output ceiling below the server context. The server's real context capacity remains a technical bound. If a response truncates, fails serialization, or transport fails, retain evidence and stop; do not silently truncate prior knowledge, retry, or repair it.

| Stage | Responsibility |
|---|---|
| 01 | Identify flows, public interface, actual entry/exit paths and observable effects. |
| 02 | Acquire concept identities, state, attributes, allowable values and meaning. |
| 03 | Identify cross-flow dependencies, shared-state relationships and temporal ordering. |
| 04 | Derive and justify invariant candidates across all applicable transitions. |
| 05 | Challenge claims against source and other claims; identify gaps and contradictions; propose evidence-supported revisions. |
| 06 | Consolidate knowledge, retain provenance and unresolved issues, include complete observable contract. |

Every stage saves exact request, raw SSE, full response, extracted JSON when valid, usage, timing and status. The final artifact is stage 06's acquired knowledge. Per-stage extraction accepts a single fenced JSON object without changing its contents, while recording the format distinction. No semantic scoring is performed by the runner. Hashes link immutable inputs and outputs. Compare later against the original control rubric and evaluate intermediate retention separately.

## Execution — Codex only
Run `python -B run.py` from any directory, using the absolute path to this file. Output is created in `A3/Run-01`. If that directory already exists, do not rerun. Report progress every four minutes from the runner output or artifact metadata (file sizes and timestamps only). Stop at completion or concrete error, and report artifact paths without opening semantic content.
