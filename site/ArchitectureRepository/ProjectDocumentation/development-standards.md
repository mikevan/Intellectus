# Development standards

Visual Studio Code is the intended development platform for Intellectus. AI assistants are allowed for design, implementation, testing and documentation. The same standards apply to every contribution.

## Test requirements {#tests}

| Measure | Minimum | Calculation |
|---|---|---|
| Line coverage | 99% | Executed lines divided by all executable lines |
| Test density | 90% | Lines meeting the DeepTest target divided by all lines scored for density |

Meet both minimums. Compare counts before rounding. Identify the code measured and any exclusions. A component without measurements remains unverified.

DeepTest counts distinct tests reaching each scored line. The target starts at one and rises with decision depth. If a line needs three tests, running one test three times still counts as one. Inspect the assertions to confirm that they check the outcome people depend on.

## Cognitive complexity {#mbcc}

New functions must score 15 or less on MikeVan’s Better Cognitive Complexity (MBCC). Keep functions already within that limit at 15 or below. When modifying a function already above 15, do not increase its score. Compare against the version immediately before the change. Record the function name, location and both scores.

[Current validation](runtime.md#density) gives coverage and density for the four measured components. Use the [replay instructions](runtime.md#replay) to inspect the underlying traces. Preserve the original baseline when comparing later work.

MBCC accounts for decisions, nesting and conditions whose order matters. In `reader && reader.hasCard()`, the first condition protects the call. MBCC counts both operands. The [complexity scorer](complexity.md) also reports cyclomatic and Campbell scores. Use the MBCC field for this standard.

## Check the historical baseline on another machine {#baseline}

Download the [comparison script](ArchitectureRepository/evidence/standards-v1/standards.py), [boundary tests](ArchitectureRepository/evidence/standards-v1/test_standards.py) and [runtime archive](ArchitectureRepository/evidence/karaf-0.3.0/runtime-0.3.0.zip) into one directory. Run these commands with Python 3.14.

```powershell
python -B test_standards.py
python -B standards.py runtime-0.3.0.zip
```

Expect three passing checks and the same counts as the baseline report. To compare a fresh run, append its output directory to the second command. The historical archive preserves the earlier settings. The comparison script applies the current minimums. The script compares against the fixed baseline by path and function name. Inspect renamed, anonymous or repeated names manually. Check the previous revision as well when a score has improved since the baseline.

## Testing the installed runtime {#runtime-tests}

For each experimental claim, identify the provider and contract under test. Record the case IDs, source archive hashes and expected outputs before running the implementation. Run applicable cases against the same production classes directly and through the installed Karaf service. Compare each path with the independent reference, including error cases, ordered events and party outcomes. Test service loss and recovery. Keep the case inventory, requests, actual responses and discrepancies in the replay.

Report missing capabilities explicitly. Identify external checks such as answer integrity and explain why they stay outside the runtime. A reference-only result cannot establish product behavior. See the [Validation failure and corrective actions](ArchitectureRepository/architecture/Karaf-Validation-Gap.md).

## Working in VS Code {#workflow}

1. Open the repository root in VS Code. Use [DeepTest](deeptest.md) to inspect missed lines, density shortfalls and per-function MBCC for supported languages.
2. Run the [runtime checks](runtime.md#replay) in the integrated terminal. The Java measurements use a separate JaCoCo adapter. Java MBCC remains unmeasured.
3. Retain source, fixtures, independent expected results, actual outputs, logs, traces, tool versions and hashes. Verify the archive from a clean extraction. Give each completed work package its own evidence and a “Run on another machine” section. Link to that page from the WBS.

[Developer guide](developer-guide.md#standards) · [Field-test results](runtime.md#density) · [Documentation and research standard](standards.md)
