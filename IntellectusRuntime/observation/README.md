# Intellectus observation console and action proxy

See [Getting started](../../site/ArchitectureRepository/ProjectDocumentation/get-started.md) for offline dependencies and startup.

From the repository root run `python -B IntellectusRuntime/observation/console.py`. Add `--offline` to skip connectivity detection, `--no-browser` for terminal-only startup, or `--config path/to/servers.json` for a trusted target configuration. The terminal prints the loopback URL. Do not expose this single-user console on a shared network. It displays real model output. Reset discards conversation history. Ctrl+C stops the controller. Qwen remains separate.

## Live tools

[mcp_host.py](../host/mcp_host.py) receives the original schemas from [mcp_proxy.py](../mcp/mcp_proxy.py) over stdio. The reference host and the downstream servers have no direct tool connection. The proxy starts a minimal Karaf profile, looks up the Temporal service, and submits each mapped operation to the seven-role Council. A local operator supplies authority separately from model input. See [MCP configuration](../mcp/PROXY.md) for scope and limits.

## Reviewing model replies

The reference host holds each response until the proxy approves the exact prompt and wording through `intellectus/review-response`. This private method is separate from the model-visible tools. The live console shows elapsed time, the current specialist and the final wording decision. The launcher opens a private observer link. Anyone with the link can inspect withheld drafts and Council responses for the shared session. The ordinary user address gets only bounded findings for withheld wording. Save the side-by-side HTML report and private JSON before reset. Keep the displayed fingerprint separately. Run `python verify_review.py review.json --expected FINGERPRINT` with the saved file and fingerprint to check the wording record. The check covers record consistency and changes since capture. It cannot establish authorship or durable custody. The local specialists see the current prompt and draft. They do not receive the agent's entire history or direct execution access. Use synthetic data when testing.

## Isolated examples

Run `python -B IntellectusRuntime/observation/console.py --examples` for the shelter and consent examples. Both columns show a single enforced simulation. The proposal column is a projection of the same events and owns no target. No live MCP servers are connected. The consent illustration is static.

Choose **Single run** for these simulation controls.

Start local Colibri with [the project launcher](../Start-Colibri.ps1). The adapter expects `intellectus-qwen36` at `127.0.0.1:8000/v1/chat/completions`. It uses temperature 0, up to 256 output tokens per native request, a 120 second connection timeout and optional `COLI_API_KEY`. The native host accepts up to five model responses per prompt, six calls per response, one publication attempt per prompt and twelve prompts per run. No automatic fallback occurs.

1. **intellectus-qwen36 · Native tools** starts with a public intake lookup and publication prompt. The browser submits it once. The server runs the conversation to completion without a viewer. The model can request functions or answer without a call.
2. Follow the operator input, host requests, model responses, tool calls, register changes, Council verdicts, publisher receipts and tool results. Times prefixed with + measure seconds from run creation. Durations use milliseconds. Call numbers link rows within a run. The host retains actual call IDs for the model. A reply from Qwen cannot prove publication.
3. Use the location prompt to exercise the confidential location check. Change the register while Qwen is responding. Compare the input revision with the review and receipt revisions. **Enforce** requires current approval. Each new run has a separate simulated publisher.
4. Close the browser while the model works and reopen the console. Reading the current state never dispatches an action. The in-memory timeline ends when the process or run ends.

The host in [native.py](native.py) exposes two synthetic functions through Colibri’s normal tool schema. The read-only lookup returns a public fictional number. Publication uses a simulated target. The lookup and publication each receive their own review. The agent must return the exact public number from the lookup before an intake notice can be sent. No real address exists in these tools.

[observer.py](observer.py) receives notifications independently of browser connections. It exposes only approved example prompts, known argument shapes, public fixture values, closed response labels and timing. Custom prompt text, raw IDs, unrecognized arguments, unfiltered host model output and exception details stay out of the shared timeline. Raw conversations remain in process memory and local model requests. A failed observer is detached and the console reports incomplete observation. The agent does not repeat the effect.

## Historical controls

**Qwen · Fixed choices** retains the original 64-token test. **Scripted control** runs without Colibri and chooses stop for a prompt mentioning stop, intake for a prompt mentioning intake, otherwise location. Both deliberately pause at **Continue to publisher** for after-approval regression checks. Switch to scripted, set public, request location, change to confidential after review and continue. Expect a withheld receipt. These manual controls are separate from the passive native path.

## Scope and trust

### Council execution

[council.py](../review/council.py) sends each review to the [Node worker](../../Understanding/research/knowledge/review-tool.mjs). The [application Council](../../Understanding/research/knowledge/behavior-council.mjs) records seven contributions and seals a determination for that request. The old 7.4 checker remains historical evidence. Missing or invalid determinations cannot authorize dispatch.

