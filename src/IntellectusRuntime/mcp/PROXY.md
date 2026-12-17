# Local MCP deployment

The default console starts a separate stdio server and connects it to the installed Colibri MCP server. To use the standalone server in a local MCP host, set KARAF_HOME, start the configured Qwen service and register the command `python -B src/IntellectusRuntime/mcp/mcp_proxy.py` from the repository root. Only register the proxy in that host. The server defaults to offline. Use `--online` only when network operations are intended. The reference launcher's connectivity check supplies this flag automatically. No external model SDK is required.

The supported interface is the MCP tools subset over stdio. It negotiates initialization, lists tools, refreshes the catalog and forwards approved calls and target results. Names must be unique across servers. Clients refresh with tools/list. Discovery does not imply authority. Unmapped tools remain visible but cannot execute. A backend application that independently registers another route could bypass this deployment. Colibri's unmodified target does not independently validate signed tokens. This is not OS containment.

## Operator configuration

An optional `--config` JSON file replaces the default server list. It is trusted startup configuration, never model input. Each command is an executable and argument array. Use absolute paths to locally verified programs. For example, the following settings authorize review of one specific log read per proxy process. Remove grants to disable it. Restarting with the same file renews its grants. Never store sensitive arguments in source control.

~~~json
{
  "colibri": {
    "command": ["python", "-B", "/absolute/path/to/mcp_server.py"],
    "profile": "colibri",
    "grants": [{"name":"logs","arguments":{"which":"server","lines":2}}]
  }
}
~~~

Use the colibri profile only for the verified Colibri server. Status and the default hardware and model recommendation reads need no extra grant. Nondefault directories, diagnostic logs, installation, start and stop require an exact name and argument match. A grant is consumed on dispatch, even if the result is lost. Installing can download large models. Stopping Colibri may interrupt subsequent reasoning.

For another local server omit profile and supply effects keyed by tool name. Each effect describes operation, activity, area, health, safety and requiresNetwork. Supported operations are read, modify, send and change-access. Supply the consent evidence described below for a disclosure. A custom tool always requires a matching grant and defaults to requiring online mode. Only use verified evidence. If conditions can change outside the session this static mapping is insufficient. Do not connect such a target without an authoritative resolver.

## Isolated native adapter and developer checks

# Native tool proxy and model interface · 8.0.2

Intellectus checks actions at the host that executes them. A model requests a tool in its usual format. It never needs to choose a separate review tool or issue its own approval. The host supplies the catalog, verified tool facts and the real handler. The viewer has no execution role.

## Model boundary

[model_api.py](../host/model_api.py) defines the common text and function-calling contract. A provider implements `model_id` and `stream(history, tools)`. The provider receives ordered Turn objects and the current Tool definitions. It yields text fragments and complete Call objects. A normal return confirms completion. On truncation, malformed data or interruption, raise an error. The host will not dispatch partial calls.

- A Tool holds the native name, description and parameter schema.
- A Call holds its correlation ID, name and argument text. Preserve the ID when returning the result. Providers without IDs must assign stable IDs within the turn and translate them on the way back.
- A Turn carries role, text, calls and, for a result, the call ID and failure flag. Keep provider-specific state such as signatures or continuation tokens in the adapter, scoped to one run. A stateful adapter must be replaced or explicitly reset when starting another run.
- [model_session.py](../host/model_session.py) converts the host’s existing transcript and current catalog at each request. It buffers calls until the response ends cleanly. Its optional text callback is for trusted host code only. The browser receives the observer’s restricted projection.

[Colibri](../host/colibri.py) implements this contract for local Qwen using streamed chat completions. The adapter assembles indexed fragments, checks the responding model and terminal status, and closes the connection on failure. The fixed-choice control retains a separate nonstreaming Colibri client.

~~~python
from IntellectusRuntime.host.colibri import Colibri
from IntellectusRuntime.observation.console import Console

with Console(8765, provider=Colibri(model_id="intellectus-qwen36", port=8000)) as app:
    app.serve_forever()
