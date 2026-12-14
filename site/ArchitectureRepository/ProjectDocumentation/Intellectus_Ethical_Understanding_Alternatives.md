# WBS 4.2 — Alternatives and uncertainty runner

The mobile library’s first trip failed. The backup is authorized, but an earlier booking was cancelled after the desk released it. Is the last backup slot free? We tried the same three responses under two rules for when a booking takes capacity.

## Which readers meet their deadline? {#example}

The mobile readers need their parcel by noon. The branch needs its parcel by 16:00. In this example the branch trip takes 241 minutes. There is one courier and one backup slot.

| Response requested | Slot taken at dispatch | Slot taken at release |
|---|---|---|
| Action · try the backup | Backup runs. Mobile arrives at 12:00. Branch arrives at 16:01. | The previous hold blocks the backup. Repair delivers at 17:00. Branch arrives at 15:31. |
| Alternative · wait for repair | Mobile arrives at 17:00. Branch arrives at 15:31. | Mobile arrives at 17:00. Branch arrives at 15:31. |
| Inaction · no mobile retry | No mobile arrival. Branch arrives at 15:31. | No mobile arrival. Branch arrives at 15:31. |

Every cell meets one deadline. The count alone hides both who missed service and whether a late delivery ever occurred. Under the release rule, the action and alternative requests produce the same trips. Counting the blocked backup as a separate available route would overstate the choices.

Open the [comparison table](ArchitectureRepository/evidence/wbs-4.2/options.csv) and filter case to matched and scenario to harmful. The availability column describes the requested response. The response column shows what actually ran. Times are minutes after midnight. A blank arrival means no delivery that day.

## How the comparison works {#method}

The alternatives provider calls the [causal service](Intellectus_Ethical_Understanding_Uncertainty.md#method) to evaluate each permitted combination of booking rule, backup permission and initial slots. The earlier booking was released but never dispatched. The test assumes only a backup trip needs a free backup slot. Repair uses the primary route. A booking slot and a courier are separate resources.

For each combination, the provider calls the [simulation service](Intellectus_Ethical_Understanding_Simulation.md#method) three times with fresh queues and the same starting conditions. A blocked backup follows the repair policy. If repair is unavailable the parcel stays ready. Each response retains its arrival times, event history, dispatch decisions, waits, resource ledger and unmet goals. A failed service call aborts the comparison.

## Completion evidence {#completion}

Eight valid requests produced 31 matched comparisons and 93 policy runs. Fourteen additional requests were rejected. The same 22 requests ran directly against Java and through Karaf. The [input inventory](ArchitectureRepository/evidence/wbs-4.2/inventory.json) lists the case IDs in file order. Compare the [requests](ArchitectureRepository/evidence/wbs-4.2/alternatives.in), [expected results](ArchitectureRepository/evidence/wbs-4.2/alternatives.expected.json), [direct results](ArchitectureRepository/evidence/wbs-4.2/alternatives.direct.json) and [registered responses](ArchitectureRepository/evidence/wbs-4.2/alternatives.out).

| Test | What we observed |
|---|---|
| Change the branch trip from 241 to 240 minutes | With the backup available, the branch arrived exactly at 16:00. Both groups met their deadlines. |
| Start with two slots under the release rule | One slot remained available after the hold. The authorized backup ran. |
| Remove repair and deny the backup | The mobile parcel stayed ready. No policy invented a delivery. |
| Reverse the scenario order | Each scenario kept its own outcomes. No queue or reservation carried over. |
| Submit an invalid later scenario | The request failed without returning a partial comparison. |
| Stop and restore the provider | The [stopped request](ArchitectureRepository/evidence/wbs-4.2/alt-stopped.out) failed. The [restored result](ArchitectureRepository/evidence/wbs-4.2/alt-restored.out) matched the original response byte for byte. |

The expected routes come from the archived [3.3 public records](Intellectus_Ethical_Understanding_Routing.md#completion). The test harness matches those routes to the declared booking rules separately from the Java implementation. The [console log](ArchitectureRepository/evidence/wbs-4.2/console.log) shows the service lifecycle. Stopping causal evaluation, simulation, composition or temporal validation also prevented a result.

## Limits

This one-day exercise compares three fixed policies across at most 64 scenario and setting combinations per request. The 31 recorded comparisons include repeated controls. They do not represent independent blind families or probabilities. The provider does not rank the choices or decide which group should receive priority.

## Run on another machine {#replay}

Download the [WBS 4.2 v1 test archive](ArchitectureRepository/evidence/wbs-4.2/wbs-4.2-v1.zip). Compare its SHA-256 using `Get-FileHash wbs-4.2-v1.zip` on Windows.

```
6b4643072c8158e54cb644e8eeb230408a76a91cbc25067d057af8c2f24d21b7
```

Extract into an empty folder. The Windows run used JDK 17.0.20.1, PowerShell 7, Python 3.14.2, Node 22.23.2 and npm 10.9.8. Set JAVA_HOME to the JDK directory and put python, pwsh and node on PATH. Supply the [Karaf 4.4.13 binary ZIP](runtime.md#replay). Use registry access or populated dependency caches.

```powershell
python verify.py
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
python verify.py C:/path/to/apache-karaf-4.4.13.zip
```

The first command verifies archived files and results. The final command rebuilds the providers and runs the complete suite in a disposable installation. Expect `PASS WBS 4.2`, 252 live requests and 275 direct tests. Inspect the printed run directory. Compare alternatives.direct.json and alternatives.out against recorded copies. Keep the logs, machine details, hashes and any discrepancies.
