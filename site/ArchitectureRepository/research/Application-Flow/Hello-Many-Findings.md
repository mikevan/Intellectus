# Hello World interprocedural pilot findings

Python execution confirmed three caller paths. MBCC for hello_many was 2. The caller evaluated one decision for an empty list and two for the other paths. Each path that called hello evaluated one more decision in the callee. The direct return did not enter hello.

| Input to hello_many | Caller decisions | Call to hello | Return from hello_many |
| --- | ---: | --- | --- |
| [] | 1 | No argument supplied. The default binds name to World. | Hello, World! |
| ["Jeff"] | 2 | Jeff supplied. The callee binds name to Jeff. | Hello, Jeff! |
| ["Jeff", "Ann"] | 2 | No call to hello. | Hello, Jeff and Ann! |

Colibri acknowledged both preliminary packets and explained all three caller paths after the final marker. It correctly identified the two calls, the bound names, propagation of each callee return, and the direct return for multiple names. It wrote "[] (empty list, triggering the default argument)" for the empty path. In the evidence, [] represents the list of supplied arguments, whose length is zero. Its explanation leaves open whether it understood that no argument was supplied to hello. Under the protocol's explicit no-argument criterion, the result is a partial pass.

The follow-up improvement would give each call a supplied-argument count and a binding source such as default or explicit, then ask Colibri to state both in words. That change was not tested here.

The three requests took 257.529 seconds, about 4 minutes 18 seconds. This was a single observed run on the existing fixture. The exact source, packets, replies, and traces are preserved in the evidence.

To reproduce, use the shared experiment setup and run node run.mjs --many --verify-only for deterministic checks. In a fresh copy, run node run.mjs --many for the live trial.

- [Protocol](Hello-Many-Protocol.md)
- [Raw evidence](hello-many-01.jsonl)
