# Temporal semantic ontology review for S1-C

December 5, 2026. Design and implementation inspection, not empirical qualification. No production code, experiment input or historical evidence altered.

## Finding

Retain the existing semantic hierarchy (NSH1), observed temporal intervals (NST1/NST2) and executable primitive graphs (NSR2). Their separation is valuable. The principal gap is a schema-versioned, evidence-linked bridge between observed flow instances, semantic definitions, state mutations, temporal relationships and mathematical measurements. Existing native formats are complementary but not yet a unified temporal semantic model of interacting logical flows.

## Implementation findings

| Component | Current capability | Gap for logical-flow discovery |
|---|---|---|
| NSH1 (hierarchy.hpp, hierarchy.cpp) | Evidence, Primitive, Flow, Relationship, Capability, Mission; scoped qualification; source/target links | Relationships have a small fixed vocabulary and no typed temporal intervals, measurement units, or instance-level identity |
| NST1/NST2 (compile_temporal.py, temporal_inspect.cpp) | Unique activity/flow instance IDs, parent, resource, clock domain, sequence, start/end, thread, optional state references, scoped inspection | One process/run clock domain; cross-flow interval overlap is queryable but not causal; no stable semantic-definition bridge or resource-access modes |
| NSR2 (engine.hpp) | Bounded integer state transitions, decision and conditional edges | No general typed state, resource lifetime execution or enforced cross-flow constraints; logical epoch is not physical time |
| Understanding relation schema (src/schema/relations.ts) | Typed structural, execution, intent, lineage, history relations | Structural FLOWS_TO and FOLLOWS are not instance-level dynamic transport or causal evidence |
| S1-C capture (capture_s1c.py) | Raw Witness spans, per-operation file snapshots and graph summaries | Does not yet compile NST or NSH; summary omits native flow-instance identifiers, does not bind boundary snapshots to root IDs, aggregates nesting edges as counts, and captures no concurrent workload |

## Recommended extension: logical-flow evidence profile v0.1

Add an append-only experimental profile using native ontologies and a typed extension exchange; no binary format replacement before evidence warrants it.

1. Definition vs instance: stable observed candidate definition ID (subject revision, activity identity, scope), unique run/instance IDs, parent/root, explicit semantic hypotheses and qualification. Function invocation is not automatically a semantic flow.
2. Temporal observation: start/end, sequence, clock domain, thread/process, absolute wall provenance, uncertainty; derived before, meets, overlaps, contains, starts, finishes, equal and their inverses. Record the relation scope and whether computed or observed. Distinguish event order from causal dependency.
3. State and resource: typed resource identity and version, before/after state reference, changed fields, added/removed/modified values, read/write access only where observed, external input, outcome/error, and provenance. A boundary snapshot cannot recover unobserved intermediate mutations. Never infer conflict from shared labels alone.
4. Interactions: distinguish temporal, structural, shared-state, enabling, inhibition, dependency and causal hypothesis classes. Link actual instances and optionally aggregate definition-level claims with supporting and contradicting evidence; retain unknowns.
5. Numerical fields: store sample time/window, graph topology version, quantity identity, value, unit, aggregation, normalization, uncertainty and source IDs. Capture starts/completions/occupancy, interarrival times, duration and state-change counts. Later derive candidate transport, pressure, viscosity and vorticity only after defining units and operators. Branch counts are not automatically divergence; cycles are not automatically vorticity.
6. Provenance: raw trace digest and event ranges, source revision, recorder/transform version, run config, parent artifacts and valid/recorded time. Preserve original data and candidate model versions; never overwrite prior interpretations.

## Minimum before launch

- Compile each complete Witness trace to native NST and validate with the existing inspector; keep raw data regardless of validation outcome.
- Bind each external operation record to its native root flow instance; reference immutable state snapshots instead of embedding repeated full payload in NST symbols. Retain all bytes independently.
- Persist a fresh NSH evidence/flow-definition projection using observed facts and explicitly scoped hypotheses; no prior semantic ontology input and no automatic promotion of function names to semantic understanding.
- Record temporal relation evidence and state deltas as typed, versioned sidecars keyed to the same identities. Keep sparse interval/edge data and derive pairwise relations on demand to avoid quadratic storage.
- Incrementally persist records; retain exceptions, partial runs, and telemetry.
- Verify identity, timestamp/clock, state reference, relation and raw-to-native round-trip invariants on a small engineering fixture, separate from research evidence.

## Further iteration

Add concurrent isolated read-only workloads and controlled shared-resource experiments; instrument decisions and mutations where needed and measure observer overhead through matched uninstrumented runs. Then define numerical operators and compare predictions on separately withheld experiences against controls. Retain all alternative representations, residuals and failed fits. No claim that physical incompressibility or a particular Navier–Stokes solution applies is justified by the current ontology alone.
