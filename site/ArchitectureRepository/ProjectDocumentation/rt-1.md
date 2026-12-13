# RT-1 · Translating a discount rule

Completed experiment · Python to TypeScript and back

A customer spends exactly 10,000 cents. A member earns a 15 percent discount and a nonmember earns 5 percent. Below that threshold the rates fall to 5 and 0 percent. Can a program carry those rules across languages and remove redundant decisions?

## Method

Understanding encoded a Python function as a decision tree. A renderer produced TypeScript. The experiment encoded that program again, removed two decisions with identical outcomes and generated Python. A separate oracle supplied the expected discount for each case.

## Findings

| Measure | Original | Reconstructed |
|---|---|---|
| Cases passed | 40,004 | 40,004 |
| Cyclomatic complexity | 6 | 4 |
| Campbell cognitive complexity | 16 | 8 |
| MBCC | 21 | 7 |

The TypeScript implementation also passed all 40,004 cases. A deliberately changed threshold of 10,001 failed at 10,000 for both membership states. This control shows that the test detected a one-cent error at the boundary.

## Interpretation

The explicit transformation removed redundant branches. RT-3 repeated the fixture with optimization disabled and preserved the redundancy. This explains why translation alone provides insufficient evidence of implementation-independent understanding.

## Reproduce

Use Python, Node 22 and the built Understanding and Complexity modules. From the checkout root, choose a fresh output directory.

~~~
node IntellectusRuntime/roundtrip/roundtrip.mjs . rt1-replay-01
~~~

[Set up the environment](experiment-setup.md) · [Inspect the recorded results](ArchitectureRepository/experiments/RT-1/run-01/results.json) · [Read the full report](ArchitectureRepository/experiments/RT-1/RT-1-Experiment-Report.md) · [Compare RT-1 through RT-4](analytics.md)
