# Intellectus portability qualification

**Result** Windows relocation and clean installation passed on the existing workstation. An untouched machine and other operating systems remain untested.

## Setup and commands executed

Base revision was a1296923f7af71e7a9d02d99d7f6e4490f9367f5. A Git archive of committed source was extracted into a new directory with a space in its name, under .git/portability-20261128/Final relocated checkout. The proposed working-tree changes were overlaid. No existing package installation or generated build output was copied. The final bootstrap installed the six root package locks using npm ci. Python 3.14.2, Node 22.23.2, npm 10.9.8, and JDK 17.0.20.1 were found on this workstation. Optional MVS and OSGi inputs were acquired in the same qualification directory. The original MVS checkout, LayerTime environment, Colibri checkout, and historical Karaf installation were not required by the executed checks.

Commands below are shown relative to the monorepo or relocated copy as applicable. The bootstrap records the exact invocations and exit codes in its report directory.

~~~powershell
git -c core.autocrlf=false archive --format=tar -o <qualification>/final-source.tar HEAD
tar -xf <qualification>/final-source.tar -C <relocated-checkout>
git clone https://github.com/mikevan/mvs.git <qualification>/MVS
python -m venv <qualification>/venv
<venv-python> -m pip install pathspec==0.12.1
pwsh -NoProfile -File <relocated-checkout>/Bootstrap-Intellectus.ps1 -Python <venv-python> -MvsPackage <qualification>/MVS -OsgiJar <qualification>/osgi.core-8.0.0.jar -ReportDirectory <qualification>/Verification-Final
~~~

The qualification also ran the JVM-to-Node bridge test with javac --release 17 and java -Dintellectus.root pointed at the relocated copy. It executed the autonomous KeepSafe flow probe from that copy and rebuilt and validated the website after the final setup-guide edits. Changed PowerShell entry points parsed successfully. Full local logs are under .git/portability-20261128/Verification-Final. They are not intended for commit.

## Final observed results

| Check | Result |
| --- | --- |
| Clean npm lockfile installation | Understanding, Complexity, Witness, DeepTest, UntangleIt and MADTPackage passed |
| Understanding | Build passed and 181 tests passed |
| Complexity | Build passed and 104 tests passed |
| Controlled Inventory | 1,518 of 1,518 |
| P3 preflight | 300 of 300 |
| P4 preflight | 60 of 60 |
| Deterministic baseline | 1,878 of 1,878 |
| Runtime bridge and research knowledge suites | 4 and 42 tests passed |
| JVM-to-Node bridge | Passed |
| OSGi bundle build | Passed using the Maven OSGi API JAR |
| Current round trip | 40,004 cases per implementation plus the negative control |
| Archived RT-2, RT-3, RT-4 verification | Passed on 202, 40,004, and 202 cases per tested implementation, respectively |
| KeepSafe and public MVS workflow smokes | 8 of 8 obligations each |
| Autonomous KeepSafe flow | Verified in scope after 14 subprocess observations |
| Website | Full build passed, 34 rendered pages and 1,409 local references checked, zero broken |

The initial relocated run exposed a corpus checkout line-ending conversion and multiple executable matches. The corpus source paths now have an explicit LF policy. The frozen data and its hashes remain unchanged. Executable discovery selects one Python source. A later OSGi run found that the workstation exposed java and javac through PATH shims without jar. The portable builder now resolves the full JDK from the selected runtime or JAVA_HOME and compiles against Java 17.

## Audit scope and remaining prerequisites

The audit covered root build and qualification scripts, GitHub Pages, runtime source and test launch paths, research reproduction entry points, and machine-path patterns in tracked PowerShell, Python, Node, TypeScript and Java files. Current runtime paths are script-relative or configured. Earlier toolkit release verifiers now default to their own checkout. Historical RT-1 through RT-4 scripts, CU and mission runners, frozen acquisition scripts, and generated fixture capture files still contain original path evidence. The portable wrappers operate on staged copies or accept explicit paths. Regenerate tool-generated fixture configuration from the chosen checkout when using the corresponding extension.

The public MVS source was db502d162c1e2b2ff4c4122318b9d68d71c483c7. A fetch of the historical MVS revision 176e4d345bd20031abffa42477fc2c8852464547 failed because the public origin did not expose that object. A source archive or bundle of the exact historical revision is required for historical replay. The public compatibility smoke does not establish the historical result.

RT archive verification re-executed behavioral checks against preserved evidence. Fresh historical Karaf lifecycle replay requires the historical RT2 features, bundles and experiment configuration that are absent from this checkout. The portable lifecycle wrapper accepts them explicitly. Current Java bundle compilation and bridge tests passed. A live Karaf lifecycle, a new Colibri launch, and full browser, extension, and UAT suites were not run. The startup configuration retains the existing 3 GiB GPU cap. No live inference or publication was performed.

The relocated checkout shared the original workstation and the original checkout remained readable. The relocatable entry points and their observed paths support the Windows result within the exercised scope. This run does not establish independence from all workstation-wide prerequisites or qualify a fresh machine.

[Fresh-machine setup and portable reproduction](../ProjectDocumentation/portability.md)