~~~

The console defaults to this adapter. A different local implementation can be injected without changing Council logic or dispatch. The offline LocalModel in [test_tool_proxy.py](../../../test/observation/test_tool_proxy.py) shows a second implementation. OpenAI, Anthropic and Ollama would each need a tested adapter for their own request format and tool results. Provider-specific features outside text and function calls, such as hosted tools executing inside a provider, are outside this contract. Do not send protected prompts to external services. No cloud adapter or account is configured here.

## Tool boundary

[tool_proxy.py](../review/tool_proxy.py) takes the original dispatch callback from the trusted host. The host retains ownership of discovery and schema validation. The proxy snapshots argument values before [Council review](../council/README.md), binds their canonical encoding and the call ID to a single-use approval, and checks the evidence revision and expiry at execution. The remaining binding includes the caller, action, target, tool name, sequence and Council version. A blocked call returns a structured decision with a next step.

For ordinary synchronous tools, use the following pattern at the dispatch point. The host supplies the resolver and the dispatcher. Do not derive the resolver’s safety judgment from a model assertion.

~~~python
from IntellectusRuntime.review.proxy import Proxy
from IntellectusRuntime.review.tool_proxy import Blocked, ToolProxy

def intercept(host, model_id, resolve):
    guard = ToolProxy(Proxy("enforce", model_id, specialist_model=dict(id=model_id, port=8000)), resolve)

    def execute(sequence, call_id, name, arguments):
        result = guard.invoke(sequence, call_id, name, arguments,
                              lambda checked: host.call(name, checked))
        if isinstance(result, Blocked):
            return host.tool_error(call_id, result.feedback)
        return result

    return execute
~~~

- The trusted resolver maps name, copied arguments and current location classification to a Scope containing the target, action and verified facts. Supply operation (read, send or change-access), area (health, safety or dignity), health and safety evidence. A mapped send requires share permission evidence for the people, purpose and audience involved. Missing mappings hold in enforced mode. A reviewer failure blocks execution. Permissions and state changes must enter through the trusted host.
- Use Agent.register to introduce a native function with a schema, handler and facts resolver. The next model request obtains the new schema. The two built-in shelter tools use the same gateway. The simulated publisher consumes the approval itself, allowing it to confirm withholding separately from a proxy decision.
- For a synchronous read-only iterator use ToolProxy.stream. It opens the iterator only after authorization, preserves chunks and stops before requesting another chunk after a revision change. Consumers must handle a Blocked value. No cancellation can recall a chunk already released.
- The MCP adapter in [mcp_bridge.py](mcp_bridge.py) attaches to a compatible server instance before it receives requests. It leaves protocol negotiation, discovery, progress notifications and response formatting to the original server. It checks tools/call at the worker’s call_tool boundary. An unmapped tool stays discoverable and cannot execute in enforce mode. The developer comparison maps only recommend_models with the default directory.
- The Council owns the ethical checks. Registered handlers and MCP calls require enforced review. Only mapped synthetic effects and a local read were exercised. No model-management privileges are granted to the console. The isolated examples cannot disable review.

## Verification and limits

Run the [observer checks](../observation/README.md#verify) from the repository root. With an existing local Colibri source checkout, also run the following.

~~~powershell
python -B test/mcp/compare_mcp.py C:/workspace/colibri
./test/observation/Measure-Observer.ps1
~~~

The comparison calls the unmodified MCP server and an independently created wrapped instance. It compares complete initialization, discovery, one permitted recommendation and one invalid-argument response. It reports the first difference. Machine capacity can change between reads. It never starts, stops or installs a model.

The lock protects synchronous dispatch in one trusted process. A handler that schedules later work must validate authority at the eventual target. The current implementation cannot enforce an uninstrumented route, protect an external provider’s internal tools, or supply cross-process signatures. Registered handlers and mappings are trusted. A model API adapter cannot make an untrusted host enforce review. The MacBook Pro acceptance check remains separate.
