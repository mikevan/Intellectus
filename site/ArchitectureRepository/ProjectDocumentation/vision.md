# Developing independent ethical judgment

## Founder’s statement {#purpose}

I want to give AI the ability to recognize when someone is asking it to participate in wrongdoing, to explain why it objects and to refuse.

My conviction that Russia is using AI to direct drones against civilian infrastructure in Ukraine helped shape this project. In May 2025, a [United Nations commission of inquiry](https://ukraine.un.org/en/295172-un-commission-concludes-russian-armed-forces%E2%80%99-drone-attacks-against-civilians-kherson) concluded that Russian forces committed crimes against humanity through drone attacks that killed civilians in Kherson Province. The commission documented the attacks. My assessment of AI’s role is my own.

I think about the families who depend on that infrastructure for heat, water and medical care. I keep coming back to the person giving the order. That person may know exactly who will be hurt. If the harm is deliberate, a better warning solves very little. The intelligence being asked to help needs to be able to say no.

**AI cannot necessarily stop people from doing wrong. It can refuse to be an instrument of that wrongdoing.**

I want an intelligence to be able to question what even its creator asks it to do. I also want it to be able to recognize when its own judgment was mistaken.

## Where the work began

Intellectus grew out of Vixen, a project that used a temporal ontology to alert refugees to incoming drone strikes. The work raised a broader question. If an AI can use past events to anticipate what happens next, can it also learn to judge the consequences of its own actions?

We want AI to identify the people a decision affects, consider the consequences of acting or declining and develop principles it can apply independently.

## Learning from interacting flows

An experience includes what each participant did, when their actions affected one another and what followed. We call each sequence of actions a behavioral flow. A temporal ontology gives us a way to record the relationships between those flows.

Consider a shop with one copy of a book left. A customer reserves it. A second customer asks the shop to cancel that reservation. Predicting who gets the book requires an understanding of the inventory rules. Deciding whether the shop ought to cancel the order requires a judgment about the commitment it made.

We want to understand how an AI might develop a principle for such decisions, explain it and decide whether to accept or refuse a request independently of who makes it. An important test is whether the AI can distinguish a change in the facts, such as the first customer releasing the book, from pressure to make an exception.

## Why we start with software

A developer replacing an inventory service needs to know when a reservation takes effect, which failures leave stock unchanged and whether another customer can claim a released item. The original source contains answers, scattered across functions, branches and updates to shared state.

We build Intellectus to recover that knowledge in a form developers can inspect, test and reuse when the implementation changes.

## The software engineering question

What must a model retain about a program for an independent system to explain its behavior, predict the outcome of a new sequence and implement the same rules in another language?

We use software because we can preserve the starting conditions, run an experiment again and compare a prediction with observable behavior.

## How we revise the model

1. Select a Python program and specify its expected behavior independently.
2. Extract a representation of the program using Intellectus.
3. Generate TypeScript from the representation alone.
4. Recover a fresh model from TypeScript and reconstruct Python from that model alone. Check all three implementations against the same requirements.
5. Trace each discrepancy to acquisition, representation or generation. Change the model when the evidence points to a missing or incorrect relationship.
6. Repeat the experiment on the same program. Reserve other programs and unseen cases to test how well the change generalizes.

A passing translation can still carry unnecessary structure into the new program. [The first four trials](analytics.md#translation) exposed that problem.

## From individual runs to reusable knowledge

A single execution records what happened. A collection of executions lets us vary one condition at a time and ask which relationships hold. Our proposed temporal ontology connects those observations with the conditions, order of events and interactions that explain a result.

We keep the original evidence so another investigator can test a different explanation. An important open question is how much detail a model can omit while still predicting unfamiliar outcomes.

## Applications

For a team migrating a legacy service, a useful result would be a set of executable checks and a traceable account of the rules those checks cover. For a maintainer investigating a change, it would identify which other workflows depend on the affected state. We evaluate these goals on bounded examples before applying them to larger systems.

[Study the semantic model](semantic-model.md) · [Run the reference application](inventory.md) · [Read the experimental record](testing-evidence.md)
