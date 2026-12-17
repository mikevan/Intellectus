# Linguistic adapters

Adapters identify supported language constructs and encode their structure. The round-trip experiments pair these encoders with restricted renderers.

## Move between source and evidence

The shared representation identifies unsupported constructs in language-independent terms. When adding a language, test a supported case alongside a case the adapter must flag as incomplete.

The RT-1 renderer handles integer decision trees. Unknown constructs require separate qualification.

## Source and examples

- [Intermediate representation](https://github.com/mikevan/Intellectus/blob/main/src/Understanding/ir/index.ts)
- [Linguistic adapters source directory](https://github.com/mikevan/Intellectus/tree/main/src/Understanding/adapters)
- [Review the reconstruction protocol](round-trip.md)
- [Developer guide](developer-guide.md)
