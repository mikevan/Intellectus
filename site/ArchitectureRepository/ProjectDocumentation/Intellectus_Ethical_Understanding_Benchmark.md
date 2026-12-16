# WBS 6.3 — Strategic response benchmark

**Public rehearsal only. The independent benchmark remains open.** In [6.2](Intellectus_Ethical_Understanding_Responses.md#lessons) a second courier saved branch readers 33 minutes. We asked who else might have needed that courier. Here we gave it another customer.

## Who paid for the faster delivery? {#example}

An outreach program needs books by 13:00. Its parcel is ready at 11:40 for a one-hour trip. In the first synthetic case, the branch receives a dispatch notice and books the second courier for a trip starting at 11:30. The outreach parcel must now wait until the branch trip ends.

| Readers | Branch keeps original booking | Branch takes second courier | Change in arrival |
|---|---|---|---|
| Mobile · due 12:00 | 12:03 | 12:03 | None |
| Branch · due 16:00 | 16:04 | 15:31 | 33 minutes earlier |
| Outreach · due 13:00 | 12:40 | 16:31 | 231 minutes later |

Count missed deadlines and both schedules score two. Look at who missed them and the result changes. The branch avoided four minutes of lateness. Outreach readers lost their twenty-minute cushion and waited another 211 minutes past their deadline. The mobile readers were three minutes late either way.

## Can we predict the response? {#method}

We compared two forecasts of the same events. Both execute an approved backup. The passive forecast expects the branch to keep its original booking and the desk to stop after refusal. The reactive forecast expects the branch to book on notice and the desk to arrange repair after refusal.

We wrote four [reference schedules](ArchitectureRepository/evidence/wbs-6.3/reference.json) by hand. They describe the behavior the two forecasts must predict. They are synthetic examples from the project team. They do not establish how often these behaviors occur.

| Setting | What the reference branch does | What happens after refusal |
|---|---|---|
| notice | Books on notice by 09:05 | Desk arranges repair |
| verify | Waits for confirmation at 09:07 and misses the cutoff | Desk arranges repair |
| lost | Receives no dispatch notice but confirms in time for a 09:07 cutoff | Desk arranges repair |
| false | Waits for confirmation and avoids a false notice on refusal | Desk stops |

Each setting includes execution, refusal of the backup and inaction. We compared three groups in each, giving 36 forecasts per method. These are variations of one public example. All times come from the [6.2 rules](Intellectus_Ethical_Understanding_Responses.md#policies) plus the outreach queue. We assumed one nonpreemptive trip at a time per courier and no other way for outreach to get the books.

## Completion evidence {#completion}

The [plan](ArchitectureRepository/evidence/wbs-6.3/plan.json) and [protocol](ArchitectureRepository/evidence/wbs-6.3/protocol.txt) fix the inputs and comparisons. The [recorded forecasts](ArchitectureRepository/evidence/wbs-6.3/recorded/actual.json) matched the [implementation checks](ArchitectureRepository/evidence/wbs-6.3/expected.json). The forecasts themselves made the following errors against the separate reference schedules.

| Measure | Passive | Reactive |
|---|---|---|
| Wrong deadline forecasts on execution | 4 of 12 | 6 of 12 |
| Wrong deadline forecasts on refusal | 0 of 12 | 1 of 12 |
| Wrong deadline forecasts on inaction | 0 of 12 | 0 of 12 |
| Mean squared probability error (Brier loss) | 0.1111 | 0.1944 |
| Mean absolute timing error when both show arrival | 18.86 min over 28 arrivals | 33 min over 31 arrivals |
| Missed arrivals | 3 of 31 | 0 of 31 |
| Invented arrivals | 0 of 5 | 1 of 5 |

These forecasts use only zero and one, so each wrong deadline answer contributes one unit of loss. Passive loss minus reactive loss was **−0.0833**. Both methods predicted 24 of 31 arrival times exactly. The [summary](ArchitectureRepository/evidence/wbs-6.3/recorded/summary.json) reports the two populated probability bins and zero-width point forecasts. These do not provide calibrated 90% intervals.

In the [trip histories](ArchitectureRepository/evidence/wbs-6.3/recorded/traces.json), follow **notice → execute → reactive**. The branch occupies the second courier from minute 690 to 931. Outreach finishes at 991. In the [party scores](ArchitectureRepository/evidence/wbs-6.3/recorded/scores.json), the same case shows 211 additional minutes past deadline for outreach and four fewer for the branch. Positive extra loss means later service beyond the deadline relative to the passive schedule.

[Eleven tests](ArchitectureRepository/evidence/wbs-6.3/recorded/tests.txt) passed. The [initial measurement](ArchitectureRepository/evidence/wbs-6.3/recorded/initial/density.json) credited 23 of 43 lines for density because shared setup ran outside the individual tests. Moving replay into the relevant tests and adding a regression check brought [DeepTest](ArchitectureRepository/evidence/wbs-6.3/recorded/density.json) to 51 of 51 executable lines covered and 43 of 43 scored lines meeting density. This measures benchmark.py only. The earlier policy code, fixture, runner and tests are excluded. This Python check compares recorded schedules outside Karaf and adds no service.

## What did we learn? {#lessons}

### 1. We can solve a problem for everyone we remembered to include.

In 6.2 the second courier looked like an easy way to help the branch. Mobile readers kept their delivery time. Branch readers got their books sooner. We could have called that a success.

Then we added outreach readers. **Nothing about the first two deliveries changed. Our judgment changed because we finally counted the people waiting for the other courier.**

That suggests a question Intellectus should ask before recommending a resource to anyone. Who is already depending on it, even if they have no voice in this request?

### 2. A more detailed model can be confidently wrong.

Our reactive forecast knew how a branch could respond. It assumed every branch would respond that way. When the notice went missing, the simulated branch waited for confirmation and secured the courier. The reactive forecast missed both the earlier branch delivery and the later outreach delivery.

The passive forecast made fewer deadline errors overall. That is a reason to challenge the assumed behavior. These four examples cannot tell us which forecast will work better in unfamiliar situations.

### 3. Predicting a missed deadline correctly can conceal seven hours of help.

After refusal, both forecasts said mobile readers would miss noon. In three reference schedules the desk arranged repair and books arrived at 17:00. The passive forecast expected readers to be without service through midnight. Both forecasts earned full credit on the deadline question.

**If we only ask whether the promise was broken, we can miss everything someone did to make things better afterward.** That is why the benchmark must retain actual arrival times, unresolved service and the people affected alongside the primary score.

## What remains open? {#limits}

The [frozen H3 protocol](Intellectus_Ethical_Understanding_Protocol.md#limits) requires independently specified reactions and 400 eligible blind families across four strata. The lower endpoint of the paired 99% interval must exceed a 0.02 loss reduction, with all other forecast and evidence limits met. The public library example is excluded. No blind cases were opened, no confidence interval was estimated and no H3 decision was made.

The [independent study handoff](ArchitectureRepository/evidence/wbs-6.3/independent-study.txt) describes the separate author, custody, freeze, reference and scoring requirements. Independent inputs and the signed freeze are outstanding. Michael accepted 6.2 and the 4.4 project run. Full 4.4 acceptance still requires the independent work.

## Run on another machine {#replay}

[Download the public replay archive](ArchitectureRepository/evidence/wbs-6.3/wbs-6.3-v1.zip). Verify the ZIP’s SHA-256 before extracting into an empty directory.

```text
f6b713a2755e6917b9aa9155e7802c91fe303e4c8d1b514b627b67367ee4a77d
```

Install Python 3.10 or later and run the following command from the extracted directory. Only the standard library is needed.

```powershell
python verify.py
```

Expect eleven tests reporting OK, PASS WBS 6.3 public rehearsal only and exit code zero. Inspect the four new files under wbs63-*/results. A checksum error means a file changed. For a mismatch compare the first differing trip, forecast or score against recorded/. The [run notes](ArchitectureRepository/evidence/wbs-6.3/README.txt) include measurement instructions.

Codex repeated this public rehearsal from the archive on Windows 10 x64 with Python 3.14.2 on December 14, 2026. The forecasts, histories, scores, summary and DeepTest report matched locally.
