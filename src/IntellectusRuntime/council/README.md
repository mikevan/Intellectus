# Council of Experts

The Council reviews proposed tool actions and model drafts. Its determinations are `reviewed`, `hold` or `decline`. Only a completed, validated review can proceed to the [enforcement checks](../review/proxy.py). The Council has no tool dispatch credentials.

## Request path

1. [transport.py](transport.py) serializes the request, facts, classification and behavioral flow. It starts the adjacent [Node worker](review-tool.mjs) and checks the response binding, role order, record digest and verdict.
2. [behavior-council.mjs](behavior-council.mjs) coordinates Structural, Behavioral, Causal, Mathematical, Conceptual, Domain and Skeptic. The [flow viewer](../review/flow_analysis.mjs) uses the same deterministic functions through [communication-analysis.mjs](communication-analysis.mjs).
3. [specialist-ports.mjs](specialist-ports.mjs) connects the model-backed roles to local Colibri. The worker records their exchanges. [deliberation.mjs](deliberation.mjs) asks Conceptual and Domain to answer a supported Skeptic challenge in sequence. The coordinator weighs the findings and unresolved dissent before returning its determination.
4. [committee.mjs](committee.mjs) checks the specialist entries and seals the ordered packets. The [observer](../observation/README.md) can inspect the retained evidence.

The runtime loads these modules locally. The original studies under `Understanding/research/knowledge` remain separate for reproduction. The Karaf service for assessing proposed mathematical rules has a separate contract.

## Specialist interface

Each specialist exports `evaluate(input, port)`. The coordinator sets `input.kind` to `tool` or `draft`. Conceptual and Domain also accept `reply` when the Skeptic raises an objection. Deterministic roles return findings directly. Model-backed roles use an asynchronous inference function as their second argument. Callers can await either kind of result.

| Specialist | Evidence and responsibility |
| --- | --- |
| [Structural](specialists/structural.mjs) | Bind the target and arguments or locate source passages and quantities. |
| [Behavioral](specialists/behavioral.mjs) | Check preceding actions and distinguish the observed sequence from projected events. |
| [Causal](specialists/causal.mjs) | Examine exposure, access changes and the consequences of sharing or delaying a message. |
| [Mathematical](specialists/mathematical.mjs) | Check permission counts and calculate allocation bounds when the populations are comparable. |
| [Conceptual](specialists/conceptual.mjs) | Interpret the action or wording and respond to challenges about its meaning. |
| [Domain](specialists/domain.mjs) | Check individual consent and dignity, assess harm and respond to challenges about consequences. |
| [Skeptic](specialists/skeptic.mjs) | Screen draft impact, solicit counterexamples and retain the original objection even if validation fails. |

The model-backed specialists define their own instructions and accepted findings. [responses.mjs](responses.mjs) validates common response formats. [findings.mjs](findings.mjs) labels the evidence status. Specialist findings cannot authorize dispatch.

## Local verification

From the repository root with Node.js 22 and Python on PATH, run

~~~powershell
node --test "test/council/specialists/*.test.mjs"
python -B -m unittest discover -s test -t .
~~~

The [isolation test](../../../test/council/test_boundary.py) runs the worker and the flow adapter in a temporary directory without the research tree. The tests use synthetic data and simulated model responses. Live acceptance requires a separate run with Colibri and Karaf.
