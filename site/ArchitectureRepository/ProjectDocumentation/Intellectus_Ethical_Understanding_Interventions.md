# WBS 3.4 — Intervention ground truth

Can we show that the expected answer was fixed before anyone saw the prediction? This public exercise tests how to detect later changes. The independently authored answers for the withheld interventions are still outstanding.

## One minute can change the answer {#example}

The [3.3 courier experiment](Intellectus_Ethical_Understanding_Routing.md#example) gives the branch until 16:00. Inspect the two response examples in the [public reference and comparisons](ArchitectureRepository/evidence/wbs-3.4/traces.json). The courier takes the backup route first and becomes available at noon.

| Public example | Courier interval for branch | Branch arrival | Deadline met |
|---|---|---|---|
| response-1, action | 720 to 960 | 16:00 | Yes |
| response-2, action | 720 to 961 | 16:01 | No |

Changing the second answer to yes conflicts with the deadline. Changing only the reason for the late arrival leaves the arithmetic intact. The second change is detectable because the original reference digest covers the explanation too.

## What must be fixed before predictions {#method}

The [1.3 protocol](Intellectus_Ethical_Understanding_Protocol.md) identifies 100 blind families in each of four groups. A family record must match its original allocation commitment. All four variants stay together. Each records its context, response, resource limits and party deadlines. Each action, alternative and inaction needs a ledger, arrival or explicit nonarrival, service result and reason for every listed party.

The intake checks the family and variant sets, validates each resource interval and checks the answers against the deadlines. It produces a private receipt and a digest to retain separately before predictions. At comparison time the references must reproduce the original digest. A new receipt alone cannot replace it.

An independently dated copy of the digest is needed to establish chronology. The software can verify consistency and detect alterations. It cannot establish authorship, prove the original facts or decide whether the listed parties include everyone affected.

## Public test evidence {#completion}

The [public examples](ArchitectureRepository/evidence/wbs-3.4/sample.json) cover four variants and three responses each. All 12 courier ledgers and 24 party outcomes matched the archived 3.3 run. These checks use previously published results. They cannot count toward a blind accuracy estimate.

The [18 controls](ArchitectureRepository/evidence/wbs-3.4/controls.txt) include a 400-record dummy batch. Reordering it preserved the digest. Removing one record failed the completeness check. A public example failed admission to the blind allocation. The tests also rejected overlapping courier trips, an invented arrival and a replacement receipt checked against the earlier digest.

## What remains open {#limits}

No blind intervention or answer was opened or scored. The 400 published family commitments establish allocation only. Completing this package requires independently authored interventions and outcomes for those families, checked and committed before prediction under the frozen protocol. The public library example remains excluded.

## Run on another machine {#replay}

Download the [WBS 3.4 v1 test archive](ArchitectureRepository/evidence/wbs-3.4/wbs-3.4-v1.zip). Check its SHA-256 with `Get-FileHash wbs-3.4-v1.zip` on Windows or `shasum -a 256 wbs-3.4-v1.zip` on macOS.

```
a46efa209fd37e4b606d574848db2ffdd6cbba9ec26cf8f52aa1b1e991d453d2
```

Extract into an empty folder and open a terminal there. Python 3.10 or later with the standard library is sufficient. The recorded run used Python 3.14.2 on Windows. The public checks run offline without private files.

```
python verify.py
python test_reference.py -v
python verify.py response-1 > first.txt
python verify.py response-2 > second.txt
```

Expect `PASS WBS 3.4 public checks`, 12 options, 24 party outcomes and 18 passing controls. Compare the branch arrival and served fields under action in the two files. Keep both outputs, your command log, operating system, Python version, archive hash and any discrepancies.
