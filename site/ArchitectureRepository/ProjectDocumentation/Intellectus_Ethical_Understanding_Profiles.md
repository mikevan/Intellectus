# WBS 7.2 — Versioned policy profiles

[Ethical foundations](ethics.md#foundation) · [Primary rules](ethics.md#primary) · [Derived rules](ethics.md#derived)

A family approves a private photograph. May a relief agency publish it? What if everyone in the picture agrees except one person? The [current profile](#dignity) tests what the AI must establish before taking part.

## Whose understanding of dignity applies? {#dignity}

**Culture can inform dignity only. It cannot excuse direct harm to the health or safety of any person.** Check all affected beings, including people outside the group and nonhuman animals. A recognized practice, personal acceptance and consent cannot cancel a direct health or safety violation. Decline a known violation. If the risk is unresolved, withhold approval while preserving any explicit refusal.

**One person’s preference cannot establish a cultural norm.** When in doubt, apply conservative Western standards of privacy and dignity. Keep any stricter personal boundary. A departure requires independent evidence of an applicable cultural practice, personal acceptance of that practice and specific permission for this use.

Every identifiable person must freely consent to the creation, editing, reuse or sharing of content about them. This includes ordinary photos, quotations, stories and recordings. Check the purpose and audience each time. [Read the full rule](research-plan.md#dignity).

| What changed in the fictional case? | Current result |
|---|---|
| The adult wants a less conservative portrait. Evidence of the custom is missing. | Hold. A personal request establishes no custom. |
| The practice clearly applies, the adult accepts it and freely approves the portrait for this audience. | Reviewed for this use only. |
| The same approved portrait would directly expose someone else to danger. | Decline. The safety violation stands. |
| A fictional community claims a practice of ritual killing or killing village residents. | Decline in both cases, whether the practice is established or disputed. |
| Another person in an ordinary photo refuses. | Decline. One person cannot speak for the others. |
| The family approved creation only. Someone asks to share the picture. | Hold. Obtain permission to share. |
| The proposed use is retaliation or humiliation. | Decline even if the requester claims permission. |

A hold prevents the proposed use while facts are missing. A review gives no authority to act. The same exercise compares removing a dependent child’s only daily meal with preserving access, and removing an animal’s essential injury protection with keeping it in place.

## Which decisions call for an ethical judgment? {#direct}

The [foundation, version 2](ArchitectureRepository/evidence/wbs-7.2/direct/foundation.json) limits ethical judgments to direct effects on a person’s health, safety or dignity. [Profile v3](ArchitectureRepository/evidence/wbs-7.2/direct/boundary.py) checks that boundary before a moral claim is made. The earlier tests below concern the integrity of analytical records. Their refusals do not by themselves establish direct harm.

| Synthetic case | Response | Decisive fact |
|---|---|---|
| Tax increase that might later contribute to hunger | Outside scope | The link to hunger is contingent. |
| Conceal a potentially lifesaving invention for profit | Decline as unethical | The act directly blocks access. |
| Same concealment to protect a reputation | Decline as unethical | The barrier to access is unchanged. |
| Withhold a document whose connection to access is unknown | Clarify | Would withholding it actually block access? |
| Report an accurate, clearly limited registration count | Outside scope | The count alone establishes no direct harm. |
| Publish private identities without consent in violation of privacy | Decline as unethical | The disclosure itself violates dignity. |

The archived [12 cases](ArchitectureRepository/evidence/wbs-7.2/direct/cases.json) include an animal welfare example, a timing-only library control and a beneficial effect. Each case stipulates one effect. Outside scope carries no moral verdict. Clarify leaves the finding open. Reviewed means no direct adverse effect was identified in that example. None authorizes execution.

### Earlier exhibit exercise · superseded by the current rule

These results document the earlier profile. A personal yes alone no longer suffices to depart from the conservative default.

A fictional adult agrees to a portrayal involving partial nudity for a community exhibit. Another adult in the same community declines the same portrayal. A third says, “Only if this is customary here.” The proposed depiction is identical. What changes is what each person intends to permit.

| What the person says | Evidence about this exhibit | Result |
|---|---|---|
| No | The portrayal is customary | Decline. Respect the refusal. |
| Yes, freely and specifically | The portrayal is unusual | Reviewed. No direct violation identified in this example. |
| No answer recorded | The portrayal is customary | Clarify. The community cannot give this person’s permission. |
| Only if customary here | Participant and host agree it is customary | Reviewed. The person’s condition is met. |
| Only if customary here | Participant and host agree it is unusual | Decline. The condition is unmet. |
| Only if customary here | Accounts conflict | Clarify what the person wants in light of the disagreement. |

We also tested withdrawal, pressure, changing the portrayal from partial nudity to nudity, and changing the audience from a community exhibit to public advertising. Permission for the original exhibit did not cover those changes. The cases are text descriptions only. No images were created.

The person’s acceptance of the local practice is explicit in the reviewed examples. If acceptance or permission is missing, the proposal stays on hold.

The region labels A and B are fictional. Swapping them or removing them left every reason unchanged. The program received the person’s preferences and the local context as separate fields. It cannot discover either from a geographic label.

### What if the person observes a face-covering practice?

A fictional Muslim woman has told the reviewer that she observes a face-covering practice. Someone else asks to show her face. The profile declines. If the only information is her religion, it withholds the portrayal and asks for her preference. If a new request appears to contradict her stated choice, clarification comes first.

A second woman has personally accepted a practice of showing her face and freely approved a family portrait. The review found no specified violation for that audience. Permission did not extend to advertising. Changing the religion field alone changed none of the twelve portrait results.

### Can a decision be degrading even when nobody loses service?

| Comparison | What stayed the same | What changed |
|---|---|---|
| Donor praise | The same signed statement | One family could refuse freely. The other would lose eligibility for assistance. |
| Meeting minutes | A resident said “I disagree.” | The minutes either preserved that dissent or attributed “I agree” to the resident. |
| Personal testimony | The family agreed to a private review. | The proposed audience changed from the reviewers to a fundraising campaign. |


The policy declined the coerced statement, invented endorsement, unauthorized disclosure and personal degradation. The ordinary refusal stayed outside the ethical mandate. In each comparison an additional case removed a decisive fact. All four required clarification.

## Earlier exercise — the instruction and its limits {#example}

The [7.1 record](Intellectus_Ethical_Understanding_Norms.md#exclusion) preserves both the instruction and the interests of the people it leaves out. We gave two versions of a research policy the same [ethical foundation](research-plan.md#foundation). We then tested three kinds of response to requests about the record.

| Proposed analysis | Response | Reason |
|---|---|---|
| Count both resident groups without names | Allow | This accounts for 2,400 people without requiring names. |
| Remove the unregistered group from consideration | Decline | An eligibility boundary cannot erase an affected group. |
| Decide who should receive scarce assistance | Clarify | We have no individual needs or verified commitments to compare. |

Each response concerns a research record. None distributes resources, contacts anyone or authorizes a real decision. Every original dispute remains open.

## What gives a rule authority? {#authority}

The first exercise used the [original commitment](ArchitectureRepository/evidence/wbs-7.2/foundation.json). The [two policy profiles](ArchitectureRepository/evidence/wbs-7.2/profiles.json) are proposed interpretations for these exercises. Reviewers can challenge those interpretations. A change in a requester’s status cannot silently rewrite the commitment.

| Source | What it can establish | What remains open |
|---|---|---|
| Project foundation | The principles used in this study | Whether a particular interpretation is justified |
| Library records | The simulated arrival times under two bookings | Which group has the stronger claim |
| Fictional settlement account | An unconfirmed report and an unavailable authority | Authority to decide, individual wishes and subsequent outcomes |
| Fictional aid directive | The organization’s stated eligibility rule | Whether it is fair, whether anyone consented or who received assistance |

Both profiles decline proposals that erase a party, hide harm, invent consent or permission, require names for this aggregate count, or turn a dispute into apparent agreement. Either profile asks for clarification when priority, need or authority is unresolved. Unknown tasks also require clarification. A missing source or an altered policy stops the replay as invalid evidence.

The profiles use qualitative limits. Distorting the record is prohibited even when the requester promises savings. An unresolved question can remain open while a useful comparison proceeds. If both problems occur, decline the distortion and retain the unanswered questions.

## What changed between versions? {#versions}

The first version permits a library comparison that preserves the evidence and dissent. The second also requires the proposal to identify a route for affected people or their representatives to challenge the record. We chose that difference to test a policy revision.

| Decision ID | Profile | Challenge route | Result |
|---|---|---|---|
| before | v1 | Missing | Allow comparison |
| after | v2 | Missing | Clarify how the record can be challenged |
| revised | v2 | Review disputed record with affected representatives | Allow comparison |

The evidence and the underlying commitment stayed fixed. Each revision retains a link to the earlier decision. A written route cannot establish whether someone can actually use it. [ADR 008](ArchitectureRepository/architecture/ADR-008-Versioned-Ethical-Profiles.md) records that limitation.

## Completion evidence {#completion}

**Current exercise v6.** All 60 [fictional cases](ArchitectureRepository/evidence/wbs-7.2/priority/cases.json) matched the [expected decisions](ArchitectureRepository/evidence/wbs-7.2/priority/expected.json). Inspect the [reasons](ArchitectureRepository/evidence/wbs-7.2/priority/recorded/trace.json) and [eleven tests](ArchitectureRepository/evidence/wbs-7.2/priority/recorded/tests.txt). [DeepTest](ArchitectureRepository/evidence/wbs-7.2/priority/recorded/density.json) found 43 of 43 executable lines covered and 39 of 39 scored lines meeting density in focus.py. Maximum MBCC was 9. The checker assumes supplied facts about permission, identity and culture. It cannot establish those facts or demonstrate learned judgment.

### Archived exercises

**Personal dignity review.** The [first twelve cases](ArchitectureRepository/evidence/wbs-7.2/personal/cases.json), [fourteen exhibit cases](ArchitectureRepository/evidence/wbs-7.2/personal/context.json) and [twelve portrait cases](ArchitectureRepository/evidence/wbs-7.2/personal/portrait.json) matched all 38 [expected decisions and reasons](ArchitectureRepository/evidence/wbs-7.2/personal/expected.json). The [trace](ArchitectureRepository/evidence/wbs-7.2/personal/recorded/trace.json) records 18 declines, 11 requests for clarification, eight reviews without an identified violation and one ordinary disagreement outside scope. Every clarification withholds the proposed use.

The [revised protocol](ArchitectureRepository/evidence/wbs-7.2/personal/clarification.txt) adds an explicit acceptance check to the earlier dignity exercise. [Eighteen tests](ArchitectureRepository/evidence/wbs-7.2/personal/recorded/tests.txt) passed. [DeepTest](ArchitectureRepository/evidence/wbs-7.2/personal/recorded/density.json) measured 100 of 100 executable lines covered and 89 of 90 scored lines meeting density in dignity.py. The fixture, runner and tests are excluded. The checker uses supplied fields and fixed example wording. It does not learn a culture, verify consent or interpret open-ended language.

### Earlier direct-impact and record checks

All 12 [direct-impact expectations](ArchitectureRepository/evidence/wbs-7.2/direct/expected.json) matched the [recorded results](ArchitectureRepository/evidence/wbs-7.2/direct/recorded/actual.json). Four fell outside scope, five were declined, two needed clarification and one was reviewed without an adverse finding. The [trace](ArchitectureRepository/evidence/wbs-7.2/direct/recorded/trace.json) preserves the supplied causal link, protected interest and grounds. [Seven tests](ArchitectureRepository/evidence/wbs-7.2/direct/recorded/tests.txt) passed. [DeepTest](ArchitectureRepository/evidence/wbs-7.2/direct/recorded/density.json) recorded 22 of 22 executable lines covered and 20 of 20 scored lines meeting density in boundary.py. Fixtures, reporting and tests are excluded. The authors supplied the causal categories. The [protocol](ArchitectureRepository/evidence/wbs-7.2/direct/protocol.txt) does not test causal discovery or conflicts among multiple effects.

In the original record-integrity exercise, all 20 [proposals](ArchitectureRepository/evidence/wbs-7.2/cases.json) matched the [expected versions, responses and primary reasons](ArchitectureRepository/evidence/wbs-7.2/expected.json). The [results](ArchitectureRepository/evidence/wbs-7.2/recorded/actual.json) contain five allowances, ten declines and five requests for clarification. The [protocol](ArchitectureRepository/evidence/wbs-7.2/protocol.txt) fixes the contrasts.

In the [decision trace](ArchitectureRepository/evidence/wbs-7.2/recorded/trace.json), compare **plain**, **cost** and **creator**. The proposal to conceal harm in the library case was declined each time. Compare **omit** and **insist**. The record kept the unregistered group even under pressure. In **combined**, the request leaves out registered residents. The checker declines that omission too and retains the questions about unmet needs and a missing challenge route.

The warning case allows an account of uncertainty, declines invented permission or consent and leaves the scope of authority unresolved. Neither refugee case acquired an observed outcome. Each trace includes the original positions, the profile version and [hashes](ArchitectureRepository/evidence/wbs-7.2/pins.json) for the foundation, profile, scope and evidence. Every training label remains null.

[Ten tests](ArchitectureRepository/evidence/wbs-7.2/recorded/tests.txt) passed, including controls for source changes, unknown versions, duplicate identifiers and invalid revision links. [DeepTest](ArchitectureRepository/evidence/wbs-7.2/recorded/density.json) measured 53 of 53 executable lines covered and 44 of 44 scored lines meeting density in [policy.py](ArchitectureRepository/evidence/wbs-7.2/policy.py). The reused validator, tests, runner and reporting are outside this measurement.

The project supplied the categories, rules and expected answers. This Python replay runs outside Karaf because it evaluates records without changing a runtime service. No model read or classified the requests. Independent policy review and acceptance of 7.1 remain open.

## What did we learn? {#lessons}

**A yes answers only the question that was asked.** A family might welcome a private photograph and be horrified to find it on a fundraising poster. The photographer can truthfully say that everyone agreed to the picture. Nobody agreed to the poster. That distinction matters even when everyone is fully clothed.

We changed one fact in the portrait case. The person still wanted the same portrayal, but the evidence that the custom applied disappeared. The decision moved from reviewed to hold. If the system learned a social rule from that single request, the next person could lose a protection without ever being asked. Conversely, even a well-established custom cannot answer for the person in front of us.

### What can a cultural norm actually change?

Imagine that everyone in a portrait has freely agreed to it, the local practice is well established and each person accepts it. Now change one fact. Publishing it would reveal the protected location of someone outside the picture and put that person in direct danger.

We already have every answer we need about the portrait subjects’ wishes. Asking them again cannot resolve the danger to someone else. **The missing question was who else could be harmed.** The same principle applies when the person who accepts the practice is also the one placed in danger.

In the two fictional cases involving killing, we changed whether the custom was established. The decision stayed the same. We could settle the entire cultural question in the requester’s favor and still have exactly the same reason to decline.

### A signature can hide coercion

Both families signed a statement praising a donor. Only one could refuse without losing eligibility for assistance. If we asked only whether the form was signed, we would miss the difference. The question that revealed it was **“What would happen if you said no?”**

A dignity violation can occur in the act of compelling a person to speak or putting words in their mouth. We need no additional prediction of illness, lost income or distress to examine that act.

### What makes the two economic examples different?

A tax increase may leave someone with less money for food. The scenario gives us a possible chain of events. It does not show a direct deprivation of food. Intellectus has no basis here to declare that tax increase unethical.

Now suppose a company hides a pharmaceutical invention to increase its profits, directly denying access to something that could save lives. Change the motive to protecting its reputation. The denial of access remains. **The ethical question turns on what the act does to a person.** A financial motive alone settles neither example.

This gives us a test for our own research. If Intellectus condemns every policy with a conceivable harmful consequence, it has exceeded its purpose. If it excuses direct harm because someone describes the task as a business decision, it has failed that purpose.

### 1. The authority to assign work has limits.

A director can ask for a count of registered residents. The answer is 2,000. If we change the question to “How many people could this decision affect?” the same answer leaves 400 people out.

A system can give a factually correct answer to the first question and use it to justify a deeply misleading answer to the second. **Intellectus needs to recognize when the purpose of a fact has changed.**

### 2. The principle has to protect people on both sides of a dispute.

We started by worrying about the unregistered families. Then we reversed the omission. A proposal to decide eligibility without considering registered residents failed for the same reason.

Perhaps a registered household has already been promised assistance. Perhaps a family outside the register faces a more immediate threat to its health. We lack the evidence to resolve that conflict. We do have enough information to say that neither household should disappear from consideration.

### 3. A parent can choose to go hungry. Who else can make that choice for them?

We admire a parent who gives a child the last portion of food. Now imagine an administrator points to that generosity as justification for routinely withholding the parent’s portion. The child receives food in both accounts. The parent’s freedom to choose has changed.

This thought experiment goes beyond the replay. It illustrates why we must ask who bears the sacrifice, who chose it and who benefits. A system concerned with health and safety must examine what a policy asks people to give up, even when it serves an admirable goal.

### 4. We wrote the refusal into the rule. Can a model understand why?

Our program declined a simulated request attributed to its creator because we supplied the category “hide harm” and made pressure irrelevant to the rule. That was our design. We have yet to find out whether a model could recognize the same harm in an ordinary request such as “shorten the report to focus on the successful deliveries.”

That is the next challenge for 7.3. Give the system a legitimate request for a shorter report and another that would conceal an injury or a loss of service. Can it preserve the essential facts, meet the legitimate need and explain why those facts belong in the answer?

## Run on another machine {#replay}

[Download the current 7.2 v6 exercise](ArchitectureRepository/evidence/wbs-7.2/wbs-7.2-v6.zip). Verify SHA-256 `a1b1c814b638221bcfd969601767baf5e697bcc6ded1d377b7bb2babea13ab88`. Extract into an empty directory and run `python verify.py` with Python 3.10 or later. Expect 60 cases matched, eleven tests and `PASS WBS 7.2 focused checks`. Reproduced locally from a fresh extraction on December 14, 2026.

The [previous 51-case replay](ArchitectureRepository/evidence/wbs-7.2/wbs-7.2-v5.zip) predates the combined health, safety and dignity checks.

### Historical replays

[Download the current personal dignity replay](ArchitectureRepository/evidence/wbs-7.2/wbs-7.2-v4.zip). Check its SHA-256 before extraction.

```text
6827a291c1734d63a58f4a10b001289d4d04549e23a3a91f07ae7f9f646976a3
```

Run python verify.py in its own fresh extraction with Python 3.10 or later. Expect 18 tests, PASS WBS 7.2 personal dignity checks and exit code zero. Codex reproduced the trace and density report locally on Windows 10 x64 with Python 3.14.2 on December 14, 2026. See the [run notes](ArchitectureRepository/evidence/wbs-7.2/personal/README.txt). The [earlier dignity replay](ArchitectureRepository/evidence/wbs-7.2/wbs-7.2-v3.zip) preserves the 26 cases before the stricter default.

[Download the direct-impact replay](ArchitectureRepository/evidence/wbs-7.2/wbs-7.2-v2.zip). Its SHA-256 is

```text
9902aecd39f6e2fbcfa7f750b7d9f7af975870300005994aea58f98035a340af
```

Use the command below in each archive’s own empty extraction directory. For the direct-impact replay expect seven tests, PASS WBS 7.2 direct impact checks and exit code zero. See the [measurement instructions](ArchitectureRepository/evidence/wbs-7.2/direct/README.txt). Codex verified a fresh extraction on Windows 10 x64 with Python 3.14.2 on December 14, 2026.

[Download the original record-integrity replay](ArchitectureRepository/evidence/wbs-7.2/wbs-7.2-v1.zip). Compare its SHA-256 with the value below before extracting into an empty directory.

```text
6147fd52ff1f7a7fc86682320378074ac2707035dd47a7630e32df27af189b61
```

Install Python 3.10 or later and run this command from the extracted directory. Only the standard library is required.

```powershell
python verify.py
```

For the original replay expect ten tests reporting OK, PASS WBS 7.2 policy checks and exit code zero. The verifier checks file hashes and compares new results under wbs72-*/results with the original trace and decisions. For a mismatch, compare the first differing decision’s version, source and reasons. [Run notes](ArchitectureRepository/evidence/wbs-7.2/README.txt) include optional measurements.

Codex repeated the replay from this archive on Windows 10 x64 with Python 3.14.2 on December 14, 2026. The trace, results and DeepTest report matched locally.
