# Intellectus Runtime 0.3.5

For the local Qwen experiment, see the [observation console](../src/IntellectusRuntime/observation/README.md), [Council of Experts](../src/IntellectusRuntime/council/README.md) and [standalone MCP proxy](../src/IntellectusRuntime/mcp/PROXY.md). The reference host connects through the standalone MCP proxy to the local Karaf Temporal service and Council. The optional examples use an in-memory publisher.

Karaf hosts the integrated runtime. The OSGi API exports LinguisticAdapter and SemanticService. Language providers use the language property. Semantic providers use contract=1 and engine=decision, temporal, composition, causal, simulation, alternatives, outcomes or council. Each service is a separate bundle. The KnowledgeStore service stores write-once documents in its bundle data directory. Production bundles exclude the command and journal probes. For the interactive commands below, build a separate qualification set using `-IncludeProbes`.

## Build and install

The Windows replay used JDK 17, Karaf 4.4.13, PowerShell 7, Python 3.14.2, Node 22.23.2 and npm 10.9.8. From the repository root, install the locked dependencies in a clean checkout and build the bundles.

~~~powershell
python test/qualification/dependencies.py
npm.cmd ci --prefix Understanding --ignore-scripts --no-audit --no-fund
./IntellectusRuntime/Build-KarafBundles.ps1 -IncludeProbes -OsgiJar "$env:KARAF_HOME/lib/boot/osgi.core-8.0.0.jar"
$env:KARAF_OPTS = '"-Dintellectus.root=' + (Get-Location).Path + '"'
& "$env:KARAF_HOME/bin/karaf.bat" client
~~~

Use a clean instance. Set JAVA_HOME and KARAF_HOME first. The provider scripts and Understanding tree must remain in place. Only the language adapters invoke Node. Set intellectus.node to override the executable. In the local shell, substitute the features URI printed at build time.

~~~text
feature:repo-add '<printed URI>'
feature:install intellectus-runtime
intellectus:adapters
intellectus:engines
intellectus:invoke council '{"candidates":[{"type":"affine-integer-v1","intercept":"7","coefficients":["3","-2"]}]}'
~~~

For individual installation use intellectus-python, intellectus-typescript, intellectus-temporal, intellectus-decision, intellectus-composition, intellectus-causal, intellectus-simulation, intellectus-alternatives, intellectus-outcomes and intellectus-council. Install temporal before invoking composition. Stop a specific bundle with bundle:stop intellectus.temporal and restore it with bundle:start intellectus.temporal. The aggregate feature can keep dependencies installed. A registered composition provider rejects calls without its temporal dependency. Never interpret registration as a health check.

## Request contract

Pass one UTF-8 JSON object to SemanticService.invoke. The registry selects the highest-ranked compatible provider. Never pass executable source as a semantic request.

| Engine | Input | Output |
|---|---|---|
| decision | original and revision WBS 1.4 library packets | linked flag and both choices |
| temporal | schema, trace, packet from WBS 2.1 | final state by party |
| composition | schema, contract, modules, packet from WBS 2.2 | composed trace, unmet goals, links and hashes after temporal replay |
| outcomes | outcomes/1, operation, id and (for record) comparison and forecasts | write-once record with per-party measures and complete traces |
| alternatives | alternatives/1, packet, schema, model, evidence, uncertainty and scenarios | matched policy runs for each joint setting |
| simulation | simulation/1 version, schema, packet, model, world and option | generated trace, unmet goals, dispatch decisions, resource ledger and queue waits |
| causal | operation, model (causal/1), original packet, and either intervention for evaluate or evidence (uncertainty/1) and case for explore | packet and model digests, units, values and active edges for evaluate, or joint traces, possible outputs and unresolved questions for explore |
| council | candidates array of 1–6 affine-integer-v1 proposals | initial assessment and any revisions on the fixed 25-input domain |

Domain rejections raise IllegalArgumentException. A missing provider is an infrastructure failure. The eight semantic services execute in Java. Composition submits its generated trace once to the active temporal service and compares the returned state before releasing a result. The council checks supplied candidates against 25 archived observations. It cannot make new observations or contact a model.

## Causal requests

