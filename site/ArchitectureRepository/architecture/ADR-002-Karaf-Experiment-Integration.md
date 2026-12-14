# ADR 002 — Test the Karaf runtime against the public behavioral and causal experiments

**Accepted for implementation against dce14e1 (PR #8).** This record describes the design. The runtime page tracks measured results.

## Decision

Run every experiment that exercises an existing contract through the registered service. Keep a separate executable reference and compare full outputs. Add one native Java causal provider for the missing graph operations. Delay general scheduling until the resource engine has an agreed contract. Keep answer keys and scoring outside Karaf.

A library branch sees no dispatch notice. The courier might still be carrying the mobile parcel. If the branch promises that slot to another group, those readers could lose access. The first acceptance test for the new provider is whether it distinguishes suppressing a notice from stopping dispatch.

## What runs today

The Java API is `IntellectusRuntime/java/api/com/intellectus/api/SemanticService.java`. Its invoke method exchanges JSON strings. In the semantic package, Activator selects a provider by engine and contract. Engines dispatches to decision, temporal, composition and council. Composition resolves temporal on each request. Temporal checks the history and returns the final states. Composition checks that result and returns ordered events, dependencies, unmet goals and hashes.

The current `IntellectusRuntime/test/karaf.py` constructs the semantic cases from the 1.1, 1.4, 2.1 and 2.2 evidence. Its recorded 75 requests establish that baseline. The 2.3 through 3.4 replays under `Understanding/validation` exercise research code. Their passing results cannot establish Java or OSGi parity.

## First change — extend the tests before the providers

| Evidence | Input to the registered service | Check outside the runtime |
|---|---|---|
| 2.3 and 2.4 | For each of 24 plans send schema, packet, contract and modules to composition. Recover the packet from the pinned 2.3 archive and check its digest against the schema. | Compare the complete ordered events, dependency links, final states, unmet goals and digests with 2.3. Compare the common event, final and unmet fields with the separately recorded 2.4 predictions. Report all three variants separately. |
| 3.3 | Send each of the 24 recorded histories, the unmodified temporal schema and the matching packet to temporal. | Require the expected final states. Mutate a retry, a deadline outcome and a courier interval separately. Require the appropriate rejection for each invalid trace. |
| 3.1 and 3.2 | There is no causal engine today. Keep their original replays running until the provider exists. | Report provider parity as untested. Preserve every model choice and the reason for any disagreement. |
| 3.4 | Supply no private reference material to the service. | Run integrity checks outside the container. The public controls cannot establish independent authorship or blind performance. |

The 24 composition plans are shared by 2.3 and 2.4. Count them once. Temporal replay checks a proposed schedule. It cannot demonstrate that the runtime selected the fallback, scheduled the courier or produced the resource ledger. Report those separately.

Use the identical request corpus for direct Java calls and a clean Karaf installation. Preserve the original 75 cases and the existing adapter and storage probes. Compare parsed results by field, retaining event order, identifiers and exceptions. Preserve raw bytes separately for the existing restart comparisons. Do not regenerate expected outcomes from the provider under test.

## Proposed provider contract

Register `engine=causal` with `contract=1` using the existing SemanticService interface. Keep the four existing engines and their payloads compatible. Supply a separate feature named `intellectus-causal` and include it in the aggregate runtime. Use Java in the container. Python remains the external replay reference.

| Operation | Request data | Result data |
|---|---|---|
| evaluate | Operation, original synthetic packet, causal/1 graph and typed node interventions | Packet and graph digests, active edges, values with node IDs and units, observation values and applied interventions |
| explore | Operation, same packet and graph, uncertainty/1 evidence, finite ranges, conditions and case inputs | One row per permitted setting with active dependencies and complete values, unresolved questions and possible values per output |

Use the existing strict JSON parser and reject unexpected fields, duplicates, unknown versions and invalid types. Validate packet identity, source references, edge directions, units, cycles and capacity before reporting a result. A change fixes the target value for that evaluation only. Recompute downstream effects and preserve the original graph. Observations cannot drive a physical change without an explicit decision rule. A clock time and an elapsed duration have different units.

In explore, distinguish a missing field from an explicit unknown. Preserve joint rows so consumers cannot combine incompatible outcomes. Check the combination count before expansion and reject a request over the fixture limit of 10,000 with an explicit reason. Do not assign probabilities from enumeration counts. Start with the bounded public library rules. Heterogeneous graphs, learned causes and forecasts need further evidence.

### What to keep separate

- Understanding retains evidence and provenance. Use stable party, operation and source IDs across records. A module name is a label. The current experiments do not establish that Intellectus can infer an unknown binding from arbitrary source code.
- Reuse Composition and Temporal for history checks. A correct terminal state alone cannot detect every omitted event. The external comparison must detect a missing failed attempt even if the submitted history is internally valid.
- Keep the one-day routing fixture outside the runtime. For 4.1, propose a planner that emits candidate calls and a ledger, then submits the calls through composition and temporal. The planner owns scheduling. Temporal owns the validity of the resulting history.
- Preserve arrival, deadline result, lateness, recovery time, reason and resource use for each party. Keep a nonarrival distinct from a late arrival. The 3.3 repair trip arrives five hours late. It never retroactively meets the deadline.
- Decision validates a specific packet and its revision. Do not insert forecasts or private outcomes into that contract. Council and KnowledgeStore need no change for this proposal. Keep the scorer, independent references and original commitments outside the provider and its store.

## Implementation and test sequence

1. Extend `IntellectusRuntime/test/karaf.py`, `Direct.java` and `package_replay.py` with the first two rows above. Add an explicit case-to-source index. Capture the unmodified core results first. Investigate discrepancies before changing a contract.
2. Implement graph validation and evaluation as Java classes in the semantic package. Wire Engines, Activator and `Build-KarafBundles.ps1`. Update `RegistryChecks.java` and the engine inventory assertions. Include the 17 cases and 12 controls from 3.1. Test both service absence and restart. Other engines must continue to work while causal is stopped.
3. Add bounded exploration over the same evaluator. Compare the 11 cases, 42 evaluations and 18 controls from 3.2. Match rows by complete setting. Reject source substitutions, missing alternatives, unsupported conditions and invalid ranges. Keep the single evaluator responsible for the seven relationship types.
4. Measure the changed production scope with the existing attribution and standards tools. Require at least 99% line coverage and 90% test density before rounding. Retain the development complexity limit and report exclusions. Run the original public replays and the new direct and registered service comparisons from a clean extraction.
5. Save a new versioned archive with source revision, environment, feature definitions, inputs, expected and actual records, discrepancies, per-test traces, lifecycle logs, checksums and offline instructions. Preserve earlier archives. Publish separate counts for direct tests, live registry tests and external research checks.

## Acceptance examples

| Input change | Evidence required |
|---|---|
| F-renamed versus G-renamed | A failed attempt stays in both histories. A retry finishing at minute 720 serves mobile readers. At 721 the mobile goal stays open. |
| Suppress notice versus stop dispatch | Both have a false notice. Under the 3.1 rule the remaining slot counts are zero and one respectively. |
| Stop dispatch with the hold rule unknown | Two settings survive. Holding at release leaves zero slots. Holding at dispatch leaves one. |
| Fallback versus repair in the 241-minute case | Fallback delivers at 720 and 961. Repair delivers at 1020 and 931. Both meet one deadline, for different groups. |
| Stop temporal, then restore it | Composition rejects the unavailable dependency and returns the original result after restoration. |
| Substitute a public answer for a withheld family | The external intake rejects it. This is an evidence integrity check only. |

Independent replication of 2.4 and independently authored withheld outcomes for 3.4 remain open. This proposal changes neither milestone acceptance nor the frozen allocation.
