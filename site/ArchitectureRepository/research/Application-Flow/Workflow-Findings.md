# HelloWorld group-greeting workflow findings

The research-only greet_group entry point composes the existing clean_name, hello_many, hello, and shout functions. Deterministic verification matched the caller and callee traces to an explicit oracle before inference. The guard counts below count each executed if once and include callees. They are separate from the per-function MBCC scores in the transcript.

| Verified execution | Guards | Outcome |
| --- | ---: | --- |
| Two blank names, normal | 7 | Hello, World! |
| One retained name, loud | 9 | HELLO, JEFF!!! |
| Two retained names, normal | 9 | Hello, Jeff and Ann! |

Colibri acknowledged the first two packets and then gave one final explanation. It covered all three paths, the correct guard totals, default binding for zero names, the explicit Jeff argument for one name, the direct greeting for multiple names, and the optional shout. Its opening sentence compressed the ownership of blank filtering. clean_name returns empty strings for blank inputs, and greet_group drops those results before calling hello_many. The case-specific explanation correctly describes the empty list being passed downstream.

| Run | Transport and outcome |
| --- | --- |
| [01](workflow-01.jsonl) | Buffered Node HTTP client. Two ACKs arrived. The final request hit the client's response-header timeout. |
| [02](workflow-02.jsonl) | Compact evidence and buffered Python HTTP client. One complete explanation in 409.91 cumulative request seconds. |
| [03](workflow-03.jsonl) | Same prompt, packets, model alias and budget as Run 02, using Colibri SSE. One complete explanation in 414.62 cumulative request seconds. |

The two completed runs produced byte-identical final explanations. In the streaming run, the final HTTP headers arrived after 56 milliseconds and 392 content chunks arrived before completion. Streaming provided early transport visibility but did not reduce elapsed inference time in this comparison. No keepalive comments were observed in the three responses.

Run node run.mjs --workflow --verify-only for deterministic checks and node run.mjs --workflow for the streaming pilot in a fresh copy. The runner preserves existing evidence. These results cover three observed paths in a research harness and do not establish whole-application coverage.

- [Workflow protocol](Workflow-Protocol.md)
- [Research entry point](workflow.py)
- [Deterministic trace and oracle](verify-workflow.py)
