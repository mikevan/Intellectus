# Native Semantic Reasoning (NSR) — engineering foundation

This C++17 prototype encodes an ontology as portable little-endian binary records, with an interned symbol table, primitive nodes, flow entry points, cross-flow references and evidence identifiers. It does not use an LLM or JSON during prediction.

The bounded interpreter supports integer-valued state fields, ordered decisions, literal, input-field and state-field operands, integer transforms and state updates, accepted/rejected outcomes, and logical epochs. It returns a new state on acceptance and preserves the preceding state on rejection. Missing values and unsupported operations fail explicitly. Cross-flow relation records are retained, not inferred or used to enforce causality yet. All eight candidate primitive types can be stored; iteration, resource lifetimes and external effects cannot yet execute. No independently acquired MVS graph has yet been qualified by this prototype; the synthetic and authored MVS controls are engineering qualification, not a successful NSR experiment.

Build and run from the monorepo root:

```bash
mkdir -p .intellectus-local/NSR/build
clang++ -std=c++17 -O2 -Wall -Wextra -Wpedantic \
  Understanding/research/native-semantic/engine.cpp \
  Understanding/research/native-semantic/test.cpp \
  -o .intellectus-local/NSR/build/native-semantic-test
.intellectus-local/NSR/build/native-semantic-test
```

The format is versioned NSR2 (the reader also accepts NSR1) and explicitly serializes fixed-width little-endian fields rather than dumping ABI-dependent C++ structs. It is an experimental format, not a frozen ontology contract. Next: define typed expressions and graph predicates, qualify binary preservation on independently acquired TFO knowledge, and add independent behavioral controls before extending reasoning. See [research programme](../../../site/ArchitectureRepository/research/Native-Semantic-Reasoning-Research-Plan.md).


## Native contract and qualification

`compile_graph.py` translates a narrow typed authoring/exchange graph into NSR2. JSON is not the canonical runtime representation. Node labels are symbolic assembly references and are resolved to numerical indices, so this is not an arbitrary JSON round-trip codec. Preserve the original exchange artifact when exact textual provenance is required. The native graph encodes primitive tags, operand kinds (literal, state or input), signed 64-bit operands, conditional edges, flow entries, relations and evidence symbols. It does not execute arbitrary source code. Invalid references and unknown exchange fields fail rather than being inferred or silently discarded.

`predict.cpp` is a test harness for loading the compiled graph once and issuing a sequence of bounded integer requests. Its line-based input and output are test instrumentation, not the native graph representation.

From the monorepo root:

```bash
mkdir -p .intellectus-local/NSR/build
clang++ -std=c++17 -O2 -Wall -Wextra -Wpedantic \
  Understanding/research/native-semantic/engine.cpp \
  Understanding/research/native-semantic/predict.cpp \
  -o .intellectus-local/NSR/build/nsr-predict
python3 -B Understanding/research/native-semantic/test_compiler.py
python3 -B Understanding/research/native-semantic/qualify.py \
  .intellectus-local/NSR/build/nsr-predict \
  ".intellectus-local/NSR/engineering-$(date +%Y%m%d-%H%M%S)"
```

The authored two-flow bounded inventory control is not the full Controlled Inventory application. Qualification compares each predicted outcome and state to an independently implemented ledger oracle, including a deliberately wrong graph negative control. It records exact graph bytes, fixture and engine hashes, cases, raw outputs and elapsed time in a new ignored directory.

The MVS revision-pair acquisition protocol uses only the source of one bounded comparison subflow (not the whole application) and the typed contract. It freezes the prompt and model setting; the oracle then runs the frozen MVS reference in a separate process. No oracle outcomes enter the acquisition request. The acquisition runner and qualifier are `acquire_mvs_pair.py` and `qualify_mvs_pair.py`. Formal evaluation remains pending until the model produces and freezes a graph. Authored reference controls and AI acquisitions are distinct.

