# WBS 2.1 — Temporal Semantic Schema

Can a record claim that readers received their books when the parcel arrived after the van left? This test checks whether a sequence of events obeys the declared conditions for service, including when tasks overlap or fail.

## The one-minute test {#example}

In this synthetic variant of the [library example](Intellectus_Ethical_Understanding_Contract.md#example), the van accepts parcels through 12:00 inclusive. The branch accepts deliveries through 16:00. Both parcels start reserved. Two desks can prepare them together, but they share one courier.

| Event | Expected result | Observed result |
|---|---|---|
| The mobile parcel arrives at 12:00 | Mobile readers served | Accepted |
| It arrives at 12:01 and the record says served | Reject the claimed outcome | Rejected at the postcondition |
| It arrives at 12:01 and the record says missed | Keep the service loss visible | Accepted with mobile missed and branch served |
| The courier is unavailable and no retry occurs | Leave the parcel ready | Accepted with mobile ready and branch served |
| A retry starts when the failed attempt ends and finishes at 09:30 | Release the courier and allow the second attempt | Accepted with both groups served |

The working [input trace](ArchitectureRepository/evidence/wbs-2.1/trace.json) finishes the first delivery at 09:00. The boundary tests vary its finish time. A successful operation can still miss a service deadline. A failed attempt leaves a different state because the parcel still needs delivery.

## How the schema works {#rules}

The [declared rules](ArchitectureRepository/evidence/wbs-2.1/rules.json) define allowed state transitions. The trace records what each operation claims happened. The validator orders endpoints by time, checks the rules and compares the resulting state of each party with the stated final state.

| Element | Representation and check |
|---|---|
| Identity and time | Each event names a unique ID, party and operation. Integer minutes after midnight must satisfy 0 ≤ start < end ≤ 1440. |
| Preconditions | The operation's required state, recorded before-state and current party state must agree. Preparation requires reserved. Delivery requires ready. |
| Branches and postconditions | On return, choose the first inclusive end-time bound that contains the finish time. Bounds increase strictly and cover the day. The claimed after-state must equal that branch's postcondition. |
| Concurrency | Each operation holds its party's state for the interval [start, end). Two operations cannot write the same party at once. Events ending at a given minute commit before new events start. Input order has no effect. |
| Resources | Reserve positive integer quantities at the start. Reject over-capacity requests. Release resources on both normal and exceptional completion. |
| Exceptions | A throw must name a declared exception. The unavailable exception returns the parcel to ready. It never commits the successful branch. |
| Provenance | Each event cites the evidence key required by its operation. The schema pins the [original decision packet](Intellectus_Ethical_Understanding_Architecture.md#proof) by SHA-256. The trace pins the schema the same way. |

The digest covers canonical UTF-8 JSON with sorted keys, compact separators and unescaped Unicode. The sample declares its rules explicitly. The referenced booking and van are synthetic assumptions. A matching digest establishes which inputs were used, without establishing their external truth.

## Completion evidence {#completion}

All 32 cases matched the expected results in a fresh extraction on Windows x64. The [case results](ArchitectureRepository/evidence/wbs-2.1/results.json) include seven accepted traces and 25 rejected cases. Each accepted result lists both parties' final states. Each rejection names the failed check.

- **Resource contention.** The mobile courier finishes at 09:00. Starting the branch delivery at 08:59 caused an over-capacity rejection. Starting it at 09:00 passed. Reducing the two preparation desks to one also exposed a conflict.
- **Time and state.** Reversing the list of events preserved the result. Moving delivery before preparation failed its precondition. Recording a successful delivery after a throw failed its postcondition.
- **Evidence integrity.** Changing the booking invalidated the packet reference. Substituting the rule digest or citing a nonexistent evidence key also failed. An edited copy of the archived trace failed the verifier's file-integrity check.

This test checks a supplied single-day history against supplied rules. It does not infer those rules from source, predict unobserved outcomes, or establish that a van actually served anyone. The example uses one state per party, integer capacities and exclusive writes. Cross-module composition lies outside the test.

## Karaf integration

The [service comparison](runtime.md#coverage) reuses the public inputs from this experiment. The [runtime replay](runtime.md#replay) checks the same Java classes directly and through Karaf. The original experiment below preserves its own independent evidence.

## Run on another machine {#replay}

Download the [WBS 2.1 v1 test archive](ArchitectureRepository/evidence/wbs-2.1/wbs-2.1-v1.zip). Compare its SHA-256 using Get-FileHash on Windows or shasum -a 256 on macOS. Extract it to a clean directory and open a terminal there. Use Python 3.14.2 with assertions enabled. Only the standard library is required.

```
85595cad3e3c1750564a66b2cd976e7eac2e05b2160c51512779c961a716c7ed
```

```
python verify.py
```

Expect `PASS WBS 2.1` and exit code zero. Compare the new run directory's inputs.json and actual.json with recorded/inputs.json, recorded/actual.json and expected.json. The verifier checks file hashes before execution. Keep the full run directory if the comparison fails.

To inspect the one-minute case, find `false late success` in recorded/inputs.json. Event m2 ends at minute 721 but claims served. Compare it with `miss by one minute`, which records missed in both the event and final state. For a direct run of every case, use `python check_temporal_schema.py`. The runner reads the base trace and the edits in temporal-cases.json. The verifier reads the expected outcomes separately.
