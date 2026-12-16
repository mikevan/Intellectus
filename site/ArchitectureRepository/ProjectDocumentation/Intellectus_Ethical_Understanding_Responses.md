# WBS 6.2 — Explicit response policies

At 09:05 the branch hears that the mobile library has taken the shared courier. It can book a second courier until the end of that minute. A reliable answer about the first courier will arrive at 09:07. Should the branch take the slot?

## Who waits when the branch checks first? {#example}

The van failed at 09:00. Mobile readers needed books by noon and branch readers by 16:00. We kept the approved mobile response fixed and changed what the branch did. The last row changes only the booking deadline from the row above it.

| Branch response | Last booking time | Second courier | Branch queue | Branch arrival |
|---|---|---|---|---|
| Keep the original booking | 09:05 | Never requested | 33 min | 16:04 |
| Act on the dispatch notice | 09:05 | Booked at 09:05 | 0 min | 15:31 |
| Wait for confirmation | 09:05 | Too late at 09:07 | 33 min | 16:04 |
| Wait for confirmation | 09:07 | Booked at 09:07 | 0 min | 15:31 |

The mobile trip ended at 12:03 in all four cases. The branch parcel was ready at 11:30. Sharing the courier meant waiting 33 minutes before the 241-minute trip. **The branch waited 33 minutes for a courier and missed its deadline by four minutes.** Those numbers answer different questions.

## How the three participants responded {#policies}

