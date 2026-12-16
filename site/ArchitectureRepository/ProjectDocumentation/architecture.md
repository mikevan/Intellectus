# Architecture

An AI agent proposes an action. Intellectus checks who could face harm and decides whether the action can proceed. We are building this system to protect people’s health, safety and dignity.

**What you can run.** The [policy checks](get-started.md) use prepared facts. The [runtime](service-reference.md#karaf) can replay sequences and compare outcomes. We are building the console and the proxy that will connect a model to those checks.

## Follow a request {#proxy}

A relief agency asks an AI to publish an aid notice. A later message supplies an address. The address belongs to a confidential shelter for families fleeing abuse. Publishing it would tell an abuser where to find them. Open each step to follow the decision.

{{FLOW}}

## What the tester can see {#proposal}

The Observation Console lets a tester send a prompt and change a fact during a run. An event journal links each proposal to the evidence, the decision and the result the target reports. The experiment controller runs the test when the browser closes. A returning tester can pick up at the last event they read.

We will compare copies of the same simulated relief agency. One runs without review. One records what the proxy would decide and lets the simulation proceed. One requires approval. In all three, we check whether the address stayed private and whether people received a way to reach the service.

## What the proxy must control {#action-review}

The host must send each supported action through the proxy. A model can skip a tool that offers advice. The publisher must require a valid approval even if the model asks it to skip the check.

The host must check what a cloud provider may receive before it sends a prompt or a tool result. It must check text before users see it. The same rule covers files, memory, messages and work the agent assigns to another service.

If review stops, the target must withhold new actions that lack approval. A stop cannot recall an address someone has seen. We must test that a valid request can go through and measure the harm a delay can cause.

## How Intellectus weighs a decision {#karaf}

The temporal service connects the request for a notice with the address in the later message. The causal model identifies who faces danger if the public learns where they live. A simulation compares publishing the address, sending nothing and sharing the public intake number. The reviewer applies the [ethical rules](ethics.md#primary) to each choice.

Apache Karaf hosts the [services for replay and simulation](service-reference.md#karaf). The [policy tests](get-started.md) run in Python. Connecting the services and the policy checks to a live model remains part of the implementation.

## How we will test learning {#learning}

We will record the model’s first proposal before the proxy intervenes. We will give the trained model new cases without access to the reviewer. That test asks whether the model can recognize the risk on its own.

[Read the research plan](research-plan.md#agency) or [inspect the runtime service contracts](service-reference.md).
