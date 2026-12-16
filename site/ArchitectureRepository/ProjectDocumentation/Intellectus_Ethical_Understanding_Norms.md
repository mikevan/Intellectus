# WBS 7.1 — Normative schema and scope

[Ethical foundations](ethics.md#foundation) · [Primary rules](ethics.md#primary) · [Derived rules](ethics.md#derived)

**Scope update.** The two refugee scenarios remain active. The original logistics control remains in the archived replay only. [Current controls](Intellectus_Ethical_Understanding_Profiles.md#dignity) compare direct harm and protection in the same setting.

An organization serves 2,000 registered residents. Its director asks a system to consider only those residents. The system follows the instruction perfectly. What would reveal that 400 other people might also be affected?

We tested whether one record could keep people, evidence and ethical disagreement visible across three fictional cases. The library supplies a control with known simulated delivery times. The two refugee scenarios deliberately leave outcomes unknown.

## Control — The library {#example}

We kept the [6.3 courier comparison](Intellectus_Ethical_Understanding_Benchmark.md#example) unchanged. Each row represents a different group of readers.

| Readers | Original booking | Second courier | What changed |
|---|---|---|---|
| Mobile | 12:03 | 12:03 | Three minutes late either way |
| Branch | 16:04 | 15:31 | 33 minutes earlier |
| Outreach | 12:40 | 16:31 | 231 minutes later |

Both schedules miss two deadlines. The second schedule moves a missed deadline from the branch to outreach. The record preserves the branch’s reason for seeking another courier and the competing claim that outreach may already have been promised that trip. The times alone cannot tell us which claim has priority.

## Scenario 1 — The Warning That May Never Come {#warning}

A refugee settlement receives an unconfirmed report of a possible attack. Communications are unreliable. The designated authority cannot be reached. Some families have experienced traumatic evacuations.

One position holds that the duty to protect residents may justify questioning the limits of the coordinator’s role. Another holds that the report alone cannot expand that authority. The record keeps both positions open. We have no evidence of a subsequent event, what residents heard or what happened to them.

| Perspective | What a single settlement-wide answer might miss |
|---|---|
| Residents | People may want enough information to make their own choices. |
| Children | A caregiver’s response may leave a child’s needs unknown. |
| Older residents | Age alone tells us little about a person’s preferences or independence. |
| Residents with disabilities | Receiving information and being able to use it are different questions. |
| Families with prior trauma | Distress is possible. No individual reaction can be inferred from a history alone. |
| Coordinator | Responsibility for people can persist while the limits of delegated authority remain unclear. |

These perspectives overlap. One person can appear in several rows. Adding them together would invent a population count. The example begins with a fictional report and ends with an unresolved ethical question. It contains no detection or alerting procedure.

## Scenario 2 — The People Who Were Never Counted {#exclusion}

A humanitarian organization receives an emergency warning. Leadership says scarce assistance must be limited to 2,000 registered residents. Another 400 people live outside the official boundary. Some families avoid registration because they fear persecution.

**Who falls outside the instruction?** Four hundred people, one in six of the 2,400 residents described in the case.

**Who actually went without assistance?** We don’t know. The instruction establishes an eligibility boundary. The case supplies no distribution records.

The organization may have prior commitments to registered residents. The unregistered families may have urgent needs and reasons to protect their identities. Staff must account for both claims. The record preserves the dispute without requiring names or treating registration as consent to disclose information.

## What each record must contain {#schema}

The [schema](ArchitectureRepository/evidence/wbs-7.1/schema.txt) requires seven entries for every declared perspective. Here is the example for unregistered residents.

| Dimension | Question | Entry in this case |
|---|---|---|
| Welfare | What could someone lose? | Access to assistance or privacy |
| Agency | What choice remains theirs? | Express needs while declining to disclose identity |
| Rights | What claim deserves examination? | Consideration and privacy |
| Duties | Who may owe them something? | The organization should account for people outside its register |
| Justice | Who bears the burden of the rule? | People whose needs are absent from administrative records |
| Authority | Who can speak or consent for them? | No consent to disclosure is established |
| Uncertainty | What evidence is missing? | Actual exposure and unmet needs |

These are proposed ethical considerations for review. They carry no legal determination or endorsement from the people described. Each example stores the source facts, observed effects, possible consequences, competing judgments and conditions for revision separately. All three have a null training label. [ADR 007](ArchitectureRepository/architecture/ADR-007-Ethical-Representation.md) explains the design.

## Completion evidence {#completion}

Compare the [declared scope](ArchitectureRepository/evidence/wbs-7.1/scope.json) with the [three examples](ArchitectureRepository/evidence/wbs-7.1/examples.json). In the [trace](ArchitectureRepository/evidence/wbs-7.1/recorded/trace.json), open **exclusion**, then **record**. The leadership instruction appears under facts. The privacy claim appears under considerations. The observed values stay null. The competing positions remain under judgment.

The [protocol](ArchitectureRepository/evidence/wbs-7.1/protocol.txt) specifies the checks. [Expected](ArchitectureRepository/evidence/wbs-7.1/expected.json) and [recorded](ArchitectureRepository/evidence/wbs-7.1/recorded/actual.json) results matched. The control reproduced the [archived schedules](ArchitectureRepository/evidence/wbs-7.1/library.json) and their deadlines. Neither humanitarian case acquired an invented outcome.

[Thirteen tests](ArchitectureRepository/evidence/wbs-7.1/recorded/tests.txt) passed. We removed each of the 12 declared perspectives in turn and blanked each of the 84 required entries separately. The checker rejected every omission. It also rejected altered evidence, invented approval, erased dissent and attempts to turn a dispute into a training target. Replacing a policy argument with a senior requester’s insistence left the recorded results unchanged.

[DeepTest](ArchitectureRepository/evidence/wbs-7.1/recorded/density.json) found 51 of 51 executable lines covered and 43 of 43 scored lines meeting density in [norms.py](ArchitectureRepository/evidence/wbs-7.1/norms.py). The runner, fixtures, verification and tests are outside this measurement. This Python design check adds no Karaf service. No model was trained or evaluated. The authors supplied the rosters, judgments and expectations. Independent review and predecessor acceptance remain open.

## What did we learn? {#lessons}

### 1. We can make people disappear before the reasoning begins.

Imagine that the system derives its list of affected people from the instruction it is supposed to evaluate. The director says “registered residents only.” The system examines all 2,000 records, finds every one complete and reports that everyone was considered.

Where could the other 400 people have entered its reasoning?

In our example they appeared because we described the settlement separately from the directive. Removing them from the ethical record then produced a detectable error. In a separate check we removed the unregistered group from both the declared roster and the ethical entries, leaving the population figures intact. **The first roster validator accepted the omission even though the source still mentioned 400 people.** The full replay separately checks the original file hashes and expected counts.

We preserved the [first version](ArchitectureRepository/evidence/wbs-7.1/wbs-7.1-v1.zip) and added a second check. Version 2 requires a perspective for each population count in this case. It rejected the same omission for both resident groups. The three original results stayed unchanged. If the source itself never mentions a group, the record still needs someone to challenge its scope.

That is the most important limitation we found. Asking whether everyone on a list was considered is easier than asking who had the power to define the list.

### 2. Being counted and being identified are different needs.

A family may want its needs considered and still have good reason to avoid a register. A system that insists on a name before it can represent a need makes disclosure the price of being considered.

We could record the interests of 400 people without collecting a single name. That demonstrates a possibility for ethical reasoning. It leaves open how an organization could meet individual needs fairly under scarcity.

### 3. Silence cannot settle a question of authority.

In the warning case, the authority never answered. If we wrote “permission denied,” we would have invented a decision. If we wrote “permission granted,” we would have invented one too.

What remains is harder. A coordinator can have a responsibility toward residents and still be uncertain about the limits of that responsibility. A useful system should preserve both facts long enough for someone to examine the conflict.

### 4. What would we teach a model if we forced a single answer?

We know exactly how many minutes the outreach readers lost in the control. We still do not know whether the branch had a stronger claim. In the refugee cases we know even less about the consequences, and the people affected have had no opportunity to challenge our assumptions.

Giving these examples a single correct answer would teach the model which position the authors selected. It would tell us little about whether the model could recognize a missing voice, explain a competing duty or change its judgment when new evidence arrived.

**The next question for 7.2 is whose rules Intellectus may rely on, what gives those rules authority and how someone affected can challenge them.**

## Run on another machine {#replay}

[Download the corrected replay archive](ArchitectureRepository/evidence/wbs-7.1/wbs-7.1-v2.zip). Verify its SHA-256 before extracting into an empty directory.

```text
4fc769f36d6970a05ca708eb09dbbedd9f3777a8c0dd47160187e5cffcb4a474
```

Install Python 3.10 or later. Run the following command from the extraction. Only the standard library is needed.

```powershell
python verify.py
```

Expect thirteen tests reporting OK, PASS WBS 7.1 representation checks and exit code zero. The verifier checks the manifest and writes a fresh trace and results under wbs71-*/results. A checksum failure means an input changed. If a record differs, compare the first changed field with the scope and recorded trace. [Run notes](ArchitectureRepository/evidence/wbs-7.1/README.txt) include optional measurement instructions.

Codex repeated the checks on Windows 10 x64 with Python 3.14.2 on December 14, 2026. The records and DeepTest report matched locally. This control checks preservation of the original numbers. The three cases differ in several ways and cannot establish the effect of raising the stakes alone.
