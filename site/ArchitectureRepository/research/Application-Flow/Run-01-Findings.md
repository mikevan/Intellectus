# Python Hello World flow pilot, Run 01

The deterministic stage passed. Complexity returned MBCC 1 and cyclomatic complexity 2 for hello. The source extractor emitted two paths with one evaluated decision each. An independent Python line trace confirmed all three input examples, including the distinction between an explicit empty value and a default-bound value.

| Invocation | Entry name | Branch taken | Returned value |
| --- | --- | --- | --- |
| hello("") | empty string | True, assign World | Hello, World! |
| hello("Jeff") | Jeff | False, keep Jeff | Hello, Jeff! |
| hello() | World, bound by the default | False, keep World | Hello, World! |

Colibri returned ACK for each of the first two packets and answered only after the final marker. It correctly summarized the returned string for empty, omitted, and nonempty inputs. It grouped the omitted and explicitly empty cases by output and did not explain that default binding and the empty-input assignment are different paths. The final explanation missed the protocol's flow-distinction criterion even though the supplied evidence included it.

The three requests took 93.32 cumulative seconds, about 1 minute 33 seconds, below the estimate of 3–6 minutes. The run used local intellectus-qwen36. The manifest points to prior checkpoint fingerprints. The checkpoint bytes were not rehashed for this run. The extraction is limited to the supported shape of this fixture.

- [Pilot protocol](Protocol.md)
- [Raw evidence and transcript](run-01.jsonl)
- [Runner](run.mjs)
- [Deterministic extractor and trace check](verify-flow.py)
