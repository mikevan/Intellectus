# Hello World flow pilot, Runs 03–05

The deterministic stage passed in all three runs. The same source fixture and Python traces verified two explicit paths and one decision per path. Colibri acknowledged both preliminary packets on each run.

| Run | Change | Final explanation | Request time |
| --- | --- | --- | ---: |
| [03](run-03.jsonl) | Raise the response budget from 512 to 1,024 tokens | Final request timed out after 240 seconds | 293.48 s |
| [04](run-04.jsonl) | Keep 1,024 tokens and allow 600 seconds per request | Completed, but misclassified the omitted argument as the empty path | 332.38 s |
| [05](run-05.jsonl) | Keep Run 04 limits and attach verified decisions and operations to each final-packet invocation | Passed the fixture criteria | 225.50 s |

Run 05 preserved the first two packets. Its final packet joined each observed invocation to its deterministic path ID, branch outcome, and operations. The system prompt instructed Colibri to use those associations as authoritative and give a concise account. It correctly said that an empty string takes the assignment path, that an omitted argument binds World before the decision and skips assignment, and that an explicit nonempty name is retained. It also distinguished the two invocations that return the same string. The response was longer than requested but completed without truncation.

A larger response budget allowed the unjoined explanation to finish after increasing the timeout, but did not correct its flow error. The joined-packet run and revised prompt together produced a correct explanation on this fixture. These changes were tested together, and the pilot does not isolate their individual effects or establish correctness beyond this function.

Reproduce with the shared experiment setup and run node run.mjs --extended, --extended-retry, or --joined from this directory in a fresh copy. The runner refuses to overwrite existing evidence.
