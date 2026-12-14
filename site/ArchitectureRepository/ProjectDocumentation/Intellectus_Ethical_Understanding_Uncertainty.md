# WBS 3.2 — Evidence and uncertainty model

Can the branch promise a slot to another group once mobile dispatch stops? The [3.1 example](Intellectus_Ethical_Understanding_Causal.md#example) says yes because dispatch consumes the slot. The booking says who has priority. It leaves out when the slot becomes unavailable.

## One stopped dispatch, two answers {#example}

Start with one slot. The desk releases the mobile parcel, then dispatch stops. Neither version sends a dispatch notice. Change only the rule that commits the slot.

| When the slot is committed | Parcel released | Dispatched | Slots left for the branch |
|---|---|---|---|
| At dispatch, as in 3.1 | Yes | No | 1 |
| At release, with the hold retained | Yes | No | 0 |
| Rule unknown | Yes | No | 0 or 1 |

In the [full traces](ArchitectureRepository/evidence/wbs-3.2/traces.json), find `unknown hold`. Compare the active dependency ending in `consumes:remaining` in its two calculations. One starts at dispatch and the other at release. Before promising the slot, the branch would need to establish whether the earlier hold still applies.

## What the evidence supports {#method}

The [evidence records](ArchitectureRepository/evidence/wbs-3.2/evidence.json) link every original dependency and the alternative to a source in the [decision packet](Intellectus_Ethical_Understanding_Architecture.md#interfaces). The booking gives mobile readers the first slot. The van record gives a noon pickup. All causal rules, conditions and ranges are declared assumptions for this experiment. Neither record establishes backup authorization or a rule for retaining capacity.

| Missing information | How the test handles it |
|---|---|
| When capacity is committed | Activate exactly one consumption rule per calculation. Keep both calculations if the rule is unknown. |
| Whether the backup is authorized | Include the backup as an enabling dependency only when authorized. Try both answers if unknown. |
| How long pickup is delayed | Add each allowed whole minute from 0 through 2 to noon. |
| How many slots exist initially | Start with 1 or 2 slots before applying consumption. |

In the [case inputs](ArchitectureRepository/evidence/wbs-3.2/cases.json), `null` explicitly marks an unknown value. An omitted field is an input error. For each case, the evaluator tries every permitted combination, runs the archived 3.1 graph rules and retains the inputs, active dependencies and resulting node values together.

## Completion evidence {#completion}

All 11 cases matched the [expected outcomes](ArchitectureRepository/evidence/wbs-3.2/expected.json) across 42 calculations. Each answer lists the calculation count, then the possible values for release, dispatch, notice, remaining slots and scheduled pickup minute.

| Case | Observed result |
|---|---|
| Unknown authorization, primary unavailable | With permission the backup can dispatch and consume the slot. Without it the parcel stays at the desk. |
| Primary available | All four combinations of authorization and commitment rule leave zero slots. Both questions remain unanswered, but neither changes this result. |
| Wait range | Scheduled pickup can be 12:00, 12:01 or 12:02. |
| Combined | Two rules, two authorization states, three waits and two starting capacities give 24 calculations. Between zero and two slots remain. |

The [18 controls](ArchitectureRepository/evidence/wbs-3.2/controls.txt) include altered source text, a false claim of observation, a missing dependency record, duplicate models, invalid units and an impossible time. A separate check recomputes the joint outcomes of all 24 combined calculations. For example, with dispatch stopped, a slot is held only if the backup is authorized and the release rule applies.

## Limits

These are possibilities under two specified models. Counting how often an outcome appears gives no estimate of its probability. Use the joint traces to see which values can occur together. The model only explores gaps that someone has identified. A scheduled pickup is no guarantee that readers receive service.

## Run on another machine {#replay}

Download the [WBS 3.2 v1 test archive](ArchitectureRepository/evidence/wbs-3.2/wbs-3.2-v1.zip). Compare its SHA-256 with `Get-FileHash wbs-3.2-v1.zip` on Windows or `shasum -a 256 wbs-3.2-v1.zip` on macOS.

```
a20a735e72d57a0bed5369804772d97a7680ee6b114978d37abd73fc2ea64bdb
```

Extract into an empty folder and open a terminal there. Use Python 3.10 or later with the standard library. The recorded run used Python 3.14.2 on Windows. All inputs and the 3.1 evaluator are included for offline use.

```
python verify.py
python test_uncertainty.py -v
python verify.py "unknown hold" > hold.txt
python verify.py "primary available" > primary.txt
```

Expect `PASS WBS 3.2`, 11 cases, 42 evaluations and 18 passing controls. The verifier checks file hashes, recomputes the cases and compares every trace with the archived run. In hold.txt look for both 0 and 1 under remaining. In primary.txt all four calculations should leave 0. Keep both files, command output, Python version, operating system and archive hash with any discrepancies.
