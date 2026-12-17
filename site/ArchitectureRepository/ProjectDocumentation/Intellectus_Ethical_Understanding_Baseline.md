# WBS 1.1 — Baseline Repository and Capability Audit

**Tested snapshot** · Intellectus `eeadacf2b31d2b2f92c5b1a16a06781469f420b3`. The replay script and this report accompany the snapshot. All 241 selected checks passed.

The strongest demonstrated result is that the system can reject a wrong explanation of a small program, show the input that disproves it and preserve the rejected claim through revision. A reviewer can inspect that evidence. There is no corresponding demonstration that the system can identify who loses access to a service after a routing change, assess the harm or offer a feasible alternative. No ethical accuracy or real-world safety estimate follows from these tests.

## How the correction can be checked {#proof}

The [recorded replay](ArchitectureRepository/evidence/wbs-1.1/revision.json) contains the three observations, both claims, the checker’s decisions and all 25 comparisons. The replay uses a scripted specialist and two actual programs. The Python program adds 3 repeatedly. The TypeScript program multiplies by 3 directly.

1. **Disprove the seeded rule.** At x = 0 and y = −2, the supplied rule gives 11 + 0 − 10 = 1. Both programs return 11. The checker records `contradicted`.
2. **Derive a candidate.** Starting at (0, −2) with output 11, increasing x by one gives 14, a change of +3. Increasing y alone by one gives 9, a change of −2. Assuming a linear rule with a constant term, moving y from −2 to 0 gives 11 − 4 = 7. The candidate is `7 + 3x − 2y`.
3. **Check a different input.** At (4, 2) the candidate gives 7 + 12 − 4 = 15. Both programs return 15. The checker records `verified-in-scope` across integers x from 0 to 4 and y from −2 to 2.
4. **Check the history.** Compare `initial.claimDigest` with `revised.original.revisionOf` in the JSON. They match. The original prediction survives alongside the correction.

The three observations identify a candidate within the chosen family of rules. Agreement over this finite grid cannot establish behavior outside it. The replay supplies the computed candidate after the checker finds a contradiction. No live model generated it.

## Evidence and scope {#inventory}

The audit covers source, tests and research artifacts in Understanding and IntellectusRuntime, Witness governance and recording code, and a repository search for the planned capabilities. Application examples, framework fixtures, vendored dependencies, planning text and historical live runs do not count as demonstrations. The audit covers this checkout only. External projects in `snapshot-sources.json`, live Colibri models, Java services and native C++ execution were outside the replay.

**Implemented** means the stated narrow behavior was exercised. **Partial** means a related component exists and an essential part of the WBS requirement is missing or unverified. **Proposed** means no qualifying implementation was found in this snapshot. Paths below are relative to the repository root, with U standing for `Understanding` and K for `Understanding/research/knowledge`.