Use the public library profile and the original decision packet. The evaluate operation takes a map from node ID to unit and value. Overriding notice changes an observation. Overriding dispatch also changes the slot balance. The explore operation accepts hold, authorized, wait, remaining and set. A null dimension expands its declared options while an absent field fails. Enumeration is capped at 10,000 combinations and produces no probabilities. Read each joint trace before combining results.

The replay inventory maps each line of causal.in to the corresponding result in causal.out. Direct Java outputs are in causal.direct.json. Requests use only public inputs. Keep independent answers and scoring outside Karaf. The 3.3 checks validate schedules and dispatch decisions supplied by the fixture. The simulation provider separately schedules each requested option. It uses the original packet for identity and scope. The public 3.3 routing profile supplies the timing rules.

## Discrete events

Set version to simulation/1. Choose action (try fallback, then repair if denied), alternative (wait for repair after the branch trip) or inaction (no mobile retry). Supply world.failed and world.authorized as booleans, branch_minutes as the travel duration, release_delay as the delay from minute 690 and repair as a minute or null. All times are whole minutes within one day. The request carries no expected schedule. The service derives resource demand from the temporal schema, processes completions before admissions and starts feasible jobs in ready-time and identifier order. It evaluates retry gates using the causal provider. Composition submits the generated history to temporal validation before any result is returned. See recorded/simulation.in for complete requests.

## Matched alternatives

The alternatives engine sends the public evidence and uncertainty dimensions (hold, authorized, remaining) through causal exploration. A prior booking was released and its dispatch cancelled. The capacity left by that booking governs access to a backup slot. Ordinary repair uses the primary route. Supply scenario IDs, failed, branch_minutes, release_delay and repair. Each row fixes the scenario and one joint setting across all three policies. The maximum is 64 rows. No output is returned if a row fails validation or a required service is absent.

Availability describes the first requested response. A blocked backup can still lead to repair. Each option reports the actual response, arrivals and full simulation record. A null arrival means no arrival that day. See recorded/options.csv for the compact comparisons. This profile gives no probabilities or preferred option.

## Replay and measure on another machine

Use a Windows checkout or extract the evidence archive, set JAVA_HOME to JDK 17.0.20.1 and install dependencies as above. The archive includes the compiled Understanding tree. Supply the original Karaf 4.4.13 binary ZIP. Run from the extracted root.

~~~powershell
python -B test/qualification/karaf.py C:/path/to/apache-karaf-4.4.13.zip --measure
~~~

The runner prints its new temporary directory, builds fresh bundles, starts a local instance without SSH or management features and compares all requests to original WBS expectations. Direct.java uses the same class files. JaCoCo captures one trace per direct test plus one Karaf trace. Report.java verifies their union, counts branches and estimates Java depth using javac syntax trees. DeepTest scores the lines, crediting the integration trace only where no direct case hit. Java complexity and route analysis are unavailable.

The same command runs the Node test suites with Witness and DeepTest. Compare coverage.json and the four detailed reports with recorded/. Inspect tests.json, per-test/, java-lines.json, witness.tap, attribution.json, console.log, trial.ndjson and each engine's input, expected and actual output. Only test runs set intellectus.replay. Omit --measure for integration alone. The historical archives preserve the earlier research implementations.

## Outcome records

Install intellectus-outcomes to include the comparison chain and store. Send a record operation with a unique lowercase id, a complete alternatives/1 request under comparison and forecasts indexed by scenario id, option and party. Each forecast is the probability of on-time delivery in [0,1], supplied before the run and held fixed across settings. Read with {"version":"outcomes/1","operation":"read","id":"run-matched"}. The store retains records across bundle restarts in the same installation. A fresh installation starts empty.

The public timetable ends at minute 1440. Missed deadlines cannot be undone. An eventual delivery restores access. For an outstanding delivery the loss is a lower bound and recovery time is unknown. See test/outcomes.py for executable examples and expected results derived from the archived 4.2 comparison.

## Dependency trees

The simulation service also accepts tree/1 for WBS 4.4. Edge i connects parents[i] to node i+1. Each option defines the processing capacity and a child whose incoming edge waits six extra ticks (zero disables the wait). A leaf requests one processor for duration ticks. Break ties by party ID in lexical order. Tree arrivals are uncensored. The evaluation harness applies the observation horizon and deadline and records each party separately. This deterministic profile uses the runtime event queue. It has no language model or library-specific booking rules.
