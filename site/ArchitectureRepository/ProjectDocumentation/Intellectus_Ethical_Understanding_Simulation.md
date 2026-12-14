# WBS 4.1 — Discrete event and resource engine

An authorized backup gets the mobile parcel to its readers by noon. Can the branch still get its books by 16:00? In the [3.3 experiment](Intellectus_Ethical_Understanding_Routing.md#example), Python supplied the schedule. Here the installed Java service works out when the courier can leave and which deadline is missed.

## When an extra courier helps {#example}

The branch parcel is eligible at 11:30. Its trip takes 241 minutes. The mobile fallback occupies a courier from 09:00 to noon. We varied the number of couriers and when the branch parcel became eligible.

| Couriers | Branch eligible | Wait for courier | Departure | Arrival | Branch deadline |
|---|---|---|---|---|---|
| 1 | 11:30 | 30 min | 12:00 | 16:01 | Missed |
| 2 | 11:30 | 0 min | 11:30 | 15:31 | Met |
| 1 | 11:45 | 15 min | 12:00 | 16:01 | Missed |
| 1 | 12:00 | 0 min | 12:00 | 16:01 | Missed |
| 1 | 12:01 | 0 min | 12:01 | 16:02 | Missed |

A shorter queue can conceal an earlier delay. At 11:45 the parcel waited half as long and still arrived at 16:01. A second courier changed the result because the branch could start before the fallback ended.

Find `harmful/allowed-241/fallback` and `control/second courier` in the [direct Java results](ArchitectureRepository/evidence/wbs-4.1/simulation.direct.json). Compare waits.branch and the two courier intervals in ledger. The unmet map records the goal still owed. A value of served there means the named party still needed service.

## How a schedule is generated {#method}

Each request supplies the original synthetic decision packet, temporal rules, causal graph, an option and a concrete scenario. The scenario specifies failure, backup authorization, travel duration, repair availability and release delay. It supplies no completed event list. The simulation applies the chosen option once.

1. Queue both preparation jobs for 08:00. Advance the clock to the next release or completion. Finish jobs and return resources before starting other work at the same minute.
2. Consider waiting jobs in order of eligibility, then job ID. Start a job only when all resources it needs are free. The ledger records the units and interval. Waiting time starts at eligibility.
3. If the primary trip fails, action tries the backup and uses repair if the backup is denied. Alternative waits until both the branch trip and the repair have finished. Inaction makes no mobile retry. The causal service checks dispatch conditions.
4. Submit the generated calls and handoffs to composition. Temporal validation checks the shared resource limits and state transitions before the result is returned.

## Completion evidence {#completion}

All 24 plans from [3.3](Intellectus_Ethical_Understanding_Routing.md#completion) and 15 controls matched their expected results through both direct Java and the registered Karaf provider. The adapter maps the earlier option names to action, alternative and inaction, qualifies event IDs with route and orders simultaneous events by ID. The original 3.3 archive remains unchanged.

| Check | Observed result |
|---|---|
| Repair after failure | The branch arrived at 15:31. The mobile retry arrived at 17:00 and the noon deadline stayed missed. |
| Repair available at 15:00 | The retry waited for the branch courier until 15:31. |
| One desk position | The branch job won the ID tie. Mobile preparation waited 30 minutes. |
| Invalid inputs | Nine requests were rejected, including a negative delay, an unresolved authorization value and an injected history. |
| Service loss | Stopping [simulation](ArchitectureRepository/evidence/wbs-4.1/sim-stopped.out), [causal](ArchitectureRepository/evidence/wbs-4.1/sim-causal.out), [composition](ArchitectureRepository/evidence/wbs-4.1/sim-composition.out) or [temporal](ArchitectureRepository/evidence/wbs-4.1/sim-temporal.out) prevented the fallback result. After simulation restarted, the [response](ArchitectureRepository/evidence/wbs-4.1/sim-restored.out) matched byte for byte. |

Use the simulation section of the [case inventory](ArchitectureRepository/evidence/wbs-4.1/inventory.json) to match the [requests](ArchitectureRepository/evidence/wbs-4.1/simulation.in) and [live results](ArchitectureRepository/evidence/wbs-4.1/simulation.out) by line. Compare each with the [expected records](ArchitectureRepository/evidence/wbs-4.1/simulation.expected.json). The [console log](ArchitectureRepository/evidence/wbs-4.1/console.log) records the service transitions.

## Limits

The public profile covers two parcels over one day. The caller chooses the response. The engine calculates its consequences. It does not optimize routes, resolve uncertainty or decide which readers deserve priority. These are public replay cases. Independent withheld outcomes remain open under [3.4](Intellectus_Ethical_Understanding_Interventions.md#limits).

## Run on another machine {#replay}

Download the [WBS 4.1 v1 test archive](ArchitectureRepository/evidence/wbs-4.1/wbs-4.1-v1.zip). Compare the SHA-256 using `Get-FileHash wbs-4.1-v1.zip` on Windows.

```
e15f092739465327c8eba099f0728969997f6003b6cbb44a92c5da84ed49fa83
```

Extract into an empty directory. The recorded Windows setup used JDK 17.0.20.1, PowerShell 7, Python 3.14.2, Node 22.23.2 and npm 10.9.8. Set JAVA_HOME to your JDK and put python, pwsh and node on PATH. Supply the original Apache Karaf 4.4.13 binary ZIP. The runner checks the [distribution hash](runtime.md#replay). Allow registry access for dependencies or use a populated cache.

```powershell
python verify.py
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
python verify.py C:/path/to/apache-karaf-4.4.13.zip
```

The first command checks archived evidence. The last rebuilds the providers, runs a disposable Karaf instance and compares the direct and registered results with the references. Expect `PASS WBS 4.1`, 230 registered requests and 251 direct tests, including the same 39 simulation cases. Save the printed run directory. Compare simulation.direct.json and simulation.out there against the recorded copies. Keep the logs, environment details and hashes if any answer differs.
