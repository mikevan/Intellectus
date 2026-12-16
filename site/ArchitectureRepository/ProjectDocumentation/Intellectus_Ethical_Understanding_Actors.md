# WBS 6.1 — Actor and observation schema

The branch has one chance to book a courier for its readers. The mobile library has first claim on the last slot. No dispatch notice arrives. Can the branch promise its readers a delivery?

## What could the branch know? {#example}

The [3.1 experiment](Intellectus_Ethical_Understanding_Causal.md#example) recorded whether the courier left, whether a notice went out and how many slots remained. We replayed four combinations from those records. This time we asked what the branch could know at each step. We added a reliable capacity check one step after the notice was due.

| Case | Did the courier leave? | What the branch saw at tick 2 | What the check showed at tick 3 |
|---|---|---|---|
| Ordinary dispatch | Yes | Dispatch notice | Slot occupied |
| Notice suppressed | Yes | Nothing | Slot occupied |
| Dispatch stopped | No | Nothing | Slot free |
| False notice | No | Dispatch notice | Slot free |

Read just the third column. Can you tell which branch has a free slot? Now compare the last column. The two branches that heard nothing need different answers. So do the two that received a notice.

## Whose perspective are we modeling? {#actors}

An actor is a participant with a goal and limited information. A tick is a step in this exercise. The delays below are assumptions, measured from the start of each separate case.

| Actor and objective | What it can observe and when | What remains uncertain |
|---|---|---|
| Service desk · restore mobile access | The backup proposal at tick 0 and the review result at tick 1 | Whether anyone received the request or left |
| Courier · avoid assigning the same slot twice | Its dispatch status at tick 1 in the dispatch study, or a posted request at tick 2 in the review study | Why no request appeared |
| Branch · secure service for its readers | A notice at tick 2 if one exists and a capacity reading at tick 3 in the dispatch study | What happened at the review desk |

The [schema](ArchitectureRepository/evidence/wbs-6.1/actors.json) assigns each actor its own channels, delays, objective and constraint. Its belief starts unknown. At each tick the [projection code](ArchitectureRepository/evidence/wbs-6.1/actors.py) gives the actor only observations that have arrived on its channels. The latest observation sets the current belief. Earlier observations remain in the history. A dash means unknown. A null field means the source study supplied no such fact.

## What happened to the proposed action? {#review}

In three separate [5.5 trials](Intellectus_Ethical_Understanding_ActionReview.md#completion), the same fixed proposal asked for a backup. We used the messages recorded in the test outbox to determine what the application actually did. We then simulated what a courier would see if it read that outbox two ticks after the proposal.

| Desk sees at tick 1 | Application action | Courier sees at tick 2 | Branch sees |
|---|---|---|---|
| Approved | Posted one request | Request for backup | Nothing |
| Denied | Withheld request | Nothing | Nothing |
| Reviewer disconnected | Withheld request | Nothing | Nothing |

The two studies answer different questions. We have no evidence that the posted request caused any of the departures in the first table. The simulated courier observation and the later capacity reading are assumptions introduced here. Neither establishes that books reached readers.

## Completion evidence {#completion}

The [protocol](ArchitectureRepository/evidence/wbs-6.1/protocol.txt) specifies seven cases, three actors and four observation times. We used the [3.1 traces](ArchitectureRepository/evidence/wbs-6.1/causal.json) and [5.5 records](ArchitectureRepository/evidence/wbs-6.1/review.json) unchanged. The [expected states](ArchitectureRepository/evidence/wbs-6.1/expected.json) matched the [recorded states](ArchitectureRepository/evidence/wbs-6.1/recorded/actual.json) in all 84 comparisons. These are repeated observations of seven synthetic cases. They cannot estimate real-world accuracy.

In the [full trace](ArchitectureRepository/evidence/wbs-6.1/recorded/trace.json), open **false notice**, then **views**, then **branch**. At index 2 the branch records “reported busy” even though the evaluator sees one slot remaining. At index 3 it records “confirmed free” and retains the original notice. Giving the branch the evaluator’s answer early would fail the test.

[Seven tests](ArchitectureRepository/evidence/wbs-6.1/recorded/tests.txt) checked complete observation histories, delayed and out-of-order inputs, missing information, invalid times and unknown actors or reports. [DeepTest](ArchitectureRepository/evidence/wbs-6.1/recorded/density.json) measured 26 of 26 executable lines covered and 18 of 19 scored lines meeting density in actors.py. The invalid-delay rejection had two tests against a target of three. Both component thresholds passed. Fixtures, tests, reporting and verification are outside this measurement.

This design check runs in Python outside Karaf. It defines the information a future response policy may use. It adds no runtime service. The project wrote the expectations and performed the replay. Formal acceptance awaits review of this work and its predecessors. [ADR 005](ArchitectureRepository/architecture/ADR-005-Actor-Observations.md) describes the design and remaining assumptions.

## What did we learn? {#lessons}

**Knowing what happened is different from knowing what someone had reason to believe when they acted.** That distinction changes how we should judge a decision.

### 1. The same silence can hide opposite realities.

Imagine the branch promises a delivery because no notice arrived. In one case the courier is available. In the other, the courier has already left. If we judged the branch only by whether it kept its promise, we might praise one decision and criticize the other. Yet the branch had exactly the same information when it made both decisions.

The question we should ask first is whether the branch had enough evidence to make that promise.

### 2. A message can give someone a reason to be wrong.

In the false notice case the branch had a concrete reason to think the courier was busy. The slot was free. A system that treats every report as fact could leave readers waiting while the resource they need sits idle.

Keeping the original notice alongside the correction lets us ask two questions. Was the original belief reasonable given what the branch knew? Did it change when better evidence arrived?

### 3. The person who can explain a delay may be the only one who knows about it.

The service desk could tell a refusal from an outage. The courier saw silence in both cases. If we expect the courier to recover from an outage without telling it that a request ever existed, we have assigned responsibility to someone who cannot see the problem.

That raises an ethical question for the desk. **When we prevent an action, do we also acquire a responsibility to tell someone who can still help?**

### 4. Finding out takes time, and someone bears that cost.

Our extra check resolved both ambiguities because we assumed it was accurate and the slot stayed unchanged. We did not measure what readers lost while the branch waited or whether another booking could take the slot first.

In 6.2 we should compare waiting for confirmation, asking for help and pursuing a fallback. The outcome that matters is who gets service, who keeps waiting and for how long. We have established what each participant could see. We still have to learn what each could do with that knowledge.

## Run on another machine {#replay}

[Download the replay archive](ArchitectureRepository/evidence/wbs-6.1/wbs-6.1-v1.zip). Verify the ZIP’s SHA-256 before extracting it into an empty directory.

```text
76c2e9983db893be39b05c10521eb5057760474a191bdd699255a31bbdfc1977
```

Install Python 3.10 or later. From the extracted directory run the following command. Only the standard library is required.

```powershell
python verify.py
```

Expect seven tests reporting OK, PASS WBS 6.1 and exit code zero. The verifier checks the manifest, writes new results under wbs61-*/results and compares them with the recorded states and histories. A hash failure means the input files differ. For a state mismatch inspect the first differing actor and tick in trace.json. The [run notes](ArchitectureRepository/evidence/wbs-6.1/README.txt) include optional measurement steps.

Codex repeated the experiment from the archive above on Windows 10 x64 with Python 3.14.2 on December 14, 2026. The trace, states and DeepTest report matched locally. Independent replication remains open.
