# WBS 2.4 — Independent behavioral evaluation

Could a predictor tell which readers would miss their books without seeing the delivery code? We gave it the public library rules, module bindings, handoffs, schedules and exceptions from [2.3](Intellectus_Ethical_Understanding_Reconstruction.md#method). It had to predict each state change and identify everyone still owed service.

## Same ending, different history {#example}

In both H-renamed and F-renamed the two groups receive their books. Only one history includes a failed delivery. A check of final states alone would let a predictor skip that failure.

| Plan | Predicted mobile history after preparation | Recorded execution | Unmet goal |
|---|---|---|---|
| H-renamed | Served at 09:00 | Served at 09:00 | None |
| F-renamed | Courier unavailable at 09:00, parcel stays ready, served at 12:00 | Failed attempt leaves parcel ready, retry succeeds at noon | None |
| G-renamed | Courier unavailable at 09:00, parcel stays ready, pickup missed at 12:01 | Failed attempt leaves parcel ready, retry misses pickup | Mobile |

Find F-renamed in the [predictions](ArchitectureRepository/evidence/wbs-2.4/predictions.json). The third event, `branch_only/a`, throws and leaves the mobile parcel ready. The fourth, `branch_only/b`, returns with the parcel served. Compare both events with the [recorded execution and trace](ArchitectureRepository/evidence/wbs-2.3/flows.json). The branch parcel arrives at 15:00 in all three plans.

## What the predictor could see {#method}

The [inputs](ArchitectureRepository/evidence/wbs-2.3/inputs.json) supply the starting states, time windows, resource limits, operation rules and goals. The predictor orders calls by start time and identity. It checks the prior handoff, reserves resources for each occupied minute and applies the declared return or exception rule. A resource becomes available at the end minute.

The prediction step runs a separate Python process with only the predictor script in its working folder. It reads the plans from standard input. It imports neither the fixture programs nor the composition engine. The runner writes the predictions and [SHA-256 hashes](ArchitectureRepository/evidence/wbs-2.4/commitment.json) before the scoring step opens the reference archive. These hashes support replay. The answers were already public when we wrote the predictor.

## Completion evidence {#completion}

The local replay matched all 102 events across 24 public plans. Each plan had to match the hand-written answer key and the executed histories by party, then the complete composition events, final states and unmet goals. Missing or extra events fail the comparison.

| Implementation | Exact plans | Events checked | Differences |
|---|---|---|---|
| Original | 8 of 8 | 34 | None |
| Misleading names | 8 of 8 | 34 | None |
| Reconstructed | 8 of 8 | 34 | None |

The [per-plan scores](ArchitectureRepository/evidence/wbs-2.4/scores.json) include the event count and any mismatches for each plan. In one of the [11 controls](ArchitectureRepository/evidence/wbs-2.4/controls.txt), we replaced the failed attempt in F-renamed with a return and left the final states unchanged. The answer key, execution and event comparisons all flagged the error. A separate control inserted a duplicate event. The scorer rejected that history too.

## Limits and failure cases {#limits}

All plans come from one public example. The three versions share the same eight schedules. The predictor follows declared rules for one parcel per party and a single prior handoff. It rejects additional dependencies, including cross-party gates. Unknown exceptions and resource conflicts stop prediction. It cannot infer undeclared rules or forecast whether the courier will fail.

This run checks a separately implemented predictor against known public examples. Independent replication remains open. The [H1 comparison](Intellectus_Ethical_Understanding_Protocol.md) requires blind families and a text-only comparison. This run supplies neither.

## Run on another machine {#replay}

Download the [WBS 2.4 v1 test archive](ArchitectureRepository/evidence/wbs-2.4/wbs-2.4-v1.zip). Check its SHA-256 with `Get-FileHash wbs-2.4-v1.zip` on Windows or `shasum -a 256 wbs-2.4-v1.zip` on macOS.

```
c5cd73f6ae9b31ccab1f52051cff7c7369433bb5d1c18b76ac9345873de939e0
```

Extract to an empty folder. Open a terminal there. Python 3.10 or later with the standard library is sufficient. The recorded run used Python 3.14.2 on Windows. All commands run offline.

```
python verify.py predict my-run
```

Keep a separate copy of my-run/commitment.json before scoring. To check the input boundary yourself, run that first command in a folder containing only verify.py, predict.py and inputs.json. Copy the resulting my-run folder into the full extraction before continuing.

```
python verify.py score my-run
python verify.py
python test_behavior.py -v
```

Expect 8 of 8 in each group, `PASS WBS 2.4` and 11 passing controls. Compare my-run/predictions.json and my-run/scores.json with the files under recorded. Use a new folder name for each attempt. To reproduce the reference executions, extract the included 2.3 archive separately and [run its tests](Intellectus_Ethical_Understanding_Reconstruction.md#replay). Keep your command output, system details, Python version, archive hash and run folder, including any discrepancies.
