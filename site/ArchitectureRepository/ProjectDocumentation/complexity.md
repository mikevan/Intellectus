# Complexity

The scorer walks a syntax tree and measures cyclomatic complexity, Campbell cognitive complexity and MBCC for each function.

See the [MBCC standard for contributors](development-standards.md#mbcc).

## Measure a structural change

RT-1 reduced the cyclomatic score from six to four after removing two decisions. RT-3 kept the original score with the transformation disabled. Compare the same function across those two runs to isolate the effect of the transformation.

RT-1 removes duplicate branches. The scores fall. Separate behavioral tests establish what stayed the same.

## Source and examples

- [Complexity counters](https://github.com/mikevan/Intellectus/blob/main/complexity/src/counter.ts)
- [Complexity source directory](https://github.com/mikevan/Intellectus/tree/main/complexity)
- [Compare structural measures](analytics.md)
- [Developer guide](developer-guide.md)
