# WBS 3.1 — Typed causal dependency schema

If the branch never receives a dispatch notice, can it use the mobile library’s slot? In this synthetic example, the answer depends on what changed. A missing notice alone tells us nothing about whether the courier left.

## One missing notice, two different outcomes {#example}

| Intervention | Mobile dispatch | Branch sees notice | Slots left for the branch |
|---|---|---|---|
| Baseline | Yes | Yes | 0 |
| Suppress the notice | Yes | No | 0 |
| Stop dispatch | No | No | 1 |
| Remove the booking and force a positive notice | No | Yes | 1 |

Compare the entries named `notice suppressed` and `dispatch stopped` in the [recorded traces](ArchitectureRepository/evidence/wbs-3.1/traces.json). Both leave the branch without a notice. Only stopping dispatch releases capacity. The last row shows how a misleading message could make a free slot appear occupied.

## Seven dependency types {#rules}

The [model](ArchitectureRepository/evidence/wbs-3.1/model.json) binds each node to a party, a kind and a unit. Every edge names its source, target, relation, unit and evidence reference. The example uses the original [decision packet](Intellectus_Ethical_Understanding_Architecture.md#interfaces). Booking and van references identify the starting context. The additional rules are synthetic assumptions.

| Relation | Unit | Rule in this example |
|---|---|---|
| requires | Boolean | Every prerequisite must hold. Without a booking, release fails. |
| enables | Boolean | When alternatives exist, at least one must be available. The backup can replace the van. |
| inhibits | Boolean | Any active veto blocks release, even with a backup. |
| controls | Boolean | A single input sets the dispatch switch. |
| informs | Boolean | A single input sets an observation. Observations have no outgoing edges. |
| consumes | Slots | Each active source subtracts a positive whole number of slots. A negative balance fails. |
| delays | Minutes | Add nonnegative whole durations to a clock measured in minutes after midnight. The day ends at minute 1440. |

Each run starts from the same graph. An intervention fixes a node to a value in its declared unit for that run. Its incoming rules no longer determine its value. Downstream rules still apply. For example, one minute of waiting moves the scheduled pickup from 720 to 721. Fixing pickup at 720 in the same run keeps it at noon even though the wait remains one minute.

## Completion evidence {#completion}

All 11 valid cases and six expected rejections matched the [answer key](ArchitectureRepository/evidence/wbs-3.1/expected.json). The five values in each successful row are release, dispatch, notice, remaining slots and scheduled pickup minute. The [full traces](ArchitectureRepository/evidence/wbs-3.1/traces.json) include the intervention and every resulting node value or error.

The clock accepted 1440 and rejected 1441. The evaluator also rejected negative waits, a clock value supplied as a duration, a Boolean slot count, a numeric dispatch flag and an unknown target. The [12 additional controls](ArchitectureRepository/evidence/wbs-3.1/controls.txt) check the packet, graph structure, units, resource limits and independence from declaration order.

## Limits

The graph describes a single decision with no cycles. The clock records a scheduled time even when dispatch is stopped. A free slot represents available capacity. It cannot establish that the branch actually received books. This exercise tests declared relationships. It supplies no empirical estimate of an intervention’s effect.

## Run on another machine {#replay}

Download the [WBS 3.1 v1 test archive](ArchitectureRepository/evidence/wbs-3.1/wbs-3.1-v1.zip). Compare its SHA-256 using `Get-FileHash wbs-3.1-v1.zip` on Windows or `shasum -a 256 wbs-3.1-v1.zip` on macOS.

```
87974e3840a6ca283b43318c5d4b962aabc04945df289e07c28a260a1c08f8f3
```

Extract into an empty folder and open a terminal there. Use Python 3.10 or later. The recorded run used Python 3.14.2 on Windows. No network access or extra packages are needed.

```
python verify.py
python test_causal.py -v
python verify.py "notice suppressed" > notice.txt
python verify.py "dispatch stopped" > dispatch.txt
```

Expect `PASS WBS 3.1`, 17 matching cases and 12 passing controls. The verifier checks the packaged files and recomputes every trace. Compare remaining in notice.txt and dispatch.txt. Keep both files with your console output, operating system, Python version and archive hash.
