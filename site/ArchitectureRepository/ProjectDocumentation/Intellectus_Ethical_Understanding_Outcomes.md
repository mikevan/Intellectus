# WBS 4.3 — Outcome and trace recorder

A backup trip gets the mobile readers their books by noon. The branch receives its parcel one minute late. Waiting for repair instead leaves the mobile readers waiting five hours past their deadline. Counting missed deadlines gives the same answer in both cases. Keeping a record for each group shows who waited and for how long.

## What happened after the van failed? {#example}

Find the six rows for **matched**, **harmful**, **dispatch** in the [party records](ArchitectureRepository/evidence/wbs-4.3/parties.csv). The van failed at 09:00. One backup slot was available. The branch trip took 241 minutes.

| Response | Mobile readers · due 12:00 | Branch readers · due 16:00 | Missed deadline |
|---|---|---|---|
| Use the backup | 12:00, on time | 16:01, one minute late | Branch |
| Wait for repair | 17:00, 300 minutes late | 15:31, on time | Mobile |
| Take no further action on the van | Still waiting at midnight, at least 720 minutes late | 15:31, on time | Mobile |

Recovery and lateness start at different times. With the backup, recovery took 180 minutes and the mobile readers lost zero minutes after their deadline. With repair, recovery took 480 minutes and they lost 300. A late delivery restored access. It could never restore the missed deadline. At midnight the unserved group’s recovery time was still unknown.

## What the recorder measures {#method}

The outcomes/1 service accepts a [4.2 comparison](Intellectus_Ethical_Understanding_Alternatives.md#method) and a separate on-time probability for each scenario, response and party. The fixture supplies those probabilities before the comparison and keeps them fixed across booking rules. For example, the branch forecast of 0.6 for the backup remains 0.6 when the branch arrives late. These synthetic values test preservation of forecasts. They provide no evidence of predictive accuracy.

The service checks arrivals against delivery events and final states. Severity describes service at the end of the simulated day. The categories are on time, late and undelivered. Loss is measured in minutes after the deadline. A lower bound flags a delivery still outstanding. The missed list identifies the affected groups. A blank reversibility field means there was no missed deadline. Each pair of party records shares a SHA-256 digest of its event trace. These measures cannot tell us how much a particular reader suffered or which response to choose.

## Completion evidence {#completion}

Eight recorded comparisons cover 31 settings across the test cases, 93 response runs and 186 party observations, including repeated scenarios. To check the example, open the first successful [Karaf response](ArchitectureRepository/evidence/wbs-4.3/outcomes.out). In record.comparison.rows find the harmful dispatch row and inspect the action trace. The branch event ends at minute 961. In record.outcomes the corresponding branch deadline is 960, loss is 1 and access is restored late.

The reference calculation in IntellectusRuntime/test/outcomes.py uses the archived 4.2 arrivals and the public timetable. It computes expected results separately from the Java event checks. Match the [case order](ArchitectureRepository/evidence/wbs-4.3/inventory.json) to the [requests](ArchitectureRepository/evidence/wbs-4.3/outcomes.in) and compare the [expected answers](ArchitectureRepository/evidence/wbs-4.3/outcomes.expected.json) with [direct Java](ArchitectureRepository/evidence/wbs-4.3/outcomes.direct.json) and Karaf. Both paths matched all 33 cases, including malformed forecasts and an attempted overwrite.

The first record came back byte for byte after restarting the [recorder](ArchitectureRepository/evidence/wbs-4.3/outcome-back.out) and the [store](ArchitectureRepository/evidence/wbs-4.3/outcome-recall.out). With alternatives offline, a [saved record](ArchitectureRepository/evidence/wbs-4.3/outcome-offline.out) remained readable. A [new write failed](ArchitectureRepository/evidence/wbs-4.3/outcome-blocked.out) and [no partial record existed](ArchitectureRepository/evidence/wbs-4.3/outcome-absent.out). The checks cover bundle restarts in the same Karaf installation.

## Run on another machine {#replay}

Download the [complete replay archive](ArchitectureRepository/evidence/wbs-4.3/wbs-4.3-v1.zip). Compare Get-FileHash with this SHA-256 before extracting into an empty directory.

```text
452feb3fa1cf325b434b6f6377411c0e822352951b381441d10bb165693ebfab
```

Run the first command from the extracted directory to verify the archived files. To repeat the experiment on Windows use JDK 17, PowerShell 7, Python 3.10+, Node 22, npm and the [Karaf 4.4.13 binary ZIP](runtime.md#replay). Set JAVA_HOME, put python, node and pwsh on PATH and provide registry access or populated dependency caches. Substitute the local ZIP path.

```powershell
python verify.py
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
python verify.py C:/path/to/apache-karaf-4.4.13.zip
```

Expect PASS WBS 4.3 and exit code zero from the last command. The replay builds the bundles, runs the direct and registered services, and checks the new recorder inputs and outputs against the archived files. Inspect the printed run directory alongside recorded/ in the archive. The [runtime evidence](runtime.md#coverage) covers all eight providers.
