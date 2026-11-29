[CmdletBinding()]
param(
    [string]$Python = $(if ($env:INTELLECTUS_PYTHON) {$env:INTELLECTUS_PYTHON} else {'python'}),
    [string]$Node = $(if ($env:INTELLECTUS_NODE) {$env:INTELLECTUS_NODE} else {'node'}),
    [string]$Npm = 'npm.cmd',
    [string]$Java = 'java',
    [string]$Javac = 'javac',
    [string]$ReportDirectory,
    [string]$MvsPackage,
    [string]$OsgiJar,
    [switch]$SkipInstall
)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
if (!$ReportDirectory) { $ReportDirectory = Join-Path $root ('.intellectus-local/qualification-' + (Get-Date -Format 'yyyyMMdd-HHmmss')) }
$report = (New-Item -ItemType Directory -Path $ReportDirectory).FullName
$env:npm_config_cache = Join-Path $root '.intellectus-local/npm-cache'
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:INTELLECTUS_PYTHON = (Get-Command $Python -CommandType Application | Select-Object -First 1).Source
$env:INTELLECTUS_UNDERSTANDING = Join-Path $root 'Understanding'
$env:INTELLECTUS_MONOREPO = $root
$env:INTELLECTUS_COMPLEXITY = Join-Path $root 'complexity'
$failed = [System.Collections.Generic.List[string]]::new()
function Invoke-Check([string]$Name, [string]$Directory, [string]$Executable, [string[]]$Arguments) {
    $log = Join-Path $report "$Name.log"
    Push-Location $Directory
    try {
        "cwd: $Directory" | Set-Content $log
        "command: $Executable $($Arguments -join ' ')" | Add-Content $log
        & $Executable @Arguments 2>&1 | Tee-Object -FilePath $log -Append
        $code = $LASTEXITCODE
        "exit: $code" | Add-Content $log
        if ($code -ne 0) { $failed.Add($Name) }
    } catch {
        $_.ToString() | Add-Content $log
        $failed.Add($Name)
        Write-Warning "$Name failed: $_"
    } finally { Pop-Location }
}

Invoke-Check 'python-version' $root $Python @('--version')
Invoke-Check 'node-version' $root $Node @('--version')
Invoke-Check 'npm-version' $root $Npm @('--version')
Invoke-Check 'java-version' $root $Java @('-version')
Invoke-Check 'javac-version' $root $Javac @('-version')
if (!$SkipInstall) {
    foreach ($package in 'Understanding','complexity','Witness','DeepTest','UntangleIt','MADTPackage') {
        Invoke-Check "install-$package" (Join-Path $root $package) $Npm @('ci','--no-fund','--no-audit')
    }
}
foreach ($package in 'Understanding','complexity') {
    foreach ($action in 'build','test') {
        Invoke-Check "$action-$package" (Join-Path $root $package) $Npm @('run',$action)
    }
}
Invoke-Check 'controlled-inventory' $root $Python @('-B','site/ArchitectureRepository/research/Controlled-Inventory/Control/qualify.py')
foreach ($experiment in 'P3','P4') {
    Invoke-Check "$experiment-preflight" $root $Python @('-B',"site/ArchitectureRepository/research/$experiment/preflight.py")
}
Invoke-Check 'runtime-bridge' $root $Node @('--test','IntellectusRuntime/test/bridge.test.mjs')
Invoke-Check 'research-knowledge' $root $Node @('--test','Understanding/research/knowledge/*.test.mjs')
Invoke-Check 'roundtrip' $root $Node @('IntellectusRuntime/roundtrip/roundtrip.mjs',$root,(Join-Path $report 'roundtrip'))
Invoke-Check 'keepsafe-reproduction' $root $Python @('-B','IntellectusRuntime/portability/reproduce-application.py','KeepSafe',(Join-Path $report 'keepsafe'), '--node',$Node)
if ($MvsPackage) {
    $MvsPackage = (Resolve-Path -LiteralPath $MvsPackage).Path
    Invoke-Check 'mvs-reproduction' $root $Python @('-B','IntellectusRuntime/portability/reproduce-application.py','MVS',(Join-Path $report 'mvs'),'--node',$Node,'--package',$MvsPackage)
} else { Write-Host 'MVS replay requires -MvsPackage and Python pathspec.' }
if ($OsgiJar) {
    $OsgiJar = (Resolve-Path -LiteralPath $OsgiJar).Path
    Invoke-Check 'karaf-bundles' $root (Get-Process -Id $PID).Path @('-NoProfile','-File','IntellectusRuntime/Build-KarafBundles.ps1','-OsgiJar',$OsgiJar,'-Java',$Java,'-OutputDirectory',(Join-Path $report 'karaf-bundle-output'))
} else { Write-Host 'OSGi bundle build requires -OsgiJar.' }
foreach ($example in @(@('RT-2','run-03'),@('RT-3','run-01'),@('RT-4','run-01'))) {
    $name,$run = $example
    Invoke-Check "$name-archive" $root $Node @('IntellectusRuntime/portability/verify-rt-archive.mjs',$name,$run,(Join-Path $report $name))
}
Invoke-Check 'website-build' $root $Python @('-X','utf8','-B','site/scripts/build-site.py')
Invoke-Check 'website-links' $root $Python @('-B','site/scripts/check-links.py','site/public')
if ($failed.Count) { throw ('Failed checks: ' + ($failed -join ', ') + ". Logs: $report") }
Write-Host "All bootstrap checks passed. Logs: $report"
