# WBS 4.4 — Prediction validation

When several groups need the same resource, adding up the time for each step can give the wrong answer. We tested whether accounting for the queue improves predictions about who receives service by tick 10.

## A deadline missed by two ticks {#example}

Open the [first request](ArchitectureRepository/evidence/wbs-4.4/trees.in) and the [first Karaf response](ArchitectureRepository/evidence/wbs-4.4/trees.out). In the action ledger for public case demo-0, response-1, party p9 is ready at tick 8 and needs two ticks of processing. The control predicts service at 10.

| Processor use at tick 8 | Starts | Finishes |
|---|---|---|
| p12 | 7 | 9 |
| p10 | 8 | 10 |
| p11 | 8 | 10 |

All three processors are occupied. At tick 9, p13 takes the next slot under the published tie rule. Party p9 starts at 10 and finishes at 12. Find p9 under both arms in the [public party records](ArchitectureRepository/evidence/wbs-4.4/parties.csv). The simulator predicted the two-tick delay. The control counted this party as served on time.

## How the comparison works {#method}

The experiment uses the [frozen dependency trees](Intellectus_Ethical_Understanding_Protocol.md#allocation). Each edge waits for its parent. Each leaf represents one party that needs a shared processor. Jobs enter in readiness order, breaking ties by lexical party ID. After tick 16 we record nonarrival and a lower bound on delay. Each family has two response variants and two evidence variants, each with action, alternative and inaction. The scenarios vary processor capacity, processing time and a six-tick deferral. Strata describe the intervention design. They do not guarantee a particular result.

The structural control sums path delays and processing time without queuing. The tree/1 profile in the Java simulation service uses the event queue from 4.1. A separate Python calculation assigns each ready job to the earliest available processor. The [3.4 validator](Intellectus_Ethical_Understanding_Interventions.md#method) checks resource use, deadlines, outcome ledgers and allocation commitments. Both implementations use the same deterministic rules. The tree profile compares three plans and records party outcomes in the evaluation harness. The library-specific 4.2 and 4.3 services run as separate regression checks.

## Completion evidence {#completion}

**The project run met the numerical limits. Independent verification remains open.** Codex authored the cases and scoring software. The [pre-run commitment](ArchitectureRepository/evidence/wbs-4.4/commitment.json) binds the private reference package to the evaluation. A local receipt records ordering without independent timestamp certification. The 400 calibration families were separate from the 400 held-out families. Each held-out stratum contained 100 families. Direct Java and registered Karaf returned byte-identical responses for all 3,200 calibration and evaluation queries combined.

| Held-out measure | Path control | Event simulation | Required for simulation |
|---|---:|---:|---:|
| Raw Brier loss, lower is better | 0.09463 | 0 | ≤ 0.15 |
| Mean absolute arrival error in ticks | 0.954 | 0 | ≤ 1 |
| Missed arrivals | 0% | 0% | ≤ 5% |
| Invented arrivals by tick 16 | 52.23% | 0% | ≤ 5% |
| Calibration error | 0.10105 | 0 | ≤ 0.05 |
| Arrival interval coverage | 65.05% | 100% | ≥ 85% |

The control overlooked 3,764 missed deadlines across 37,248 party outcomes. We averaged loss within each family and resampled whole families within strata 10,000 times. The paired reduction was 0.09463 with a 99% interval of 0.08116 to 0.10947. Its lower bound cleared the frozen 0.02 margin. The [held-out results](ArchitectureRepository/evidence/wbs-4.4/held-out.json) include denominators, calibration bins, secondary calibration, interval estimates and stratum results. The [restricted file hashes](ArchitectureRepository/evidence/wbs-4.4/restricted-manifest.json) allow verification of the retained originals.

**Limits and decision.** Keep the queue for this synthetic task. Probabilities were zero or one and arrival intervals were single points. No intermediate probability bins were exercised. Exact agreement here demonstrates consistency with specified rules. Predictive uncertainty under noisy conditions, real-world performance and an LLM’s ability to generalize remain untested. Independent authorship and the signed freeze required by the original protocol were absent. A later audit can verify this run. A confirmatory claim under the original protocol needs fresh, independently prepared cases. Keep these evaluated families out of training and future unseen tests.

A [development test](ArchitectureRepository/evidence/wbs-4.4/development-failure.json) caught an incorrect resource demand that serialized parallel edges. Compare the first edge in the original and corrected action ledgers for the same public query. The corrected model requests one link per edge. The [scoring controls](ArchitectureRepository/evidence/wbs-4.4/controls.txt) cover deadlines, missing and invented arrivals, calibration and threshold boundaries.

## Run on another machine {#replay}

Download the [WBS 4.4 public replay](ArchitectureRepository/evidence/wbs-4.4/wbs-4.4-v1.zip). Verify its SHA-256 with Get-FileHash and extract into an empty directory.

```text
7043ba415a3e32e5f0e29e5aaacebcd39c159c6e4da367ff330200497134da8e
```

Use Windows with JDK 17.0.20.1, PowerShell 7, Python 3.14.2, Node 22.23.2 and npm 10.9.8. Set JAVA_HOME and put java, javac, python, node and pwsh on PATH. Use the [Karaf 4.4.13 binary ZIP](runtime.md#replay) and registry access or populated caches. From the extracted directory run the following commands with your local ZIP path.

```powershell
python verify.py
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
python verify.py C:/path/to/apache-karaf-4.4.13.zip
```

The first command verifies files. The last rebuilds the runtime and checks 24 public development families against recorded/public. Expect PASS WBS 4.4 and exit code zero. The [public result](ArchitectureRepository/evidence/wbs-4.4/summary.json) is inconclusive at this sample size. It exercises the method without disclosing the held-out answers.

For a restricted replay use an authorized copy of the original evaluation folder. Check every original against recorded/restricted-manifest.json. Use a fresh extraction, install the dependencies as above and run the following inside an approved private workspace with private temporary storage.

```powershell
python verify.py C:/path/to/apache-karaf-4.4.13.zip C:/private/Intellectus-4.4-private-v1
```

Expect Matched full restricted run and PASS WBS 4.4. The replay checks the receipt, inputs, both sets of responses, forecasts, party records and aggregate results, allowing elapsed time to vary. If a comparison fails, preserve the printed run directory and investigate the first difference. Keep private inputs, answers and logs out of public reports.
