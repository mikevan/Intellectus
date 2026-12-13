# Intellectus Runtime

The Node bridge calls the language adapters. The Java prototypes use Karaf and OSGi to discover providers and test their lifecycles.

## Run an investigation

The bridge accepts Python or TypeScript, selects the corresponding encoder and returns a source hash and a fingerprint for each encoded function. Inspect the status and limitations alongside the fingerprints.

RT-1 uses the direct bridge. RT-2 uses services and a separate snapshot store. Coordinating arbitrary investigations remains research.

## Source and examples

- [Language bridge](https://github.com/mikevan/Intellectus/blob/main/IntellectusRuntime/bridge.mjs)
- [Intellectus Runtime source directory](https://github.com/mikevan/Intellectus/tree/main/IntellectusRuntime)
- [Follow the RT-1 translation](rt-1.md)
- [Developer guide](developer-guide.md)
