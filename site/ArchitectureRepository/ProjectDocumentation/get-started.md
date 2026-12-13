# Run Intellectus locally

Can two programs implement the same rule even when one uses a loop and the other uses a lookup table? Run the Understanding pilot to see Intellectus infer rules from examples and test them against cases it has never seen.

## Run the comparison

Use Python on your PATH and Node.js 22 with TypeScript stripping. Start in the root of an [Intellectus checkout](https://github.com/mikevan/Intellectus). The pilot runs locally without downloading a language model. It prints a summary to the terminal.

~~~
node Understanding/research/knowledge/run-pilot.mjs
~~~

## Read the result

Look for `pilot-pass` and six entries under `subjects`. Each entry compares the learned rule with an independent check. All six should report `oracleMatch` as true.

| Subjects | Expected result | What it tells you |
|---|---|---|
| branch, iteration, direct and lookup | Same identity | Four implementations agree on the tested rule |
| Shift control | Different identity | A consistent change in the result is detectable |
| Late control | contradicted | A rule that fits the discovery cases fails a withheld case |

The last result explains why the pilot passes. On the first eight examples, the late control behaves like the other four programs. For the input pair (4, 1), the inferred rule predicts 9. The control returns 10. Intellectus catches the exception.

[Compare the recorded outputs](equivalence.md) or [inspect the pilot source](https://github.com/mikevan/Intellectus/tree/main/Understanding/research/knowledge).

## What changes when an action has a history?

The pilot works with independent inputs. In an inventory service, the answer to a request depends on earlier reservations, cancellations and deliveries. [Replay two orders](inventory.md) to see how the timing of a cancellation changes the outcome. Then [trace how we reconstruct an application](round-trip.md) from the relationships between those actions.