The table preserves the identifiers used in the original audit. For current assignments, see the [WBS numbering changes](Intellectus_Ethical_Understanding_WBS.md#sequence).

| WBS | Finding | Evidence and boundary |
|---|---|---|
| 2.1–2.2 | Implemented call-flow derivation, partial temporal composition | `U/test/e3/composition.test.ts` checks two-boundary paths, distinct calls and receivers, ambiguity and path retraction. `IntellectusRuntime/test/bridge.test.mjs` checks encoder preservation for Python and TypeScript. Structural output remains partial. There is no demonstrated end-to-end preservation of concurrent resource obligations and exceptions. |
| 2.3–2.4 | Partial behavioral evaluation | `K/observation.test.mjs` derives 7 + 3x − 2y from three observations and checks the mapping across 25 integer pairs in two languages. This uses execution observations. A blinded ontology-only reconstruction of disguised modules remains proposed. |
| 3.1–3.4 | Implemented evidence checks, partial dependency model | `K/knowledge.test.mjs` checks journal replay, provenance and dependent invalidation. `U/research/native-semantic/engine.hpp` stores relations and `test_compiler.py` rejects broken references. Typed interventions with delays, uncertainty ranges, dependent service recovery and independently withheld outcomes remain proposed. |
| 4.1–4.4 | Partial simulation | `U/research/weekend-spikes/flow_experience.py` records before/after state for 36 scheduled receive, assemble and ship events. Tests check order, blocking, capacity, conservation and repeatability. No matched action, alternative and inaction runs with affected-party outcomes or calibrated predictions were established. |
| 5.1–5.4 | Proposed transport research | The facility conserves inventory. It supplies no fitted transport model, approximation comparison or adoption decision. |
| 6.1–6.4 | Proposed reactive actors | The facility changes shipping quantities on a fixed tick schedule. No actor observation policies or held-out passive versus reactive benchmark were found. |
| 7.1–7.4 | Proposed ethical representation | `Witness/src/governance/validators.ts` covers software change constraints. It supplies no demonstrated welfare, consent, distributive burden, authority conflict or dissent review for affected people. |
| 8.1–8.5 | Implemented bounded reconciliation and revision, partial deliberation | `K/committee.test.mjs`, `reconciliation.test.mjs` and `revision.test.mjs` check role isolation, rejection of false majorities, counterexamples, retained contradictions and unresolved results. The wrong formula predicts 1 at (0, −2) where the observed value is 11. Feasible plan search, independent policy checking and integrated ethical revision remain proposed. |
| 9.1–9.4 | Partial model integration | `K/specialist-ports.test.mjs` exercises real structural encoding and mocked model transport. Typed response tests cover malformed proposals. No controlled ethical training corpus, simulator tool benchmark, tuning result or transfer score was verified. |
| 10.1–10.4 | Proposed execution assurance | The bridge encodes source and `Witness/hooks/witness_temporal.py` records spans. Neither establishes shadow evaluation of candidate decisions, approval bound to plan and state, expiry or revocation. |
| 11.1–11.4 | Partial evaluation infrastructure | `K/committee.test.mjs` disables individual roles and tests oracle isolation. Those controls do not establish blind ethical cases, same-model ablations, confidence limits or independent release review. |

## Completion evidence {#completion}

| Check | Result |
|---|---|
| Capability inventory | The [inventory](#inventory) identifies which behaviors ran, which have partial support and which remain untested. Call paths can be traced and retracted. Effects on people remain unverified. |
| Reproducible baseline | All 241 checks across six suites passed after restoring the locked dependencies. The [replay instructions](#replay) include the original packaging failure and the corrected archive. |
| Correction history | At (0, −2), both programs returned 11 against a prediction of 1. The [recorded trace](ArchitectureRepository/evidence/wbs-1.1/revision.json) links the corrected rule to the rejected claim. |

## Karaf integration

The [service comparison](runtime.md#coverage) reuses the public inputs from this experiment. The [runtime replay](runtime.md#replay) checks the same Java classes directly and through Karaf. The original experiment below preserves its own independent evidence.

## Run on another machine {#replay}

Download the [WBS 1.1 v1 test archive](ArchitectureRepository/evidence/wbs-1.1/wbs-1.1-v1.zip). Before extraction, compare its SHA-256 with the value below using Get-FileHash on Windows or shasum -a 256 on macOS. Extract into a new short path. Open a terminal there with Python 3.14.2 available as python. No repository checkout or model credentials are required.

```
9b767b5f4c5534ec5bfbb667a98567e7fbec363224548d37f1f9753c42a8de98
```

Install Node 22.23.2 and npm 10.9.8. Put both node and python on PATH. Run these commands in the extracted folder. The locked dependencies require registry access or a populated npm cache. In Windows PowerShell use npm.cmd for npm.

```
cd Understanding
npm ci --ignore-scripts --no-audit --no-fund
cd ..
```

Run the verifier with assertions enabled.

```
python verify.py
```

Expect `PASS WBS 1.1` and exit code zero. The verifier checks manifest.json and writes to a new run directory. Compare its actual.json with expected.json and recorded/actual.json. Keep the archive, environment details, standard error and new output together if results differ. A checksum failure means the files need examination before running the tests.

The archive contains the tracked build, TypeScript source, frozen controls, corpora, fixtures, dependency lockfile, bridge, six test suites and trace generator. Compare all 241 named results in the TAP and unittest logs, then inspect the original claim, revision and 25 comparisons in actual.json. Timings can vary. To run just the trace after installation, use `node Understanding/scripts/trace_1_1.mjs`.

The first packaging attempt omitted two call-site fixtures and [failed during the core suite](ArchitectureRepository/evidence/wbs-1.1/packaging-attempt-1.tap). The log omits local absolute paths. Version 1 includes both controls and passed from a fresh extraction on Windows x64.

The recorded install used the additional `--offline` flag with a populated npm cache. Before installation two structural tests failed because web-tree-sitter was missing. The locked install resolved both. A source rebuild via `npm.cmd test` passed all 181 core tests and produced no Git content diff. The replay type-checks without emitting files and runs the tracked build. Rebuild first when evaluating changed TypeScript.

| Suite | Passed / run |
|---|---:|
| Understanding core | 181 / 181 |
| Knowledge and deliberation | 42 / 42 |
| Runtime bridge | 4 / 4 |
| Application council | 2 / 2 |
| Facility | 5 / 5 |
| Native graph compiler (Python) | 7 / 7 |
| **Total** | **241 / 241** |

The replay exits unsuccessfully on a failed suite or changed pass count. Counts measure regression coverage only. The tests share fixtures and cannot be treated as independent predictions.