This prototype neither discovers causal links nor supports arbitrary entities, strings, collections, physical timestamps, or resource lifetimes. An accepted operation advances the logical event sequence; rejection preserves the previous epoch. It is not yet a bidirectional bitemporal ontology.

## Hierarchical temporal semantic graph (NSH1)

The companion `hierarchy.hpp` / `hierarchy.cpp` implements six distinct levels (evidence, primitive, flow, relationship, capability, mission). Composition and relation endpoint links strictly ascend; evidence links retain explicit supporting or contradicting observations. Qualification is explicit and scoped. A verified assertion requires direct independently classified evidence with exactly matching scope, not a chain of inferred verification. Contradiction status also requires direct scoped counterevidence. Bidirectional traversals present the retained dependency graph without discarding contradicted or hypothesized claims.

Build the native reader and tests:

```bash
clang++ -std=c++17 -O2 -Wall -Wextra -Wpedantic \
  Understanding/research/native-semantic/hierarchy.cpp \
  Understanding/research/native-semantic/test_hierarchy.cpp \
  -o .intellectus-local/NSR/build/hierarchy-test
.intellectus-local/NSR/build/hierarchy-test
clang++ -std=c++17 -O2 -Wall -Wextra -Wpedantic \
  Understanding/research/native-semantic/hierarchy.cpp \
  Understanding/research/native-semantic/hierarchy_inspect.cpp \
  -o .intellectus-local/NSR/build/hierarchy-inspect
```

`compile_hierarchy.py` compiles a typed symbolic exchange to NSH1, with strict native validation before use. `run_mvs_hierarchy.py` reproduces the original source-only acquisition and compares direct, hierarchical, and evidence-constrained composition; `assemble_mvs_hierarchy.py` compiles the emitted capability membership into native graphs. Explicit relationship endpoints are represented as Unclassified when the acquisition does not establish a type; other opaque hypotheses are retained without guessing. Prose flow records are not promoted into primitive graphs, and the mission remains hypothesized. This is not a complete bitemporal inference engine.

## Opt-in Witness temporal execution graph (NST1)

The separate Python Witness hook records actual activity instances with start/end events, unique flow and activity IDs, parent context, resource labels and optional projected state. It is deliberately opt-in. The MVS harness has identical workload semantics with or without `--temporal`. It measures selected boundaries, not every internal operation. The native NST1 interval graph uses one monotonic clock domain and retains raw trace digest. Overlap is derived at query time; it does not imply causality or shared-resource conflict.

From the monorepo root, with the frozen MVS package available:

```bash
source .intellectus-local/environment.sh
clang++ -std=c++17 -O2 -Wall -Wextra -Wpedantic \
  Understanding/research/native-semantic/temporal_inspect.cpp \
  -o .intellectus-local/NSR/build/temporal-inspect
python -B Understanding/research/native-semantic/benchmark_temporal.py \
  .intellectus-local/TFO/TFO-1/mvs-Igk7jzEV/source/src \
  .intellectus-local/NSR/build/temporal-inspect \
  ".intellectus-local/NSR/mvs-temporal-benchmark-$(date +%Y%m%d-%H%M%S)" --pairs 20
```

Use `run_mvs_temporal.py PACKAGE OUTPUT` for an uninstrumented run or append `--temporal` to record. `compile_temporal.py` converts complete raw Witness events without inventing missing intervals. `temporal-inspect FILE.nst [CLAIMS.tsv]` validates interval identity and ordering, reports repeated activity overlap and optionally checks explicit flow/state/outcome/precedence claims. The native reader does not execute arbitrary application code; claim scope is the observed workload.

The D narrative condition in `run_mvs_temporal_mission.py` reuses the exact previously reproduced flow/capability acquisition and condition C prompt, adding a compact projection of independently native-verified temporal observations. It is a composition comparison, not a fresh source acquisition or proof of causal understanding.
