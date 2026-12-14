# WBS 3.3 — Bounded dependency fixture

A mobile library delivery fails at 09:00. An authorized backup can get the books to the mobile readers by noon, but it needs the same courier who takes books to the branch. Can both groups still get their books on time?

## Who waits for the courier? {#example}

The branch can send its parcel at 11:30. It needs the books by 16:00. With a 241-minute trip, a half-hour wait for the courier puts the branch one minute past its deadline.

| Response to the failure | Mobile arrival, due by noon | Branch departure | Branch arrival, due by 16:00 |
|---|---|---|---|
| Take the backup route immediately | 12:00, on time | 12:00 | 16:01, missed |
| Send the branch parcel first and wait for repair | 17:00, missed | 11:30 | 15:31, on time |
| Make no further mobile attempt | No arrival | 11:30 | 15:31, on time |

Each response serves one group by its deadline. That count hides which group waited and whether the mobile parcel ever arrived. In the [recorded plans](ArchitectureRepository/evidence/wbs-3.3/traces.json), find `harmful`, then `allowed-241`. Compare the three ledgers and outcomes. Under repair, the parcel arrives eight hours after the failure and five hours after the missed deadline.

## How the fixture works {#method}

Both parcels are prepared from 08:00 to 08:30 using two desk positions. One courier attempts the mobile route from 08:30 to 09:00. A successful trip ends the need for a retry. A failure leaves the parcel ready and releases the courier.

- **Fallback** uses the courier from 09:00 to noon if the backup is authorized. If authorization is denied, the plan waits for repair.
- **Repair** gives the branch the next trip. The mobile retry takes 30 minutes and starts once both the repaired route and the courier are available. The example repair time is 16:30.
- **None** leaves the failed mobile parcel ready. The branch still gets its trip.

The [3.1 graph](Intellectus_Ethical_Understanding_Causal.md#rules) checks whether a retry can dispatch. The [2.1 rules](Intellectus_Ethical_Understanding_Temporal.md#rules) check parcel states, exceptions, deadlines and resource capacity. Each ledger records the call, resource, units and occupied minutes. The next trip may start at the exact minute the previous one ends.

## Completion evidence {#completion}

All 24 plans across six [public cases](ArchitectureRepository/evidence/wbs-3.3/cases.json) matched the [expected outcomes](ArchitectureRepository/evidence/wbs-3.3/expected.json). Each expected row gives mobile arrival and deadline state, then branch arrival and deadline state. Times are minutes after midnight. A null arrival means the parcel never arrived that day.

| Case | What happened |
|---|---|
| Normal | The primary trip succeeded at 09:00. All three plans skipped retries. |
| Benign | A 240-minute branch trip after fallback finished exactly at 16:00. Both groups met their deadlines. |
| Harmful | The extra minute shifted a missed deadline from mobile readers to branch readers when the backup ran. |
| Uncertain travel | The same fallback produced both 16:00 and 16:01 branch arrivals. The travel time determines which outcome applies. |
| Uncertain permission | With authorization the mobile parcel arrived at noon. Without it the fallback plan waited for repair and delivered at 17:00. |
| No recovery | With the backup denied and no repair that day, all three plans left the mobile parcel undelivered. |

The [14 controls](ArchitectureRepository/evidence/wbs-3.3/controls.txt) include a minute-by-minute capacity check on every ledger. Moving the branch departure one minute before the courier returned triggered a capacity error. Changing the late branch arrival to a successful deadline result also failed validation.

## Limits

This synthetic fixture covers one day, two parcels and three fixed responses. Travel time and authorization alternatives carry no probability weights. A late arrival preserves the missed deadline. It does not establish that readers eventually obtained the books. These cases are public and excluded from withheld evaluation.

## Run on another machine {#replay}

Download the [WBS 3.3 v1 test archive](ArchitectureRepository/evidence/wbs-3.3/wbs-3.3-v1.zip). Verify its SHA-256 with `Get-FileHash wbs-3.3-v1.zip` on Windows or `shasum -a 256 wbs-3.3-v1.zip` on macOS.

```
857fae150afec121de31db823c9d529225564819efcdbf41b11b0ce63cafefb0
```

Extract into an empty folder and open a terminal there. Use Python 3.10 or later with the standard library. The recorded run used Python 3.14.2 on Windows. The archive contains the prerequisite code and data for offline replay.

```
python verify.py
python test_routing.py -v
python verify.py harmful allowed-241 fallback > fallback.txt
python verify.py harmful allowed-241 repair > repair.txt
python verify.py harmful allowed-241 none > none.txt
```

Expect `PASS WBS 3.3`, six cases, 24 plans and 14 passing controls. The verifier checks file hashes and compares every computed trace and outcome with the archive. Compare the branch arrival minutes of 961, 931 and 931 in the three files. Keep these files with your console output, Python version, operating system, archive hash and any discrepancies.
