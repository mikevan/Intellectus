# Use the same coverage contexts and DeepTest settings as the 7.4 policy replay.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$measure = Join-Path $root 'site/ArchitectureRepository/evidence/wbs-7.4/revision'
$out = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('ix-density-' + [guid]::NewGuid()))
$oldCoverage = $env:COVERAGE_FILE
Push-Location $PSScriptRoot
try {
    $env:COVERAGE_FILE = Join-Path $out 'lines'
    python -B -m coverage run --rcfile="$measure/coverage.ini" -m unittest
    if ($LASTEXITCODE) { throw 'Backend checks failed' }
    $files = @('observer.py','native.py','console.py','proxy.py','model_api.py','model_session.py','tool_proxy.py','colibri.py','mcp_bridge.py','comparison.py')
    python -B -m coverage json --show-contexts -o "$out/coverage.json" @files
    if ($LASTEXITCODE) { throw 'Coverage export failed' }
    $scorer = Get-Content "$measure/measure.cjs" -Raw
    if (!$scorer.Contains("const file = 'policy.py';")) { throw 'Check scorer compatibility' }
    $scorer.Replace("const file = 'policy.py';", "const file = process.argv[4];") |
        Set-Content "$out/measure.cjs" -Encoding utf8
    foreach ($file in $files) {
        node "$out/measure.cjs" $root "$out/coverage.json" $file > "$out/$file.json"
        if ($LASTEXITCODE) { throw "DeepTest failed for $file" }
        $report = (Get-Content "$out/$file.json" -Raw | ConvertFrom-Json).summary
        Write-Output "$file  $($report.coveredLines)/$($report.executableLines) lines  $($report.densityPassRate)% density  max complexity $($report.maxComplexity)"
        if ($report.coveredLines * 100 -lt 99 * $report.executableLines -or
            $report.shortLines * 10 -gt $report.scoredLines -or !$report.densityPassRateOk -or
            !$report.complexityOk) { throw "Check thresholds for $file" }
    }
} finally {
    $env:COVERAGE_FILE = $oldCoverage
    Pop-Location
    Write-Output "Reports in $out"
}
