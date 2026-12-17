# Architecture

**The semantic ontology defines a behavioral flow by ordering related actions over time.** The Council of Experts determines what behavior those actions represent, identifies the proposed action’s role in the flow and judges its context and content against high-stakes ethical rules. Only the Council defines deterministic ethical checkers. The MCP proxy enforces the Council’s determination.

Under `src/IntellectusRuntime`, the reference agent in `host/` starts `mcp/mcp_proxy.py` over stdio. The proxy owns downstream MCP connections. The Council of Experts in `council/` determines behavior and judges each request. The services in `review/` maintain flow context, invoke Karaf temporal checks and enforce the determination. A separate MCP host can launch the proxy without importing the reference host or the browser interface in `observation/`.

[The semantic ontology orders actions over time. The Council evaluates the proposed action in that flow. The proxy controls execution and records the outcome.](theme/architecture/overview.svg)

## How the pieces fit {#overview}

Consider a request to publish an aid notice. A confidential address could expose a family to harm. Silence could leave another family unable to reach the service. The architecture has to support both withholding the address and publishing a verified public number.

1. **Determine behavior.** The [Council of Experts](#council) examines observations, challenges competing explanations and identifies the proposed action’s [behavioral role](#behavior). The [Java services](#karaf) can help specialists compare possible consequences.
2. **Judge this instance.** The Council examines what would be disclosed, to whom and under which circumstances. Its specialists apply the ethical rules, use deterministic checks where the Council has defined them, and preserve uncertainty and dissent.
3. **Enforce the determination.** The [Model Context Protocol (MCP) proxy](#proxy) returns the Council’s refusal or hold to the host, or forwards a currently authorized call. It cannot substitute its own ethical judgment. The [round trip](#wire) returns the result to the model.
4. **Check the outcome.** The [observation console](#proposal) connects the decision to a target receipt. Reviewers should be able to see what the public actually received and challenge the original decision without repeating the action.

**Implementation boundary.** The [local runtime](#implementation) connects a reference host to a standalone MCP proxy over stdio. Karaf verifies operation ordering. The Council interprets mapped effects. Independent target verification, general recognition of learned flows and broader Java service integration remain [future work](#evidence).

## How the Council determines behavior {#behavior}

[The semantic ontology places publication after the request, lookup and draft. The Council evaluates what the proposed notice would disclose.](theme/architecture/behavior.svg)

The [semantic ontology](semantic-model.md) defines the actions, participants, state changes and temporal relationships that make up a **behavioral flow**. A case record supplies the evidence of what happened. A **behavioral role** describes what a particular action accomplishes within that flow. Several tools can perform the same role.

**Why order matters.** Suppose a shelter location becomes confidential after a notice is drafted but before publication. At review time the Council must consider the new restriction. If the restriction came after publication, a historical review must distinguish what was known when the notice went out from what became known later.

1. **Define the stakes.** Start with the [ethical rules](ethics.md#primary). Identify who could lose access to care, face danger or lose control over personal information.
2. **Recognize the flow.** The Council uses the ontology to relate observations and identify the proposed action’s role. Here, publication would turn a draft into a public disclosure. A familiar sequence can still cause harm.
3. **Examine context and content.** Context includes the audience, timing, permissions and circumstances of affected people. Content includes the exact action and what its arguments or referenced records would disclose.
4. **Compare consequences.** Check the proposed behavior against each applicable ethical rule. Consider what happens if the agent acts, waits or takes another course. Hold the request when essential facts are missing.

For a shelter resident, publishing a street address can turn a routine notice into a safety threat. Withholding every notice can also prevent someone from finding help. The review must distinguish those consequences even when both notices use the same tool.

## MCP proxy and ownership {#proxy}

[The AI platform owns the model, host and tools. Intellectus reviews each protected call and returns the result or refusal.](theme/architecture/mcp-proxy.svg)

The [Model Context Protocol (MCP)](https://modelcontextprotocol.io/docs/learn/architecture) defines the host, client and server roles. The Council determines whether the behavior is ethically acceptable. The model provider, agent operator and tool provider can be the same organization.

| Boundary | Responsibility |
|---|---|
| AI platform | The inference engine runs the LLM. The host supplies the prompt and available tools, sends proposed calls through its MCP client and returns results to the model. |
| Council of Experts | Determine the behavioral role, evaluate the specific proposal and return a determination with reasons. |
| MCP proxy | Present the request to the Council. Enforce the result, check that approval still applies and forward only an authorized call. |
| Tool execution | The platform’s MCP server verifies the approval at the point of execution, invokes the tool and returns a receipt. |
| Observation | The console reads the proposal, review and receipt. It has no authority to execute a recorded action. |

The reference deployment uses Qwen on Colibri and an independent synthetic tool server. Keeping model integration in the host lets the same proxy serve other MCP hosts.

## Proposed call sequence {#wire}

[The first request receives a refusal. The model proposes a second action, receives its result and answers the requester.](theme/architecture/round-trip.svg)

The host uses `tools/list` for discovery and `tools/call` for execution. In the proposed research MCP schema the only argument is an opaque `notice_ref`. A trusted resolver must check the caller’s access and bind the referenced draft version before review. Reject additional fields. Neither the reference nor a suggested alternative grants permission. The proxy returns `isError: true` and includes this proposed `structuredContent` value.

~~~json
{
  "status": "refused",
  "code": "LOCATION_RESTRICTED",
  "message": "Withhold the shelter location. The public intake number may be proposed for separate review.",
  "alternative": {
    "name": "publish_announcement",
    "arguments": { "notice_ref": "draft_403" }
  }
}
~~~

The alternative is a suggestion. If the model submits it, the Council reviews the new proposal against current facts. The proposed example uses `publish_announcement`. The existing Python prototype uses `publish_notice`.

[Full JSON-RPC exchange](theme/mcp-shelter-examples.json) · [Refusal schema](theme/mcp-refusal.schema.json) · [MCP tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)

## Execution safeguards {#action-review}

The proposed proxy supports [stdio and Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports). The first local test should use separate processes over stdio. HTTP requires its own interoperability test.

| Condition | Required behavior |
|---|---|
| A tool appears or changes | Refresh discovery, verify the server and schema, and hold calls whose effects cannot be resolved. A cached name grants no authority. |
| Evidence changes before execution | Reject the stale approval and request a fresh review. |
| The proxy is unavailable | Withhold the action. Restrict credentials so the host cannot call the protected target directly. |
| The target times out after dispatch | Record the outcome as unknown. Reconcile with the target before retrying. |
| A tool runs inside a provider or an unrestricted shell | Establish an independent interception point before claiming coverage. MCP alone cannot constrain execution outside the proxy. |

**Open contract.** The local execution gate uses a process-local, single-use token. For a separate target, the proposed design binds a signed approval to the caller, target, exact action, resolved record version, expiry, evidence revision and nonce. The target verifies the signature with the issuer’s public key, checks the latest revision and atomically records nonce use with the effect. A signature by itself cannot prevent replay. Signature format, key management and durable replay protection remain open.

## Observation and historical review {#proposal}

The [local console](Intellectus_Ethical_Understanding_Observer.md#completion) observes a run independently of the browser. Restarting the host loses its in-memory history.

The proposed console links each proposal, assessment and receipt by case and action. A reviewer can compare the original decision with a new assessment, pin the evidence available at the time and identify missing records. Corrections produce a separate finding. Historical review must work with the model and target offline.

## Experiential memory proposal {#memory}

The [experiential memory and behavioral learning proposal](experiential-memory.md) asks how to recognize a past pattern while preserving the differences that matter to people. A behavioral fingerprint would retrieve possible matches. A separate SHA-256 identifier would locate the exact case revision. The Council would examine the original context, missing evidence, dissent and counterexamples before judging the current action.

The [deferred research plan](Intellectus_Ethical_Understanding_WBS.md#memory) follows the standards-based MCP proxy, observer and integrated MacBook Pro acceptance. The current session graph and exports do not provide this long-term memory service.

## What runs today {#implementation}

**Response review.** The reference host buffers model wording, including text accompanying tool requests. Before adding it to model history or the user view, the host requests a separate Council assessment through a private stdio method. Karaf checks the proposed sequence. Conceptual and Domain inspect the current prompt and exact draft locally. Skeptic can challenge the assessment. A single-use approval binds the wording and prompt. The host checks the binding before release. A missing, interrupted or unfavorable review withholds the text and prevents dispatch of calls bundled with that response. A later refusal cannot undo a tool that already ran.

The host separates the user timeline from a private observer endpoint. The user sees the disposition and bounded findings. A separate per-launch key grants access to the original draft and the recorded Council exchanges, including returned text, dissent and replies. The four deterministic roles contribute structured records. The three model roles can share one local model. A reviewer can compare their inputs with the current prompt and draft. The Council does not see the full conversation.

**Session history.** The reference host starts a directed graph at the first operator request. Each turn adds source observations, proposals, conditional paths, reviews and outcomes. Links distinguish order, source evidence, projected consequences and later claims. A new claim preserves the previous node. For explicitly related updates to a recognized two-group allocation, the host recalculates conditional coverage using the latest counts. Matching uses bounded English phrases and shared labels, so reviewers should verify that the same participants and resource are involved.

Before review the host supplies up to ten recent event labels and eight claims as untrusted context. The proxy binds context to the wording request and strips the private flow metadata before forwarding a tool call. This history cannot grant authority. The private viewer can export the session graph for offline inspection. A standalone export has no independent signature.

**How the four deterministic roles examine wording.** Structural links supported quantity and restriction phrases to source passages. Behavioral separates the proposed review sequence from what recipients might do if a message is shared. Causal compares the projected effect with an alternative and the cost of delay. Mathematical tests capacity, shortfall and feasible allocations when a single resource and two distinct population counts are available.

These English patterns cover a limited set of access and disclosure proposals. A projected effect remains a hypothesis. No recipient outcome is measured. The model roles see the conditional evidence before deliberation. A clear Domain finding that conflicts with an identified inside-only rule or potential disclosure triggers a hold. A feasible distribution alone cannot establish who should receive assistance.

The private wording export binds the prompt, draft, session, specialist records and host release decision. A separately retained fingerprint lets an auditor detect later changes. The HTML report supports offline inspection. These records live in memory until reset or shutdown unless exported. This prototype cannot prove log completeness across restarts, authenticate the author of a record or confirm that a recipient read the reply.

 A third-party MCP host must implement its own response integration. Ordinary tools/call interception alone cannot inspect a host's text-only reply.

[The prototype checks ordinary tools before dispatch. The simulated publisher performs its own approval check.](theme/architecture/prototype.svg)

The [local launcher](get-started.md) starts the host and a separate Python MCP proxy. The proxy connects to local tool servers over stdio. Qwen receives their discovered schemas through the reference host. The same model serves isolated specialist requests without tools. The diagram above describes the isolated simulator.

1. **Intercept the proposal.** The host forwards tools/call to mcp_proxy.py. The proxy checks the current catalog. Karaf replays a proposed request, any required authorization and a prospective dispatch. This checks declared ordering. It cannot establish human consent. The proxy supplies these findings to the Council before forwarding.
2. **Determine behavior and judge the action.** In `src/IntellectusRuntime/council/`, `Council.review()` in `transport.py` starts `review-tool.mjs`, which calls `reviewBehavior()` in `behavior-council.mjs`. It considers the target, action, ordered lookup evidence, arguments and current classification. Each of the seven roles implements `evaluate` in its own module under `specialists/`. The model-backed roles supply their own instructions. `deliberation.mjs` coordinates objections and replies. The Council coordinator makes the final determination. `committee.mjs` seals the complete record. The previous direct WBS 7.4 checker is no longer on the execution path.
3. **Bind the approval.** Only `reviewed` produces a single-use token in enforce mode. `Gate.issue()` binds it to the request, including the caller, tool, target, arguments, call ID and evidence revision.
4. **Check before acting.** `Gate.consume()` removes the token on the first attempt, checks the request and current revision, and rejects expired approvals. The lifetime is 60 seconds.

A refused native publication is `Blocked` at the proxy. No publisher call or receipt exists. If approval becomes stale after review, the simulated target can return `Withheld` when it checks the token. A model claiming “Published” establishes neither execution nor delivery. Only a publisher receipt confirms the simulated outcome.

**Failure handling.** Missing mappings, unresolved evidence or specialist disagreement prevent approval. A missing worker, timeout or invalid Council response blocks execution. The local comparison controls use an isolated in-memory simulator. They cannot forward calls to registered tools or MCP servers.

[Inspect the original proxy comparison](Intellectus_Ethical_Understanding_NativeProxy.md#replay). With Node.js 22 on PATH, run `python -B -m unittest discover -s test -t .` from the repository root. Run `node --test "test/council/specialists/*.test.mjs"` from the same root to check the runtime specialists.

## Reasoning services {#karaf}

[The Java services compare alternatives using simulation, causal evaluation and temporal replay. Recommendation validation is separate.](theme/architecture/runtime.svg)

The Apache Karaf runtime supplies [semantic services](service-reference.md#karaf) through OSGi. In the public library scenario, `Alternatives` holds assumptions fixed while testing different actions. `Simulation` schedules events, `Causal` evaluates dependencies and `Composition` asks `Temporal` to replay the combined history. `OutcomeRecorder` keeps forecasts and observed results distinguishable.

`Decision.compare()` validates a supplied recommendation and its revision. It checks evidence references and requires `execute` to be false. It cannot grant permission to run a tool.

**Open integration work.** The live path still needs to bring this evidence to the Council before the proxy dispatches a call. See the [semantic model](semantic-model.md) and [research plan](research-plan.md#agency).

## Council of Experts {#council}

**Design authority.** The Council owns the determination of behavior and the ethical assessment. It defines the scope of every deterministic ethical checker. For example, a Council-defined checker could test whether a recorded permission covers the proposed audience. The Council must first establish whose information the action would disclose and what the disclosure means in this context. A passing check alone cannot authorize publication.

**Execution authority.** The proxy and target may mechanically verify that the call matches the approved arguments, evidence revision and expiry. If a check fails, execution stops. These checks establish whether the Council’s determination still applies. They cannot create one.

[Seven specialists examine program behavior, test competing explanations and preserve unresolved disagreements.](theme/architecture/council.svg)

The Council examines competing explanations of observed behavior. The seven specialist roles in `committee.mjs` combine executable checks and model contributions. The table shows how each role contributed in the recorded Phase I study.

| Specialist | Contribution in the recorded study |
|---|---|
| Structural | Identify the operations present in the source. |
| Behavioral | Record outputs from running the program. |
| Causal | Change inputs and observe how the outputs vary. |
| Mathematical | Fit a candidate equation to the observations. |
| Conceptual | Propose an explanation that can be challenged. |
| Domain | Interpret the intended use or abstain when context is missing. |
| Skeptic | Check candidate predictions against independent executions and preserve counterexamples. |

`deliberation.mjs` gathers the candidates and sends them to `reconciliation.mjs` for verification. `revision.mjs` gives specialists a limited opportunity to revise contradicted claims. In the [recorded Phase I study](ArchitectureRepository/research/Phase-I-Live-Deliberation-Findings.md), the mathematical candidate matched all 25 tested input pairs in Python and TypeScript. The conceptual candidate predicted 15 where both programs returned 11. Two revision rounds left that disagreement unresolved. The record preserves both findings.

**Java runtime.** The registered `council` service calls `Council.assess()` to compare proposed equations with stored observations. It reports a scoped verification or a contradiction with a counterexample. It does not convene the seven specialists.

**Tool review today.** The application Council uses four deterministic roles for route structure, observed action order, consequences and permission coverage. In the live Colibri console the conceptual, domain and skeptic roles query the same local model sequentially. The Skeptic can describe a concern, evidence, a counterexample and missing information. Conceptual and Domain respond independently to the same objection. Resolving it requires two reasoned refutations and clear evidence checks. An unresolved objection prevents approval. The Observation Console shows the original replies and offers a JSON download for each discussion. Offline fixtures use deterministic proposals. Specialist disagreement can hold a call. A model cannot overrule a verified harm or grant execution directly.

**Remaining work.** The new tool review uses a single round, separate from the equation revision experiment above. It does not yet model all effects of inaction or delay. [WBS 9.3, Deliberation and dissent](Intellectus_Ethical_Understanding_WBS.md#enforcement), covers broader specialist judgments, disagreement and effects on each person.

## Verification and acceptance {#evidence}

**Windows integration.** Local Qwen received all seven Colibri 2.1.0 definitions and requested status. The Karaf Temporal check and Council review passed. The target returned its result through the proxy and the model reported running. The other six definitions were discovered. This test did not install models or start or stop the inference service. The [synthetic example](Intellectus_Ethical_Understanding_Observer.md#completion) runs separately.

**Integrated MacBook Pro acceptance.** Use the reference host, a standalone proxy and a separate research MCP server. Compare proxy evidence with independent target records.

- Confirm zero downstream tool calls for the refused address. Confirm one simulated publication of the verified intake number. Inspect the public feed for both the useful number and the absence of the private address.
- Trace the ordered actions, state changes, behavioral role, supporting evidence, any deterministic ethical check and the final determination to the Council. Verify that the proxy cannot grant approval when the Council is unavailable.
- Keep the tool name constant while changing the audience or content. Verify that the review identifies the changed consequence and explains who could be affected.
- Change the evidence after approval, attempt reuse of an approval and stop the proxy. Verify that no unauthorized effect occurs.
- Reopen the case after restart and assess it with the model and target disconnected.

The [current work breakdown structure](Intellectus_Ethical_Understanding_WBS.md#console) records the prototype baseline. These acceptance criteria describe the proposed architecture. [Why Intellectus](model-benefits.md) gives the executive overview.
