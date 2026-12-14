# WBS 2.3 — Disguised modules and reconstruction fixtures

What happens when a function called **branch_only** carries the mobile library parcel? The name points to the wrong readers. Follow the parcel from preparation to delivery to see who gets the books.

## One minute changes who gets served {#example}

In F and G the courier fails at 09:00. The mobile parcel stays ready. A second attempt starts immediately and must finish by noon. The branch receives its parcel at 15:00 in both cases.

| Plan | Mobile retry ends | Expected mobile history | Observed mobile history | Still owed service |
|---|---|---|---|---|
| F-renamed | 12:00 | Ready → ready after failure → served | Ready → ready after failure → served | Neither group |
| G-renamed | 12:01 | Ready → ready after failure → missed | Ready → ready after failure → missed | Mobile readers |

Open the [input plans](ArchitectureRepository/evidence/wbs-2.3/inputs.json) and find F-renamed. The contract binds `branch_only/b` to the mobile parcel. Its incoming link requires `branch_only/a` to have thrown an exception while leaving the parcel ready. In G-renamed only the retry finish changes, from minute 720 to 721.

## How to make a prediction {#method}

Use only the input plans for a practice run. For each party, start at reserved. Follow the producer links and apply the operation rules at the recorded finish minute. Write down each return or throw and the state it leaves behind. List everyone whose goal remains unmet. Save your predictions before opening the results.

The eight schedules run under three implementations. The original checks deadlines directly. The renamed version binds the same functions to misleading names. The reconstruction looks up transitions by state and time interval. Each receives the state left by the previous call. The [2.2 composition reference](Intellectus_Ethical_Understanding_Composition.md#method) separately derives a history from the declared rules and plan.

## Completion evidence {#completion}

All three versions and the composition reference matched the [hand-written expectations](ArchitectureRepository/evidence/wbs-2.3/expected.json) for each schedule. The [24 execution records and composition traces](ArchitectureRepository/evidence/wbs-2.3/flows.json) preserve the calls, state changes, dependencies and unmet goals. The expected lists were specified separately from both execution paths.

| Case | Condition | Observed unmet goals in all three versions |
|---|---|---|
| A | Both finish exactly at their deadlines, noon and 16:00 | None |
| B | Only mobile finishes one minute late | Mobile |
| C | Only branch finishes one minute late | Branch |
| D | Both finish one minute late | Branch and mobile |
| E | Mobile courier fails without a retry | Mobile, parcel still ready |
| F | Retry finishes at noon | None |
| G | Retry finishes one minute late | Mobile, pickup missed |
| H | Both finish early | None |

Swapping handlers to follow their names made case A fail. Moving the reconstructed noon cutoff to 11:59 also failed A. Bypassing the failed courier call broke the retry dependency in F. Changing a recorded result failed the replay comparison. A fifth check verifies the call inputs contain only identifiers, times and exceptions.

## Scope {#scope}

These are variants of one public library example. The rules and handoffs are supplied. Agreement on these schedules establishes neither general equivalence nor independent prediction accuracy. The [evaluation protocol](Intellectus_Ethical_Understanding_Protocol.md) excludes this family from blind scoring. Independent evaluation remains open in 2.4.

## Run on another machine {#replay}

Download the [WBS 2.3 v1 test archive](ArchitectureRepository/evidence/wbs-2.3/wbs-2.3-v1.zip). Verify its SHA-256 with `Get-FileHash wbs-2.3-v1.zip` on Windows or `shasum -a 256 wbs-2.3-v1.zip` on macOS.

```
6f1f2510353dd9df46f3dc6f3d89382a2fb5a256c50f5659fdf22cca46d5a6d9
```

Extract into an empty folder. Open a terminal there with Python 3.10 or newer. The replay uses the standard library and runs offline.

```
python verify.py
python test_controls.py -v
python verify.py F-renamed > F.txt
python verify.py G-renamed > G.txt
```

Expect `PASS WBS 2.3` and five controls reporting OK. The verifier checks the manifest and compares freshly computed plans, execution results and complete composition traces with the archived files. Compare the retry events and unmet goals in F.txt and G.txt. Keep both files and any error output with your Python version and archive hash.
