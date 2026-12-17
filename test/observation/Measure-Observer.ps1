# Use the same coverage contexts and DeepTest settings as the 7.4 policy replay.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
$measure = Join-Path $root 'site/ArchitectureRepository/evidence/wbs-7.4/revision'
$out = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('ix-density-' + [guid]::NewGuid()))
$oldCoverage = $env:COVERAGE_FILE
Push-Location $root
try {
    $env:COVERAGE_FILE = Join-Path $out 'lines'
    python -B -m coverage run --rcfile="$measure/coverage.ini" -m unittest discover -s test -t .
    if ($LASTEXITCODE) { throw 'Backend checks failed' }
    $files = @(
        'observation/observer.py','observation/native.py','observation/console.py',
        'review/proxy.py','host/model_api.py','host/model_session.py','review/tool_proxy.py',
        'host/colibri.py','mcp/mcp_bridge.py','observation/comparison.py'
    ) | ForEach-Object { Join-Path 'src/IntellectusRuntime' $_ }
    python -B -m coverage json --show-contexts -o "$out/coverage.json" @files
    if ($LASTEXITCODE) { throw 'Coverage export failed' }
    $scorer = (Get-Content "$measure/measure.cjs" -Raw).Replace('complexity/src/','src/complexity/').Replace('DeepTest/src/','src/DeepTest/')
    if (!$scorer.Contains("const file = 'policy.py';")) { throw 'Check scorer compatibility' }
    $scorer.Replace("const file = 'policy.py';", "const file = process.argv[4];") |
        Set-Content "$out/measure.cjs" -Encoding utf8
    foreach ($file in $files) {
        $reportPath = Join-Path $out ((Split-Path -Leaf $file) + '.json')
        node "$out/measure.cjs" $root "$out/coverage.json" $file > $reportPath
        if ($LASTEXITCODE) { throw "DeepTest failed for $file" }
        $report = (Get-Content $reportPath -Raw | ConvertFrom-Json).summary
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
