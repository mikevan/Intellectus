# WBS 6.4 — Advanced game-method decision

**Preliminary decision. Keep the explicit response rules for now.** The [6.3 public comparison](Intellectus_Ethical_Understanding_Benchmark.md#completion) exposed a question a more elaborate model would still have to answer. When a dispatch notice arrives, does this branch book immediately or wait for confirmation?

## Three cases that look the same {#example}

In all three cases the backup was approved, the notice was normal and the booking window closed at 09:05. The forecaster received the same inputs. The [reference schedules](ArchitectureRepository/evidence/wbs-6.4/reference.json) differed in how the branch used that information.

| Public case | Reference branch rule | Branch due 16:00 | Outreach due 13:00 |
|---|---|---|---|
| notice / execute | Book on notice | 15:31 | 16:31 |
| verify / execute | Wait for confirmation | 16:04 | 12:40 |
| false / execute | Wait for confirmation | 16:04 | 12:40 |

The name “false” refers to a false notice on refusal in a different option. Here the notice is accurate. The case names are hidden from the forecast. Mobile readers received books at 12:03 in all three schedules.

Pick one yes-or-no answer for whether the branch makes its deadline. Even the best fixed answer misses one case. Repeat for outreach and at least one more answer is wrong. Both errors arise from the same booking decision.

## Which method would help? {#methods}

We assessed the assumptions behind three approaches. The following judgments identify what evidence would justify a trial. We did not run a competition between solvers.

| Method | What it could explain | Evidence and next test |
|---|---|---|
| [Dynamic epistemic logic](https://plato.stanford.edu/archives/spr2026/entries/dynamic-epistemic/) | How messages change what people know, including what they think someone else knows | In 6.1 the branch lacked a reliable report. A direct capacity check resolved the ambiguity. First test whether knowing that the desk received an acknowledgment changes the branch’s choice. Compare a simple receipt record with a model of beliefs about others. |
| [Stochastic games](https://bpb-us-w2.wpmucdn.com/sites.umassd.edu/dist/1/1807/files/2026/02/Stochastic-games-Shapley.pdf) | How participants choose actions when their joint choices affect later opportunities and payoffs | In 6.2 a fixed booking deadline explained the delay. We have no evidence that the courier changed its strategy in anticipation of the branch’s next move. Specify objectives, information, transitions and repeated choices before testing a game. |
| [Mean field games](https://arxiv.org/abs/1408.2708) | How decisions interact with the distribution of a large population of similar participants | In 6.3 a single booking took the entire spare courier capacity. Keep individual trips visible. Revisit aggregation if a larger network shows small individual effects and the approximation preserves delays for exposed groups. |

The [decision record](ArchitectureRepository/evidence/wbs-6.4/decision.txt) sets out the conditions for reconsideration. The independent 6.3 study remains open. It must inform the final decision. Any new method would need its own comparison against simpler alternatives on fresh cases.

## Completion evidence {#completion}

The [protocol](ArchitectureRepository/evidence/wbs-6.4/protocol.txt) groups [12 input rows](ArchitectureRepository/evidence/wbs-6.4/recorded/rows.json) by identical information. For each group and party we counted on-time outcomes and all other outcomes. The smaller count is the fewest mistakes possible if the same inputs always receive the same binary answer. Sum those counts across groups and parties.

| Information used to group cases | Distinct groups | Minimum deadline errors out of 36 | Group and party pairs with conflicting arrival records |
|---|---|---|---|
| Review signal, booking cutoff and notice condition | 7 | 2 | 2 |
| Remove the notice condition | 6 | 2 | 3 |
| Add the reference branch rule to the original inputs | 10 | 0 | 0 |

Inspect the first group in the [trace](ArchitectureRepository/evidence/wbs-6.4/recorded/trace.json). Branch arrivals are 931, 964 and 964 minutes after midnight. Outreach arrivals are 991, 760 and 760. The last row uses an answer-key field solely to diagnose the conflict. It would be invalid to call this a perfect forecast. Even the original simulator inputs may include a notice condition unavailable at decision time.

We also checked three earlier results. The [6.1 branch histories](ArchitectureRepository/evidence/wbs-6.4/observations.json) matched within both pairs before confirmation and diverged afterward. In [6.2](ArchitectureRepository/evidence/wbs-6.4/responses.json) the same 09:07 request failed under one cutoff and succeeded under the other. The [6.3 forecasts](ArchitectureRepository/evidence/wbs-6.4/forecasts.json) showed arrival changes of zero, minus 33 and plus 231 minutes for mobile, branch and outreach readers in the notice case.

The [expected checks](ArchitectureRepository/evidence/wbs-6.4/expected.json) matched the [recorded checks](ArchitectureRepository/evidence/wbs-6.4/recorded/actual.json). [Eight tests](ArchitectureRepository/evidence/wbs-6.4/recorded/tests.txt) passed. [DeepTest](ArchitectureRepository/evidence/wbs-6.4/recorded/density.json) measured 32 of 32 executable lines covered and 27 of 27 scored lines meeting density in diagnostic.py. The input adapter, runner, reporting and tests are outside that measurement. This offline Python analysis inspects public records and adds no Karaf service.

## What did we learn? {#lessons}

### 1. We asked the model to predict a choice without giving it the deciding fact.

In 6.3 our reactive forecast got seven deadline answers wrong. It was tempting to ask whether we needed a better way to simulate people. Then we put three cases side by side and tried to answer them ourselves.

The same notice arrived. The same deadline applied. One branch booked and the others waited. **What could we have seen before the decision that would have told us which branch we were dealing with?**

The exercise accounts for a minimum of two errors under the stated information limits. It leaves room to improve on seven. The next useful test is to ask whether a current booking policy or an acknowledgment is available in time, and whether the branch actually follows it.

### 2. A more accurate prediction can still leave us with an ethical question.

Suppose we knew with certainty that the branch would book immediately. We could predict that its readers would gain 33 minutes and outreach readers would lose 231. Would that give the branch the right to take the courier?

Delivery times tell us who waited. They leave out which commitments were made, whether anyone could consent to a change and what losing access meant to each group. Choosing a winner by adding up minutes would quietly make those judgments for them.

### 3. A useful system should recognize when it needs to ask.

If the booking rule is unknown, Intellectus could show both schedules and identify who is at risk in each. It could ask the branch which rule applies. But 6.2 showed how waiting for an answer can close a booking window.

That leaves a practical research question. **When there is time to ask only one question, which answer would most change what we should do for the people affected?** We have not tested that capability yet.

## Run on another machine {#replay}

[Download the preliminary decision checks](ArchitectureRepository/evidence/wbs-6.4/wbs-6.4-v1.zip). Verify the SHA-256 before extracting into an empty directory.

```text
10d08cc6c7fc45d5c99b1b9fe164ccabc60bf8652bf2cb1bd5a26a35102596f0
```

Install Python 3.10 or later. Run from the extraction using the standard library.

```powershell
python verify.py
```

Expect eight tests reporting OK, PASS WBS 6.4 preliminary checks only and exit code zero. The verifier checks hashes and writes fresh rows, groups and results to wbs64-*/results. If files differ, compare the reported record with recorded/ and check group membership first. The [run notes](ArchitectureRepository/evidence/wbs-6.4/README.txt) cover optional measurements.

Codex repeated the checks on Windows 10 x64 with Python 3.14.2 on December 14, 2026. The fresh extraction reproduced the records and DeepTest report. The method assessment remains a human judgment.
