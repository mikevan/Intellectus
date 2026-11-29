# Native Semantic Reasoning (NSR) — engineering foundation

This C++17 prototype encodes an ontology as portable little-endian binary records, with an interned symbol table, primitive nodes, flow entry points, cross-flow references and evidence identifiers. It does not use an LLM or JSON during prediction.

The bounded interpreter supports integer-valued state fields, ordered decisions, fixed-value transforms and state updates, accepted/rejected outcomes, and logical epochs. It returns a new state on acceptance and preserves the preceding state on rejection. Missing values and unsupported operations fail explicitly. Cross-flow relation records are retained, not inferred or used to enforce causality yet. All eight candidate primitive types can be stored; iteration, resource lifetimes and external effects cannot yet execute. No MVS behavior has been acquired or compiled by this prototype; this is engineering qualification on a synthetic fixture, not a successful NSR experiment.

Build and run from the monorepo root:

```bash
mkdir -p .intellectus-local/NSR/build
clang++ -std=c++17 -O2 -Wall -Wextra -Wpedantic \
  Understanding/research/native-semantic/engine.cpp \
  Understanding/research/native-semantic/test.cpp \
  -o .intellectus-local/NSR/build/native-semantic-test
.intellectus-local/NSR/build/native-semantic-test
```

The format is versioned NSR1 and explicitly serializes fixed-width little-endian fields rather than dumping ABI-dependent C++ structs. It is an experimental format, not a frozen ontology contract. Next: define typed expressions and graph predicates, qualify binary preservation on independently acquired TFO knowledge, and add independent behavioral controls before extending reasoning. See [research programme](../../../site/ArchitectureRepository/research/Native-Semantic-Reasoning-Research-Plan.md).
