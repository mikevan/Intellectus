# Developer guide

## Development standards for contributors {#standards}

Before changing the core, [validate the completed experiments](research.md#priorities). Preserve the evidence for missing prerequisites and disagreements.

Use VS Code and follow the [development standards](development-standards.md). AI assistants are allowed. Meet at least 99% line coverage and 90% test density. Keep new functions at [15 MBCC or less](development-standards.md#mbcc). Existing functions above 15 must not increase in complexity.

Start with the behavior someone depends on. State what they should observe, what could go wrong and which test would catch it. For example, when the temporal service is unavailable, a caller must receive a failure and no validated plan.

- Keep one implementation per runtime capability. Test those classes directly and through their registered Karaf service. Keep language tools behind adapters. Preserve independent expected results outside the service.
- Test success, rejection and dependency failure. For persistent data, check what survives a restart and what happens on a second write.
- Give each completed work package its own evidence and a “Run on another machine” section. List tool versions, dependencies, exact commands, expected results and how to investigate a mismatch. Keep the WBS as an index.
- Retain the runnable source, fixtures, expected and actual outputs, logs, raw measurement traces and a hash manifest in a versioned archive. Verify a clean extraction before reporting completion. Preserve the earlier archive when evidence changes.
- Report scope, counts and gaps alongside percentages. Inspect assertions for consequential outcomes even when coverage is high.

See the [documentation and research standard](standards.md), [testing guidance](testing.md#karaf) and [worked replay](runtime.md#replay).

## Run a deterministic check

Start with the [six-function comparison](equivalence.md). It requires Python and Node 22. For changes to observation or verification, run these module tests from the checkout root.

~~~
node --test Understanding/research/knowledge/knowledge.test.mjs Understanding/research/knowledge/observation.test.mjs
~~~

Use the [pilot runner](https://github.com/mikevan/Intellectus/blob/main/Understanding/research/knowledge/run-pilot.mjs) to trace how the discovery sample, expected outcomes and independent executions are compared.

## Contribution workflow
Select a scoped issue, identify affected service contracts and add a reproducible test. Keep modules independently versioned and independently testable. Use existing PascalCase naming: Understanding, Linguistic<Language>, Lexicon<Domain> or Lexicon<Framework>. Do not invent names for reserved components.

## Karaf and OSGi services
From the checkout root run `npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund` and `npm.cmd run build --prefix Understanding`. Run `python IntellectusRuntime/test/dependencies.py` to verify or fetch pinned build inputs. Build the [integrated runtime](runtime.md#services) with `IntellectusRuntime/Build-KarafBundles.ps1`. The generated features.xml refers to the built JARs by file URI. Keep them together on the build machine. Use a clean Karaf 4.4.13 instance, set the JVM property intellectus.root to the checkout and run the following commands after substituting the printed repository URI.

```
feature:repo-add '<printed URI>'
feature:install intellectus-runtime
intellectus:adapters
intellectus:engines
intellectus:invoke council '{"candidates":[{"type":"affine-integer-v1","intercept":"7","coefficients":["3","-2"]}]}'
```

Each provider bundle imports com.intellectus.api in the range [0.3, 0.4). Register a SemanticService with engine and contract properties. The console resolves the highest-ranked compatible service. Stop and restart the actual provider bundle when testing loss of a dependency. Run `python IntellectusRuntime/test/karaf.py C:/path/to/apache-karaf-4.4.13.zip --measure` to compare the services with the original [test fixtures](runtime.md#coverage). Keep private evaluation labels out of every provider.

## Claims and data
Preserve immutable evidence references; distinguish structural fingerprint from scoped semantic identity. Do not overwrite historical assertions when retracting a claim: append a revision. Keep lexical details separate from meaning unless they affect the contract.

## Local development setup

Use the [experiment environment setup](experiment-setup.md) to identify the dependencies your study needs. Then follow the [run instructions for your experiment](experiment-runs.md).

## Reproduce the P3 experiment

1. Open the [P3 research directory](https://github.com/mikevan/Intellectus/tree/main/site/ArchitectureRepository/research/P3) and use the commit recorded for the run you want to reproduce. The [P3 runbook](https://github.com/mikevan/Intellectus/blob/main/site/ArchitectureRepository/research/P3/Colibri-Runbook.md) contains the trial commands.
2. Run the deterministic preflight with Python 3.10 or later. It needs no model server and should pass all 12 cases and 300 oracle checks. Stop if any check fails.
3. Complete the shared Colibri setup with the checkpoint and runtime settings recorded for the trial.
4. Use a fresh output file for each live run. Compare the disposition for each case with the deterministic control and review the explanation for each withdrawal.

Match the checkpoint revision or weight hashes, runtime build, effective backend and engine settings, prompts, and scoring rules. The model alias identifies the API target. The checkpoint provenance identifies the weights used. Exact Phase I runtime settings were not recorded, so use the settings recorded for the specific P3 run.

## Reproduce the P4 pilots

1. Open the [P4 research directory](https://github.com/mikevan/Intellectus/tree/main/site/ArchitectureRepository/research/P4). Run preflight.py from the P4 directory or use run.py without an output path to prepare the 24 requests without inference.
2. Use the shared Colibri setup and the recorded checkpoint to verify the local model endpoint. The P4 runner requires a model, a provenance file, and a fresh output path. Select pilot mode for an exploratory repeat. Formal mode requires recorded independent review of the exact artifact hashes.
3. For Pilot 02, append the instruction in the follow-up amendment to the system prompt. Use the prompt and condition order in the raw manifest to confirm what was sent. Score against the rubric and preserve the raw responses and both diagnostic and strict scores.

## Review checklist
- Tests cover supported and unsupported inputs.
- Adapters do not rely on original-source templates at reconstruction.
- Specialist claims identify evidence and limitations.
- Documentation matches the module and schema version.
- Changes include migration and reproducibility evidence where applicable.
