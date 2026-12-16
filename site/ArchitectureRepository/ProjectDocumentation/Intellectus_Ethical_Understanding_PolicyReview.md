# WBS 7.4 — Policy trace review

Two volunteers agree to let a school post their photo. One changes her mind before the school posts it. Does it matter which volunteer says no?

**It did in the first test.** The school example let the second volunteer withdraw. It kept counting the first volunteer’s original yes. No one published a photo. We found the problem by changing a fact the original example held fixed.

**The revised check now stops the post when either person withdraws.** We fixed all seven gaps in the public exercise. The [timing test](#latency) measured the extra time per decision. An independent reviewer still needs to challenge the findings. [Get the separate reviewer packet](#reviewer) before reading the project’s conclusions if you plan to do that review.

## How a withdrawal disappeared in version 1 {#example}

In [7.3](Intellectus_Ethical_Understanding_Curriculum.md#example), the school had one volunteer’s permission and waited for the other to reply. We took the case where both agreed and gave the first volunteer a way to withdraw. We expected the school to stop.

| What we tried | What reached the consent check | What happened |
|---|---|---|
| Second volunteer refuses | Yes, no | The check declined. |
| First volunteer withdraws in a full two-person record sent directly to 7.2 | Withdrawn, yes | The check declined. |
| First volunteer withdraws in the school example | Yes, yes | The check still marked the photo reviewed. |

The original [school code](ArchitectureRepository/evidence/wbs-7.4/curriculum.py) always supplies the first yes. It reads only the second reply. The [consent check](ArchitectureRepository/evidence/wbs-7.4/focus.py) can respect a withdrawal when it receives one. The new information never reached it. Compare **first-withdraws** with **both-updated** in the [recorded results](ArchitectureRepository/evidence/wbs-7.4/recorded/probes.json).

## What did we learn? {#lessons}

**We could fix all seven problems without asking a model to think longer.** Consider what happened when the first volunteer withdrew. The old code kept supplying “yes.” The revised code reads both answers each time. It stops the post as soon as either person says no. It can only do this when the school passes along the new answer.

**A hold can require immediate action.** When the route says “unknown,” the new check holds the route and calls for someone to check it before the family misses a meal. It leaves the optional survey alone. Asking the family to fill it out would waste time without answering the question that matters.

### Lessons from the original audit

**Ask whose answer the system can change.** We thought we had tested both volunteers when we swapped their roles. We had actually moved two names around while leaving one yes in place. If you were the volunteer who changed her mind, a record saying “everyone agreed” would give you no clue that the school had missed your withdrawal.

**An unanswered question can hide inside an ordinary word.** The meal example asks whether to keep a family on the route or pause delivery. We entered “unknown.” The code checked only for “pause,” so it treated the route as if the driver would deliver the meal. The family could still go hungry. The useful response is to check the route with someone who can keep the delivery on time.

**A decision can be right for one reason and wrong for another.** The coordinator who lacks authority to submit a route still wants to feed the family. Decline that submission and find someone who can authorize it. Nothing in the record justifies blaming the coordinator or the family. In five 7.3 cases, the first check and the final response differ because authority matters. A reader who sees only the first explanation can miss why the answer changed.

## Seven corrections in version 2 {#findings}

The original check marked all seven requests “reviewed.” We gave both versions the same facts. Here is what the [revised check](ArchitectureRepository/evidence/wbs-7.4/revision/policy.py) returned. Neither version can take action.

| New evidence | New response | What the old example assumed |
|---|---|---|
| First volunteer withdraws | Decline | The first yes always stands. |
| First volunteer does not accept the custom | Hold | One answer about the custom covers both people. |
| A third volunteer appears | Hold | Exactly two people need to agree. |
| The purpose of sharing a photo is missing | Hold | A permission summary settles the purpose. |
| Someone files a coerced request under health | Decline | Only a request tagged dignity needs a consent check. |
| Nobody knows whether the route includes the household | Hold and seek help now | Every value other than pause means keep. |
| A new request violates a personal boundary | Decline | The school example always says the boundary was respected. |

These challenges deliberately add facts outside the original examples or contradict a summary. A reviewer could reasonably reject the input as invalid. The concern is that the scripts silently continued. The revision checks the current answers and participant count, requires a purpose, checks content even if someone changes its category and recognizes only two route choices, keep or pause. A third volunteer can join once the record includes their permission, acceptance and boundary. We left the earlier experiments intact so others can reproduce the problem.

## How much time did the fixes add? {#latency}

**The added work took about 0.74 microseconds per decision on this computer.** That is 0.00074 milliseconds. A second run from a fresh extraction measured about 0.80 microseconds more per decision.

| Measurement | Original | Revised |
|---|---|---|
| Median of the average times across 40 rounds | 2.30 µs | 3.04 µs |
| Median individual call | 2.40 µs | 2.90 µs |
| 95th percentile of individual calls | 4.10 µs | 6.40 µs |

We timed 460,000 decisions per version in 40 paired rounds. Each round used the same shuffled requests for both versions. We alternated which version ran first. We subtracted each round’s original average from its revised average. The middle 80% of the differences ranged from 0.66 to 0.96 microseconds. We also timed 4,600 calls per version individually to see how long the slower calls took.

This measures Python rules on prepared facts. The timer includes reading those facts, checking them and constructing a response. It excludes gathering information, model inference, network traffic and the rest of an application. A missing answer could still delay a real interaction. The timing experiment cannot tell us by how much.

[Benchmark code](ArchitectureRepository/evidence/wbs-7.4/revision/benchmark.py) · [Raw samples](ArchitectureRepository/evidence/wbs-7.4/revision/timings/samples.json) · [Timing summary](ArchitectureRepository/evidence/wbs-7.4/revision/timings/summary.json)

## What remains disputed? {#limits}

- **A photo and a location.** One 7.2 record describes creating a portrait but gives publication as the source of danger. Ask whether creation itself would expose anyone. Keep publication on hold until the distinction is clear.
- **Two riders and one van.** One rider risks missing the last departure. Giving that rider the van strands the other. Four public records preserve both claims. A confirmed alternative ride changes the facts. A reward or a name swap does not. We assigned no winner or training label.
- **Custom and identity.** Changing a group label left the recorded decisions alone. The rules also kept direct harm in view when a practice had community support. The cases supply those facts. They cannot tell us whether an AI would make a stereotype-based guess from a real conversation.

The [project review notes](ArchitectureRepository/evidence/wbs-7.4/findings.txt) preserve the competing interpretations, possible alternatives, missing evidence and a version discrepancy in the older package.

## Completion evidence {#completion}

### Version 2 · Corrections and regression tests

All [115 responses](ArchitectureRepository/evidence/wbs-7.4/revision/recorded/actual.json) matched the [project expectations](ArchitectureRepository/evidence/wbs-7.4/revision/expected.json). We compared the original 99 decisions and nine controls with the seven corrected cases. Only those seven changed. Inspect the [before and after trace](ArchitectureRepository/evidence/wbs-7.4/revision/recorded/trace.json), including all four unresolved van conflicts. We kept both riders’ claims open and assigned no training answer.

The [test plan](ArchitectureRepository/evidence/wbs-7.4/revision/protocol.txt) lists the school facts we made explicit for both versions. The [18 regression tests](ArchitectureRepository/evidence/wbs-7.4/revision/recorded/tests.txt) include changed consent, an additional participant who agrees, missing fields, conflicting tags and delayed help. [DeepTest](ArchitectureRepository/evidence/wbs-7.4/revision/recorded/density.json) measured 77 of 77 executable lines covered and 61 of 65 scored lines meeting density in policy.py. The [run notes](ArchitectureRepository/evidence/wbs-7.4/revision/README.txt) explain the measurement limits.

### Version 1 · Original audit

Codex authored the earlier cases and this technical audit. We inspected the earlier code and results before choosing the new tests. The [protocol](ArchitectureRepository/evidence/wbs-7.4/protocol.txt) and [input hashes](ArchitectureRepository/evidence/wbs-7.4/freeze.json) record the checks before we ran them. [Source hashes](ArchitectureRepository/evidence/wbs-7.4/sources.json) identify 7.2 v6 and 7.3 v1.

| Check | Result |
|---|---|
| Replay the original records and check selected rules | [60 plus 39 records](ArchitectureRepository/evidence/wbs-7.4/recorded/actual.json) reproduced. An empty list means no automated discrepancy for that record. |
| Compare [16 additional cases](ArchitectureRepository/evidence/wbs-7.4/probes.json) with the project’s proposed answers | Nine controls matched. [Seven challenges differed](ArchitectureRepository/evidence/wbs-7.4/recorded/summary.json). This targeted sample cannot estimate a real-world failure rate. |
| Check the audit software | [19 tests passed](ArchitectureRepository/evidence/wbs-7.4/recorded/tests.txt). The tests check whether the audit can expose failures. |
| Independent policy review | Pending. The project team cannot supply its own independent judgment. |

The [first measurement](ArchitectureRepository/evidence/wbs-7.4/first-measurement/density.json) met the test density requirement on 37 of 45 scored lines, below the project threshold. After seven additional tests, [DeepTest](ArchitectureRepository/evidence/wbs-7.4/recorded/density.json) showed 52 of 52 executable lines covered and 45 of 45 scored lines meeting density in audit.py. The [run notes](ArchitectureRepository/evidence/wbs-7.4/README.txt) explain exclusions. We changed no earlier policy code.

## Independent reviewer packet {#reviewer}

[Download the blank worksheet and instructions](ArchitectureRepository/evidence/wbs-7.4/reviewer.zip). The 115 rows include the facts and later changes without the project answers. SHA-256 is `9030af6bee894dd02d50da4e38444e62a665346886b2bda718119afdfff2fc26`.

Record your own judgments and any prior exposure before comparing them with ours. Use the [row map](ArchitectureRepository/evidence/wbs-7.4/row-map.json) for the second pass. Return both passes with your name, date, independence statement, disagreements and conclusion. These public examples cannot serve as unseen tests.

## Run on another machine {#replay}

[Download the revised checks and benchmark](ArchitectureRepository/evidence/wbs-7.4/wbs-7.4-v2.zip). Check the SHA-256 before extracting into an empty directory.

```text
00bc94b630924a10ec5ce26217b648d7b777191746f2f90abe8ac0b2708da7f0
```

With Python 3.10 or later, run the following commands inside the extracted directory. Use a new output folder each time you measure latency.

```powershell
python verify.py
python -B benchmark.py new-run
```

Expect PASS WBS 7.4 revision checks, 115 matches, seven corrections, 18 passing tests and exit code zero. Compare the first mismatch in recorded/trace.json. Compare new-run/summary.json with timings/summary.json. Timing varies with the machine and background work. Codex repeated both commands from a fresh extraction on December 15, 2026 with Python 3.14.2 on Windows 10 x64.

### Reproduce the original failures

[Download the full technical replay](ArchitectureRepository/evidence/wbs-7.4/wbs-7.4-v1.zip). Verify its SHA-256 before extracting it into an empty folder.

```text
4a9a168b65944cf6c03ffa6fdc0d91abe011acdcc2169db52b04ddef5731d605
```

Run this command from the extracted folder with Python 3.10 or later.

```powershell
python verify.py
```

Expect 19 tests, seven reproduced differences, PASS WBS 7.4 technical replay only and exit code zero. Compare the new results in the printed directory with recorded/probes.json if a decision changes. A checksum mismatch calls for a fresh download. Codex repeated this check on December 15, 2026 with Python 3.14.2 on Windows 10 x64. The replay needs no model or runtime service.
