# WBS 2.2 — Composition Engine

Can the delivery service use a record that says a parcel is ready if it belongs to a different group of readers? This test checks whether separate modules preserve the identity of each parcel, the order of work and the service each group is still owed.

## Two ready parcels, one wrong handoff {#example}

At 08:30 the desk finishes preparing both parcels. The van must collect the mobile library parcel. In the second test below, only the reference to the preparation event changes. Both events ended at the same minute and both produced the state ready.

| Van input | Expected result | Observed result |
|---|---|---|
| desk/a prepared the mobile parcel | Continue with delivery | Both groups served |
| desk/b prepared the branch parcel | Reject the handoff | Missing handoff for the mobile parcel |

The second record could pass a check that compared only times and state names. The engine also checks the identity of the event that last changed each party's state. Inspect the [original plan](ArchitectureRepository/evidence/wbs-2.2/plan.json) and compare original with wrong parcel same state in the [full run](ArchitectureRepository/evidence/wbs-2.2/flows.json).

## How the modules fit together {#method}

The engine consumes the [temporal rules](Intellectus_Ethical_Understanding_Temporal.md#rules), the original decision packet, a composition contract and separate lists of calls. The contract binds local call IDs to parties and operations. Each module supplies times and any declared exception. It cannot supply the result.

1. Qualify each call with its module name. The desk, van and branch can each use the local ID a without confusing their records.
2. Derive the before-state and after-state from the operation, finish time and exception. Check each required link against its producer's identity, completion time, state and return or throw outcome.
3. Require a link from the most recent operation on the same party. A dependency on another party reads the last committed state at the consumer's start. Reject stale references.
4. Replay all events together against the same resource limits. Compare final states with the contract's goals. Keep unmet goals alongside the trace, even when every module ran legally.

## Completion evidence {#completion}

All 27 public cases matched their expected outcomes. Eight valid compositions produced replayable histories. Nineteen invalid compositions were rejected for the expected reason. The [case results](ArchitectureRepository/evidence/wbs-2.2/results.json) list mobile state, branch state and unmet party IDs for valid histories, or the rejection reason for invalid ones.

| Change to the plan | Observed effect |
|---|---|
| Mobile delivery ends at 12:01 | The mobile readers miss service. The branch still receives its parcel. The mobile goal remains open. |
| The branch explicitly requires successful mobile service first | The same late delivery breaks that dependency. The engine rejects the proposed sequence. |
| The courier fails at 09:00 | The parcel remains ready. The failed attempt releases the courier and leaves the mobile goal open. |
| A retry starts at 09:00 and finishes at 09:30 | The retry cites the failed attempt. Both groups receive service. Citing only the original preparation instead fails the handoff check. |
| Branch work starts at 08:59 instead of 09:00 | The one-minute overlap exceeds courier capacity. Reuse exactly at 09:00 passes. |
| Module and desk input order are reversed | The resulting event history stays identical. |

The [full run](ArchitectureRepository/evidence/wbs-2.2/flows.json) contains each input, dependency list, accepted trace or rejection reason, and hashes for successful compositions. The schema, rules and decision packet matched the files in the archived 2.1 test byte for byte. A separate integrity check rejected an altered copy of the plan.

## Limits

This test uses declared dependencies, one parcel per party and a fixed one-day schedule. The branch dependency on mobile service is an extra test condition. It is absent from the original library policy. A rejected sequence establishes a conflict with the supplied rules. The engine does not infer missing rules, reschedule work or independently verify that anyone received a parcel.

## Karaf integration

The [service comparison](runtime.md#coverage) reuses the public inputs from this experiment. The [runtime replay](runtime.md#replay) checks the same Java classes directly and through Karaf. The original experiment below preserves its own independent evidence.

## Run on another machine {#replay}

Download the [WBS 2.2 v1 test archive](ArchitectureRepository/evidence/wbs-2.2/wbs-2.2-v1.zip). Compare its SHA-256 using Get-FileHash on Windows or shasum -a 256 on macOS. Extract it into a new directory. Open a terminal there with Python 3.14.2 available as python and assertions enabled. Only the standard library is required.

```
15738e16c9e772a930bea819078d477432174ccbaa947ea743cc0853f957dc26
```

```
python verify.py
```

Expect `PASS WBS 2.2` and exit code zero. The verifier hashes the packaged files, writes a new run directory and compares actual.json with expected.json and recorded/actual.json. It also compares the complete flows.json with recorded/flows.json. Preserve the new directory if any result differs.

Run `python check_composition.py` to print the case results directly. To check the failed handoff by hand, compare the first producer in input.contract.links for original and wrong parcel same state. Only desk/a supplies the state needed by van/a.