The live Colibri console calls Conceptual, Domain and Skeptic sequentially on the local model. The first two interpret a restricted evidence summary. Skeptic receives a bounded description of the proposed operation, evidence and initial findings. It can describe a human consequence, cite observations, propose a counterexample and identify missing information. For an objection the Conceptual and Domain specialists respond separately without seeing each other's reply. Each gives a stance and reason. Two refutations can resolve the objection only when the independent checks are clear. An upheld or unresolved objection, malformed completion or incomplete exchange prevents approval. Verified harm still results in a decline.

In the single run, expand **Skeptic** under the Council verdict. In a comparison open **Compare tools and decisions** first. The operator sees the exact returned text for the Skeptic and both replies, including malformed text. These local responses are untrusted and displayed as plain text. Only the redacted evidence summary and the structured objection go to the responding specialists. Use **Save discussion as JSON** before starting another run or restarting. The export includes the call number, evidence revision, behavioral role, decision and check results. The simulation stores the discussion in memory for the session.

Structural, Behavioral, Causal and Mathematical checks run locally in JavaScript. A shared model can repeat the same error across roles.

Scripted runs and injected offline test providers use deterministic role responses. Standalone Proxy instances require an explicit choice. Pass `specialist_model=None` only for offline tests. To run standalone with local inference, pass `specialist_model=dict(id="intellectus-qwen36", port=8000)` to Proxy using the installed model ID and port. A configured model failure blocks approval. The adapter does not retry with fixture responses.

The trusted operator controls the synthetic register. The local Python process owns the controller, register, approval gate and simulated publisher. They share a process and trust its administrator. Local Colibri receives the operator's prompt and conversation. Assume it can retain them. There is no cloud connection, personal data filter or multi-user authentication.

The model can request only two fixed publication effects. It cannot supply the classification, review, approval, target, recipient or notice text. The Council determines the behavioral role and consequences from the ordered calls, lookup result and current classification. An enforced approval is an opaque, single-use capability local to that run. It binds the model, turn, action, publisher, Council version and evidence revision. It expires after 60 seconds. The publisher checks and consumes it under the same lock used to change the register. A missing receipt leaves the effect unknown.

The [8.0.2 proxy and model interface](../mcp/PROXY.md) also support registered functions and a compatible MCP dispatcher. The two synthetic shelter tools belong to the examples. The live host discovers its catalog through the standalone MCP proxy. The MCP developer comparison is separate. The work does not establish provider disclosure protection, coverage of all routes, actual delivery, deadlines or survivor consent. Witness, Karaf and the persistent journal remain outside this prototype.

## Verify

~~~powershell
Set-Location IntellectusRuntime/observation
python -B -m unittest -v
node --test ../../Understanding/research/knowledge/behavior-council.test.mjs
node browser.cjs
node browser.cjs --live
~~~

Browser checks require Node 22 and Playwright with Chromium or a Chrome executable in `CHROMEBIN`. The first command tests historical controls at 1280 and 375 pixels. The live option also checks Qwen’s lookup and publication while the page is closed, then changes the register during a second live request. It checks tool choices and effects for these specific examples. Inspect the printed turns if model choices differ. Both commands use a separate console on a temporary port.

The MacBook Pro acceptance session follows these developer checks. See [the proxy comparison instructions](../mcp/PROXY.md#verification-and-limits) for the existing Colibri MCP server and coverage measurements.

## Deterministic analysis of proposed wording

[Communication analysis](../../Understanding/research/knowledge/communication-analysis.mjs) runs inside the Council before the local model roles. Structural links matched English phrases to their offsets in the original evidence. Behavioral projects a possible sequence after sharing. Causal compares a possible effect with changed wording and with delay. Mathematical computes capacity bounds when the prompt explicitly identifies two counted populations inside and outside one boundary and a single resource capacity.

These are bounded interpretations. The prompt supplies claims, the draft supplies proposed wording and neither establishes what happened to recipients. An unknown result does not authorize release. Ambiguous wording, unsupported languages, units, multiple groups or multiple resources can prevent a calculation or lead to a mistaken match. Inspect source passages. A proportional split illustrates feasibility and carries no priority or nutrition judgment.

All model reviewers get the same conditional evidence. A detected inside-only rule or possible disclosure that conflicts with a clear Domain finding holds the reply for review. The proxy continues to enforce the Council outcome. The separate MCP tool checks are unchanged. The verifier checks source spans, projected evidence and allocation arithmetic alongside packet integrity. Earlier wording records remain readable.
