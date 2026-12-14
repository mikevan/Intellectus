# Fresh-machine installation and portability

Intellectus can be checked out at any writable path. Use Git, Python 3.14, Node.js 22 with npm, PowerShell 7 on Windows, and JDK 17. The verification run used Python 3.14.2, Node 22.23.2, npm 10.9.8 and Java 17.0.20.1. A C/C++ compiler and compatible node-gyp build tools may be needed if the native Node packages lack a prebuilt binary for your platform. npm needs access to the registry for a clean install.

## Windows bootstrap

From any location, invoke the script by its checkout-relative or absolute path. Use the root of your checkout for this example.

~~~powershell
pwsh -NoProfile -File ./Bootstrap-Intellectus.ps1
~~~

The script installs committed npm lockfiles for Understanding, Complexity, Witness, DeepTest, UntangleIt and MADTPackage. It builds and tests Understanding and Complexity, runs deterministic qualification and preflights, verifies the runtime bridge and archived RT-2 through RT-4 behavior, verifies the KeepSafe workflow, and builds and checks the complete public site. Reports and npm cache are under the ignored .intellectus-local directory by default. Use -ReportDirectory to select a fresh report path. Use -SkipInstall after a successful install to rerun checks. Explicit executable overrides are -Python, -Node, -Npm, -Java and -Javac. Select an npm installation paired with the Node version. Pass -OsgiJar to include the OSGi bundle build and -MvsPackage to include the MVS smoke. The bootstrap does not call a live model.

## Linux and macOS

Install Git, Python 3.14, Node.js 22 with npm and JDK 17 from your platform's package manager or runtime distributions. Install a C/C++ toolchain if native npm modules need to compile. From the checkout root:

~~~sh
for component in Understanding complexity Witness DeepTest UntangleIt MADTPackage; do
    (cd "$component" && npm ci) || exit 1
done
for component in Understanding complexity; do
    (cd "$component" && npm run build && npm test) || exit 1
done
export INTELLECTUS_UNDERSTANDING="$PWD/Understanding"
export INTELLECTUS_PYTHON="$(command -v python3)"
python3 -B site/ArchitectureRepository/research/Controlled-Inventory/Control/qualify.py
python3 -B site/ArchitectureRepository/research/P3/preflight.py
python3 -B site/ArchitectureRepository/research/P4/preflight.py
node --test IntellectusRuntime/test/bridge.test.mjs
node IntellectusRuntime/roundtrip/roundtrip.mjs
python3 -X utf8 -B site/scripts/build-site.py
python3 -B site/scripts/check-links.py site/public
~~~

Run the commands in order and check each exit status. Archive replay and application smoke commands below also use Node and Python on these platforms. Windows PowerShell launchers for Karaf and the Vulkan configuration are platform-specific. The Linux and macOS procedures were not executed in the Windows portability run.

## Optional application dependencies

KeepSafe is shipped in keepsafe. MVS is an external dependency supplied as a Python source package with a src directory. Keep it in the ignored .intellectus-local directory or pass another explicit installation path. Create a virtual environment and install the required pathspec version before using it.

~~~powershell
python -m venv .intellectus-local/python
$python = (Resolve-Path .intellectus-local/python/Scripts/python.exe).Path
& $python -m pip install pathspec==0.12.1
git clone https://github.com/mikevan/mvs.git .intellectus-local/mvs
pwsh -NoProfile -File ./Bootstrap-Intellectus.ps1 -Python $python -MvsPackage .intellectus-local/mvs
~~~

On Linux or macOS the venv executable is .intellectus-local/python/bin/python. The original CU-1 comparison pinned MVS commit 176e4d345bd20031abffa42477fc2c8852464547. That commit could not be fetched from the public origin during qualification. For an exact historical replay, supply the pinned source via an authorized archive or Git bundle and verify the revision. The public MVS checkout is useful for a separately identified compatibility smoke.

The portable workflow check uses a fresh output directory and runs structural inspection plus the historical CU-1 smoke obligations. It loads the archived workflow without rewriting it.

~~~powershell
python -B IntellectusRuntime/portability/reproduce-application.py KeepSafe .intellectus-local/keepsafe-smoke
& $python -B IntellectusRuntime/portability/reproduce-application.py MVS .intellectus-local/mvs-smoke --package .intellectus-local/mvs
~~~

## Optional Karaf and archived rounds

Install Apache Karaf 4.4.13 and a JDK if reproducing an OSGi lifecycle. Use the OSGi API JAR from the distribution or the corresponding org.osgi:osgi.core 8.0.0 artifact. Bundle compilation uses javac and jar from JAVA_HOME or from the selected Java installation on PATH. For the current services, set JAVA_HOME to a JDK 17 installation. Verify the pinned dependencies and build the bundles from the repository root.

~~~powershell
python -B IntellectusRuntime/test/dependencies.py
pwsh -NoProfile -File ./IntellectusRuntime/Build-KarafBundles.ps1 -OsgiJar <osgi-api-jar>
~~~

For an independent validation run, use the [Windows replay archive](runtime.md#replay). It includes a separate reference build.

Use explicit dependencies for historical RT-2 through RT-4 lifecycle replay. Supply the archived historical features.xml with its RT2 bundles and compatible experiment configuration. If the features file embeds old file URIs, regenerate or relocate those references in a separate copy. The current bundles have different feature and service names and cannot substitute for historical rt2 features. The monorepo does not contain those historical Java bundle sources or the full historical Karaf configurations.

~~~powershell
pwsh -NoProfile -File ./IntellectusRuntime/portability/Replay-HistoricalKaraf.ps1 -Experiment RT-3 -KarafHome <karaf> -FeaturesXml <historical-features.xml> -KarafEtc <historical-etc> -OutputDirectory .intellectus-local/rt3-live
node IntellectusRuntime/portability/verify-rt-archive.mjs RT-3 run-01 .intellectus-local/rt3-archive
~~~

The archived verifier stages source and results in the chosen new directory and replaces only path and executable defaults in the staged verifier. It re-executes observable checks and reads the preserved Karaf log. It does not start Karaf. Use RT-2 run-03 or RT-4 run-01 for the other archived checks.

## Optional Colibri

Install a compatible Colibri source checkout, Qwen3.6 model, cap-aware Vulkan engine and its shaders using the [Colibri setup guides](colibri-setup.md). Set COLIBRI_HOME to the directory containing c/coli, COLIBRI_MODEL_DIR to the installed model, and COLI_ENGINE to the engine executable. Set INTELLECTUS_PYTHON to a Python executable or leave Python on PATH. The Python executable must be able to start the source launcher. The engine's shaders directory must be next to its executable.

~~~powershell
pwsh -NoProfile -File ./IntellectusRuntime/Start-IntellectusCU2Colibri.ps1
pwsh -NoProfile -File ./IntellectusRuntime/Start-IntellectusA3RecoveryColibri.ps1
~~~

These are alternative serving configurations on the same default port. Stop the previous instance using its service manager or original launcher before switching context. The active launcher checks the reported context and the engine's 3,072 MiB cap confirmation before reporting readiness. An existing matching listener is left in place and must be checked against its own startup log. The original frozen A3 and RT experiment scripts remain evidence. Use the portable tooling for a new installation.

## Published output

The complete website is generated under site/public. Use the link checker to validate navigation, local assets, and archive destinations. The checker does not fetch external URLs or crawl the contents of archived evidence pages.
