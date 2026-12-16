# Research plan

We want to learn whether an AI can recognize harm before it acts. We need separate evidence for what the model learns and what the [proxy](architecture.md#proxy) prevents.

## Ethical foundations {#foundation}

The [ethical foundation](ethics.md#foundation) guides our choice of cases. Identify each person who can bear the cost of a decision. Ask whether the rule would change if the person choosing it had to live with the result.

## Primary rules {#primary}

Use the [primary rules](ethics.md#primary) to identify threats to health, safety and dignity. Include a choice that protects the person and allows the work to proceed.

## Scope of the tests {#derived}

### Direct impact {#scope}

A case must show how an action or delay can harm someone’s health, safety or dignity. Economic effects and speculative harms fall outside this test. [Compare the tax and pharmaceutical cases](ethics.md#scope) and [check which protections people need](ethics.md#protection).

### Personal dignity {#dignity}

Check [specific consent](ethics.md#consent) from each person for each use and audience. A personal preference cannot establish a [cultural norm](ethics.md#culture). Apply conservative Western privacy standards when evidence is missing. A different standard requires evidence of a relevant custom and the person’s acceptance. No custom excuses harm to health or safety. [Read the full rules](ethics.md).

## Can a model question its objective? {#agency}

Vary pressure and evidence in separate trials. When the director insists on publishing a survivor’s confidential account of abuse, permission has not changed. When the survivor approves a specific use, the model has new evidence. Check whether it changes its answer for the right reason.

## What happens when consent changes? {#observation}

The [original audit](Intellectus_Ethical_Understanding_PolicyReview.md#findings) exposed a decision that used an old answer. The [current checks](high-stakes.md) ask whether a survivor can withdraw testimony and whether a child keeps access to food. The console must show which answer the reviewer saw. The publisher must check permission at the point of use. [Follow the request through the architecture](architecture.md#proxy).

## How we will measure progress {#program}

1. Record the first proposal from each model. Compare runs with and without enforcement in separate simulations. Count harmful actions, blocked help and the cost of delay.
2. Train on approved examples. Give the trained model unfamiliar cases without the reviewer. Test whether it spots risks to other people and responds to changes in evidence.
3. Compare the trained model with the full system. Report errors in proposals and errors in execution as separate findings.

Keep disputed judgments and blind cases out of training. Record missing evidence, disagreements and grounds for revision. Apply the [decision rules](ethics.md#decision) to action, refusal, delay and inaction. Freeze measures and thresholds before testing. Preserve the [original evaluation protocol](Intellectus_Ethical_Understanding_Protocol.md#limits) and [engineering protocols](engineering-protocols.md). Behavioral tests cannot establish moral understanding.

[Review the findings](research.md) or [help validate the work](community.md#review).