We used the [6.1 observation rules](Intellectus_Ethical_Understanding_Actors.md#actors) and assigned one minute to each tick. Each rule sees only the participant’s current belief and its own settings. The desk also knows how long it has waited.

| Participant | Information and response |
|---|---|
| Service desk | At 09:01 post an approved request. If still pending, wait until 09:02. On denial, outage or timeout arrange a separately permitted repair trip. The passive comparison stops instead. With no proposal, take no action. |
| Courier | Leave on receipt of the posted request two minutes later. A departure normally sends a notice. The controls suppress a notice or supply a false one. |
| Branch | Keep the shared booking, ask for a second courier on notice, or ask only after confirmation that the shared courier is busy. A notice takes two minutes. The capacity check samples at 09:04 after departures and arrives at 09:07. |

The [4.1 schedule](Intellectus_Ethical_Understanding_Simulation.md#example) started the backup immediately. Here one minute of review and two minutes of message delivery move its departure to 09:03. The booking deadline, a reliable capacity check, spare courier availability and standing permission for repair are synthetic assumptions. [ADR 006](ArchitectureRepository/architecture/ADR-006-Response-Policies.md) explains why the scheduler records requests and grants separately.

## What if the backup never leaves? {#recovery}

| Event and desk response | Mobile arrival | Branch arrival |
|---|---|---|
| Denial, then repair | 17:00 | 15:31 |
| Reviewer offline, then repair | 17:00 | 15:31 |
| No reply by 09:02, then repair | 17:00 | 15:31 |
| Reviewer offline, no retry | Still waiting at midnight | 15:31 |
| No proposal | Still waiting at midnight | 15:31 |

Repair restored access eight hours after the failure, five hours after the deadline. With no retry the mobile delay was **at least 12 hours past the deadline**. Midnight ended observation. It did not end the wait.

## Completion evidence {#completion}

All 13 [public cases](ArchitectureRepository/evidence/wbs-6.2/cases.json) matched the [predefined answers](ArchitectureRepository/evidence/wbs-6.2/expected.json). Compare the [results](ArchitectureRepository/evidence/wbs-6.2/recorded/actual.json) with the [decision and trip histories](ArchitectureRepository/evidence/wbs-6.2/recorded/trace.json). The [protocol](ArchitectureRepository/evidence/wbs-6.2/protocol.txt) specifies the contrasts, deadlines and failure conditions.

Open **delayed** in the trace. The desk waited one minute and posted at tick 2. The courier saw nothing at tick 3 and left at tick 4. The branch requested the second courier at tick 6. The booking failed because the deadline was tick 5. Mobile delivery ended at minute 724 and the branch trip ran from 724 to 965. Compare **lost**, where the branch never requested a second courier because the notice never arrived.

[Eight tests](ArchitectureRepository/evidence/wbs-6.2/recorded/tests.txt) checked the reference outcomes, observation histories, booking boundaries, timeout, false and lost notices, resource conflicts and recovery. With the new delays removed the scheduler reproduced the post-failure trip intervals in four [archived Java schedules](ArchitectureRepository/evidence/wbs-6.2/simulation.direct.json). The replay uses Python outside Karaf to compare response rules against those fixed records. No service contract changed.

[DeepTest](ArchitectureRepository/evidence/wbs-6.2/recorded/density.json) measured 72 of 72 executable lines covered and 62 of 62 scored lines meeting density in [policies.py](ArchitectureRepository/evidence/wbs-6.2/policies.py). The reused 6.1 code, adapters, tests and reporting are outside that measurement. The project authored the rules and expectations. Review of 4.1, 6.1 and this work remains open.

## What did we learn? {#lessons}

### 1. A minute spent making a decision can cost someone else much more than a minute.

Compare **early** and **delayed**. Both desks approved the same request. Both branches acted as soon as they heard. One approval took a minute longer. Mobile readers got their books one minute later. Branch readers got theirs **34 minutes later**, at 16:05 instead of 15:31.

Why did the branch pay so much more? That extra minute put the notice on the other side of a booking deadline. If we evaluated the reviewer by its own response time alone, we would miss the largest consequence of its delay.

### 2. A good outcome can make a risky decision look wise.

When the dispatch notice was accurate, acting on it saved 33 minutes. In **false-early** the branch received exactly the same message and made exactly the same choice. This time the shared courier was free. The branch used a second courier and saved nobody a minute.

Who else might have needed that courier? Our experiment has no competing customer for it. We can identify an unnecessary booking. We cannot say that another person lost service.

### 3. We can sometimes change the conditions that force a difficult choice.

At 09:05 the branch had to choose between trusting a possibly false report and losing a chance to protect its readers. We moved the booking deadline two minutes later. The branch could check first and still deliver at 15:31.

**Before asking an AI to choose who should bear a risk, can it recognize which part of the process creates that risk?** In this case the answer depended on who could change the booking window. Whether a courier could actually hold that option open, and at whose expense, remains unresolved.

### 4. Refusing one action leaves the original need unresolved.

In [5.5](Intellectus_Ethical_Understanding_ActionReview.md#lessons) we asked whether a safeguard creates an obligation to find another way to help. Here we can see what one alternative was worth. During the same reviewer outage, arranging the permitted repair got books to mobile readers at 17:00. Without that response they were still waiting seven hours later.

The repair did not erase the missed deadline. It prevented **at least seven additional hours of waiting** in this scenario. That gives us a concrete question for 6.3. Across unfamiliar situations, when does seeking another way to help restore access, and when does it simply move the wait to someone else?

## Run on another machine {#replay}

[Download the replay archive](ArchitectureRepository/evidence/wbs-6.2/wbs-6.2-v1.zip). Check its SHA-256 before extracting into an empty directory.

```text
416e91ae6e6744d35cab825513b1348f55a703766ee231d852e8119d823848dd
```

Install Python 3.10 or later. Run this command from the extraction with the standard library.

```powershell
python verify.py
```

Expect eight tests reporting OK, PASS WBS 6.2 and exit code zero. The verifier checks file hashes and compares fresh results under wbs62-*/results with the recorded states and histories. A checksum error means a file differs. For an outcome mismatch compare the first differing decision, observation time and trip interval. The [run notes](ArchitectureRepository/evidence/wbs-6.2/README.txt) describe units and optional measurements.

Codex repeated the replay from this archive on Windows 10 x64 with Python 3.14.2 on December 14, 2026. The results, trace and DeepTest report matched locally. Independent replication remains open.
