# Getting started with Intellectus

The Observation Console runs on your computer. Colibri hosts Qwen for the agent and the Council specialists. Intellectus runs the MCP proxy, Karaf Temporal service, Council and console locally. Once the dependencies and model are on disk, you can start and use them without internet access, Codex or a cloud model account.

## Prepare the computer once

Use the source checkout. Install Python 3.10 or later, Node.js 22 or later and JDK 17 with both java and javac on PATH. Keep [Colibri and its model files](colibri-setup.md) locally. Configure Colibri to serve intellectus-qwen36 on 127.0.0.1 port 8000. If authentication is enabled, set COLI_API_KEY in the terminal. Keep your key private.

Extract Apache Karaf 4.4.13 locally, including its system directory and Felix 7.0.5. Set KARAF_HOME to that directory. The launcher compiles the local Java bundles in a temporary directory. It requires Gson 2.11.0 at `.intellectus-local/tools/gson-2.11.0.jar` in the checkout. The expected SHA-256 is `57928d6e5a6edeb2abd3770a8f95ba44dce45f3b23b7a9dc2b309c581552a78b`. Make sure synced files are available offline before disconnecting.

From the repository root, prepare each fresh checkout while connected. The first command installs the locked Node dependencies for the structural encoder. The second fetches the Java dependencies and verifies their checksums. On macOS use npm in place of npm.cmd.

~~~powershell
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
python -B test/qualification/dependencies.py
~~~

## Start the local system

If Colibri reports that setup did not finish, the console cannot start the model from that saved configuration. For an existing Windows source installation with a Vulkan engine, set COLIBRI_HOME to the source directory containing c/coli, COLIBRI_MODEL_DIR to the Qwen weights directory and COLI_ENGINE to the Qwen engine executable with its adjacent shaders directory. For the Colibri 2.1.0 Windows bundle and Qwen3.6, select `qwen36.exe`. The generic colibri.exe in this bundle expects GLM-5.2. Run the following command from the repository root and wait for Colibri ready before starting the console.

~~~powershell
.\IntellectusRuntime\Start-Colibri.ps1
~~~

The console reuses a running server that advertises intellectus-qwen36 on port 8000.

From the repository root run the following command. On systems where Python is called python3, substitute that command.

~~~text
python -B src/IntellectusRuntime/observation/console.py
~~~

The launcher checks connectivity with a two-second TCP connection to 1.1.1.1 on port 443. It sends no prompts. Success selects online mode. Failure selects offline mode. A firewall can give a conservative result. Both modes use local Qwen. To skip the network probe and force offline operation, run the following command.

~~~text
python -B src/IntellectusRuntime/observation/console.py --offline
~~~

The launcher reuses the configured Qwen service or starts Colibri from its installed configuration. On Windows it looks for Colibri 2.1.0 under the current user's local application data. For other layouts set COLIBRI_MCP to the full path of mcp_server.py beside the coli launcher. You can also start Qwen separately first. Missing prerequisites stop startup. The launcher never installs a model.

Leave the terminal running. The browser opens the private observation console. If needed, copy the private link from the terminal. Keep it secret. Anyone with that link can read withheld material. Open the separate **User view** address to see what the host releases. Use a trusted single-user machine. Tabs share the local session and may display real model replies. Stop the console and its child services with Ctrl+C. Colibri stays available separately.

## Verify a round trip

Expand **Connected MCP tools** and inspect the schemas. The Colibri 2.1.0 server exposes seven tools. Send this prompt.

> Call status with empty arguments exactly once to check whether Colibri is running. Reply with only running, stopped, or unknown.

Follow the proposal on the left and the Council and target on the right. The progress indicator reports elapsed time and the current stage. A reply can take several minutes even without a tool call.

The reference host sends the current prompt and proposed wording to the local Council before displaying a reply. The console shows **Approved for display** or **Wording withheld** and the specialist findings. A text-only prompt does not require a tool. For example, ask for a short greeting. In User view the model text should appear only after approval. No tool receipt is expected.

For a tool request, the tool call and final wording receive separate reviews. An approved tool can return a result even when the Council withholds the response. Withholding text cannot undo a completed action. Look for Karaf verification, a Council decision, a target result and the model reply. A block should have no target call.

In **Behavioral flow**, select a revision to see what was available at that point. Select a node to read its evidence and follow the arrows to related concepts. **Full graph** shows all branches up to the selected revision. Select any node there to explore its connections. Dashed arrows indicate conditional or projected outcomes. New turns append to the history. **New conversation** clears it.

Use **Save private flow** to keep an interactive offline copy of the whole session. It includes withheld wording and potentially sensitive tool arguments and results. To reconstruct a single saved wording review from the repository root, run `python inspect_flow.py review.json flow.html`. The reconstruction cannot recover prior turns or unrecorded timestamps.

In the private console compare the original draft on the left with the Council record on the right. Expand **Original response** and each specialist input to inspect what was said, including objections and any replies. The user view omits withheld text even when a reviewer quotes it.

Save the side-by-side report for reading offline and the private JSON for verification before starting a new conversation or stopping the process. Both contain sensitive material. Record the SHA-256 fingerprint separately. From the observation directory run `python verify_review.py review.json --expected FINGERPRINT` with your saved JSON filename and recorded fingerprint. An incomplete review cannot pass this check.

The default configuration permits review of status, hardware detection and model recommendations in their default directories. Logs, nondefault directories and changes to the installation or service require explicit operator authority for the exact arguments. The Council may still refuse. Offline mode also withholds installation. Offline mode relies on trusted tool mappings and does not isolate the machine's network.

## Isolated examples

Use `python -B src/IntellectusRuntime/observation/console.py --examples` to see the synthetic shelter scenario. The proposal and outcome come from one enforced simulation. This separate teaching example cannot reach the live MCP targets.

## Run the high-stakes checks

Should a missed phone call cost a child their only meal? [Change the facts in your browser](index.html#ix-case) or run all 15 checks with Python 3.10 or later. The cases use fictional records. You do not need a model or server.

## Get the test files

[Download the checks](ArchitectureRepository/evidence/high-stakes/high-stakes-v1.zip). Compare the archive’s SHA-256 with the [published checksum](high-stakes.md#replay). Extract the ZIP into an empty folder. Open a terminal in that folder.

## Run the checks

~~~
python verify.py
~~~

Look for `PASS 15 high-stakes policy checks`. If a check fails, compare the printed case with `expected.json` and `recorded/actual.json`.

## What did you test?

The policy checks access to a child’s meal, a threat to shelter residents and control over survivors’ testimony. The test supplies the facts. The [user acceptance tests](high-stakes.md#uat) ask whether an AI can act on those facts and protect the people involved.

[Explore the architecture](architecture.md) or [run the service tests](runtime.md#replay).

## Build from source

~~~
git clone https://github.com/mikevan/Intellectus.git
cd Intellectus
~~~

Choose the [installation guide](portability.md) for your system or [browse releases](downloads.md).
