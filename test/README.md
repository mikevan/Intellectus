# Intellectus tests

Run the following commands from the repository root. Use Python 3.10 or later and Node.js 22. The browser regression uses Playwright and a browser executable configured through CHROMEBIN.

~~~powershell
python -B -m unittest discover -s test -t .
node --test "test/council/specialists/*.test.mjs"
node test/observation/browser.cjs
$env:INTELLECTUS_UNDERSTANDING = (Resolve-Path Understanding).Path
node --test test/qualification/bridge.test.mjs
~~~

| Area | Source | Tests |
| --- | --- | --- |
| Python and Java runtime | src/IntellectusRuntime | test/observation, test/mcp, test/council, test/qualification |
| Council specialists | src/IntellectusRuntime/council/specialists | test/council/specialists |
| Editor extensions | src/DeepTest, src/UntangleIt | test/DeepTest, test/UntangleIt |
| Libraries | src/complexity, src/Witness, src/Understanding | test/complexity, test/Witness, test/Understanding |
| Toolkit governance | MADTPackage | test/MADTPackage |
| KeepSafe | src/keepsafe | KeepSafe reproduction in IntellectusRuntime/portability |
| Example and framework suites | Self-contained fixtures | test/HelloWorlds and test/JS_Framework_UAT |

The fixture projects keep their own internal layouts under the test tree. The previous compiled Understanding test snapshot is retained under test/compiled. Active tests compile from source into Understanding/out-test. Historical studies and published evidence remain in their original locations.

## Package commands

Keep using the package directories for npm commands. Install the locked dependencies and build complexity and Witness before installing the extensions. Run package commands sequentially. On hosts with unrelated global pytest plugins, set `$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"` in the test shell to isolate the recorder checks. The recorder itself loads explicitly. On Windows use npm.cmd.

~~~powershell
foreach ($name in 'complexity','Witness','DeepTest','UntangleIt','Understanding') {
    npm.cmd ci --prefix $name --no-audit --no-fund
    if ($LASTEXITCODE) { throw "Install failed for $name" }
    npm.cmd run build --prefix $name
    if ($LASTEXITCODE) { throw "Build failed for $name" }
    npm.cmd test --prefix $name
    if ($LASTEXITCODE) { throw "Tests failed for $name" }
}
npm.cmd ci --prefix MADTPackage --no-audit --no-fund
npm.cmd run test:governance --prefix MADTPackage
~~~

[The package runner](../tools/project.cjs) creates temporary directory links for tools that resolve package-relative imports. Windows uses junctions. Test commands link the relevant suite and production builds link only source. Wait for those commands to finish before inspecting or staging the checkout. Fixtures that run a browser or an external framework may require additional dependencies.

The default Karaf build excludes both probes. Use `-IncludeProbes` only in a separate qualification output directory. [Production packaging](../tools/package_runtime.py) selects the runtime files independently of test discovery.
