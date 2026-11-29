[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('RT-2','RT-3','RT-4')][string]$Experiment,
    [Parameter(Mandatory)][string]$KarafHome,
    [Parameter(Mandatory)][string]$FeaturesXml,
    [Parameter(Mandatory)][string]$OutputDirectory,
    [string]$KarafEtc,
    [string]$JavaHome = $env:JAVA_HOME,
    [string]$Node = 'node'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$archived = Join-Path $root "site/ArchitectureRepository/experiments/$Experiment"
$number = $Experiment.Substring(3)
$home = (Resolve-Path -LiteralPath $KarafHome).Path
$features = (Resolve-Path -LiteralPath $FeaturesXml).Path
[xml]$featureFile = Get-Content -LiteralPath $features -Raw
foreach($id in 'rt2-core','rt2-python','rt2-typescript') {
    if ($id -notin @($featureFile.features.feature.name)) { throw "Historical feature is missing: $id" }
}
if (!$JavaHome) {
    $java = Get-Command java -CommandType Application | Select-Object -First 1
    $settings = & $java.Source -XshowSettings:properties -version 2>&1
    $homeLine = $settings | ForEach-Object { $_.ToString() } | Where-Object { $_ -match '^\s*java\.home\s*=' } | Select-Object -First 1
    if ($LASTEXITCODE -ne 0 -or !$homeLine) { throw 'Pass -JavaHome for a JDK installation.' }
    $JavaHome = ($homeLine -split '=',2)[1].Trim()
}
if (!(Test-Path -LiteralPath (Join-Path $JavaHome 'bin/java.exe'))) { throw 'Pass -JavaHome for a JDK installation.' }
if (!$KarafEtc) { $KarafEtc = Join-Path $home 'etc' }
$configuration = (Resolve-Path -LiteralPath $KarafEtc).Path
$launcher = (Resolve-Path -LiteralPath (Join-Path $home 'bin/karaf.bat')).Path
$legacy = Get-Content -LiteralPath (Join-Path $archived "Run-RT$number.ps1") -Raw
$block = [regex]::Match($legacy, '(?ms)^\$commands=@\(\s*\r?\n(.*?)^\s*\)')
if (!$block.Success) { throw 'Historical command list missing.' }
$commands = @("feature:repo-add '$(([uri]$features).AbsoluteUri)'")
foreach($line in ($block.Groups[1].Value -split '\r?\n' | Select-Object -Skip 1)) {
    if (!$line.Trim()) { continue }
    $match = [regex]::Match($line, "^\s*'([^']+)'\s*,?\s*$")
    if (!$match.Success) { throw 'Unsupported historical console command.' }
    $commands += $match.Groups[1].Value
}
if ($commands[-1] -ne 'shutdown -f') { throw 'Historical shutdown command missing.' }
$out = (New-Item -ItemType Directory -Path $OutputDirectory).FullName
Copy-Item -LiteralPath $configuration -Destination (Join-Path $out 'etc') -Recurse
$names = 'JAVA_HOME','JAVA_OPTS','KARAF_HOME','KARAF_BASE','KARAF_DATA','KARAF_LOG','KARAF_ETC','INTELLECTUS_NODE'
$prior = @{}
foreach ($name in $names) { $prior[$name] = [Environment]::GetEnvironmentVariable($name) }
try {
    $env:JAVA_HOME = (Resolve-Path -LiteralPath $JavaHome).Path
    $env:JAVA_OPTS = "-Drt2.root=`"$archived`" -Drt2.out=`"$out`""
    $env:KARAF_HOME = $home
    $env:KARAF_BASE = $home
    $env:KARAF_DATA = Join-Path $out 'data'
    $env:KARAF_LOG = Join-Path $out 'log'
    $env:KARAF_ETC = Join-Path $out 'etc'
    $env:INTELLECTUS_NODE = (Get-Command $Node -CommandType Application | Select-Object -First 1).Source
    New-Item -ItemType Directory -Path $env:KARAF_DATA,$env:KARAF_LOG | Out-Null
    $commands | Set-Content -LiteralPath (Join-Path $out 'commands.gogo') -Encoding ascii
    $commands | & $launcher 2>&1 | Tee-Object -FilePath (Join-Path $out 'karaf-console.log')
    if ($LASTEXITCODE) { throw "Karaf exited $LASTEXITCODE." }
    if (!(Select-String -LiteralPath (Join-Path $out 'karaf-console.log') -Pattern 'RT2_PASS' -Quiet)) {
        throw 'No historical lifecycle success marker found.'
    }
} finally {
    foreach ($name in $names) { [Environment]::SetEnvironmentVariable($name, $prior[$name]) }
}
