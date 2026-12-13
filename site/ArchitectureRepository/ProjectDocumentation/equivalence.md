# Comparing implementations

In the P1 and P2 pilots, Intellectus compared six functions written in Python and TypeScript. Four implemented the same arithmetic rule in different ways. Two deliberately changed the result.

## Inspect the recorded outputs

The first eight inputs let Intellectus infer a rule for each function. Verification then ran all ten input pairs. Compare the Python branch with the TypeScript lookup and the two controls. The last two inputs were withheld during discovery.

{{PILOT_RESULTS}}

## What the controls tell us

The Python branch, Python loop, TypeScript expression and TypeScript lookup all returned a + 3 + 2b. The shift control added one on every input. Intellectus learned that different rule correctly.

The late control matched the first four implementations on all eight discovery inputs. At (4, 1), the inferred rule predicted 9 and the function returned 10. Verification rejected that rule. This is why two programs that agree on a sample can still have different behavioral identities.

## Reproduce the comparison

Use Python on your path and Node 22 with TypeScript stripping. From the repository root, run the following command. It prints a summary without creating a results file.

~~~
node Understanding/research/knowledge/run-pilot.mjs
~~~

Expect pilot-pass. All six oracleMatch values should be true. The last verification status should be contradicted because the verifier caught the deliberately introduced exception.

To save all observations, [run the pilot with a fresh filename](ArchitectureRepository/research/P1-P2-Run.md). Compare your results with the [recorded observations](ArchitectureRepository/evidence/phase-I/pilot-56348eb740814dcfbd66090989adcf46.json).

## Scope

The comparison covers integer returns for a from 0 through 4 and b from 0 through 1. The test assumes the functions have no side effects. It establishes equivalence across this finite domain. Side effects, exceptions and larger domains require their own checks.

[Python functions](https://github.com/mikevan/Intellectus/blob/main/Understanding/research/knowledge/pilot.py) · [TypeScript functions](https://github.com/mikevan/Intellectus/blob/main/Understanding/research/knowledge/pilot.ts) · [P1 and P2 report](ArchitectureRepository/research/P1-P2-Pilot-Findings.md)
