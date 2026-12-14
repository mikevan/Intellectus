# DeepTest

DeepTest runs tests and reports which lines they cover. A developer can find missed paths and add cases for them.

[Inspect the Intellectus field test](runtime.md#density) for a Witness run on JavaScript and TypeScript and an experimental JaCoCo adapter for Java.

## Find gaps in a test suite

For a rejected reservation, check whether the tests execute the error branch. Then inspect the assertions. A test that checks only the error message can miss an order incorrectly written to the ledger.

Reaching a line does not establish that the test checked its result. The inventory verifier uses independently specified expectations.

## Source and examples

- [Test runner](https://github.com/mikevan/Intellectus/blob/main/DeepTest/src/runner.ts)
- [DeepTest source directory](https://github.com/mikevan/Intellectus/tree/main/DeepTest)
- [Design a state check](user-guide.md)
- [Developer guide](developer-guide.md)
