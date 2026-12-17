[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$OsgiJar,[string]$Java = 'java',[string]$JavaHome = $env:JAVA_HOME,[string]$OutputDirectory,[string]$GsonJar,[switch]$IncludeProbes)
$ErrorActionPreference='Stop'
$OsgiJar=(Resolve-Path -LiteralPath $OsgiJar).Path
if (!$JavaHome) {
    $settings = & $Java -XshowSettings:properties -version 2>&1
    if ($LASTEXITCODE -ne 0) { throw 'Could not inspect the configured Java installation.' }
    $homeLine = $settings | ForEach-Object { $_.ToString() } | Where-Object { $_ -match '^\s*java\.home\s*=' } | Select-Object -First 1
    if (!$homeLine) { throw 'Pass -JavaHome or set JAVA_HOME to your JDK.' }
    $JavaHome = ($homeLine -split '=',2)[1].Trim()
}
$suffix = if ($IsWindows) { '.exe' } else { '' }
$javacPath = Join-Path $JavaHome "bin/javac$suffix"
$jarPath = Join-Path $JavaHome "bin/jar$suffix"
if (!(Test-Path -LiteralPath $javacPath -PathType Leaf) -or !(Test-Path -LiteralPath $jarPath -PathType Leaf)) {
    throw 'The selected Java installation must be a JDK containing javac and jar.'
}
function Uri([string]$path){[Security.SecurityElement]::Escape(([uri]$path).AbsoluteUri)}
$root=$PSScriptRoot
$sourceRoot=Join-Path $root '../src/IntellectusRuntime'
$qualification=Join-Path $root '../test/qualification'
if (!$GsonJar) { $GsonJar=Join-Path $root '../.intellectus-local/tools/gson-2.11.0.jar' }
$GsonJar=(Resolve-Path -LiteralPath $GsonJar).Path
if ((Get-FileHash $GsonJar).Hash -ne '57928D6E5A6EDEB2ABD3770A8F95BA44DCE45F3B23B7A9DC2B309C581552A78B') {throw 'Gson 2.11.0 checksum mismatch'}
$build=if($OutputDirectory){[IO.Path]::GetFullPath($OutputDirectory)}else{Join-Path $root ('build-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))}
New-Item -ItemType Directory -Path $build | Out-Null
function Compile([string]$kind,[string]$cp,[string]$source="$sourceRoot/java/$kind") {
    $out=Join-Path $build $kind
    New-Item -ItemType Directory -Path $out | Out-Null
    $java=@(Get-ChildItem (Resolve-Path -LiteralPath $source) -Recurse -Filter '*.java' | ForEach-Object FullName)
    if($cp){& $javacPath --release 17 -encoding UTF-8 -cp $cp -d $out @java}else{& $javacPath --release 17 -encoding UTF-8 -d $out @java}
    if($LASTEXITCODE -ne 0){throw "javac failed: $kind"}
    return $out
}
function Bundle([string]$id,[string]$classes,[string[]]$headers){
    $mf=Join-Path $build "$id.mf"
    $jarFile=Join-Path $build "$id.jar"
    @('Manifest-Version: 1.0','Bundle-ManifestVersion: 2',"Bundle-SymbolicName: $id",'Bundle-Version: 0.3.5','Bundle-RequiredExecutionEnvironment: JavaSE-17') + $headers + @('') | Set-Content -LiteralPath $mf -Encoding ascii
    & $jarPath --create --file $jarFile --manifest $mf -C $classes .
    if($LASTEXITCODE -ne 0){throw "jar failed: $id"}
    return $jarFile
}
$api=Compile 'api' ''
$apiJar=Bundle 'intellectus.api' $api @('Export-Package: com.intellectus.api;version="0.3.0"')
$cp=$api+[IO.Path]::PathSeparator+$OsgiJar
$provider=Compile 'provider' $cp
if ($IncludeProbes) { $probe=Compile 'probe' $cp $qualification/java/probe }
$python=Bundle 'intellectus.linguistic.python' $provider @('Bundle-Activator: com.intellectus.provider.Activator','Import-Package: com.intellectus.api;version="[0.3,0.4)",org.osgi.framework','Intellectus-Language: python')
$typescript=Bundle 'intellectus.linguistic.typescript' $provider @('Bundle-Activator: com.intellectus.provider.Activator','Import-Package: com.intellectus.api;version="[0.3,0.4)",org.osgi.framework','Intellectus-Language: typescript')
if ($IncludeProbes) { $probeJar=Bundle 'intellectus.probe' $probe @('Bundle-Activator: com.intellectus.probe.Activator','Import-Package: com.intellectus.api;version="[0.3,0.4)",org.osgi.framework') }
$store=Compile 'store' $cp
$storeJar=Bundle 'intellectus.store' $store @('Bundle-Activator: com.intellectus.store.Activator','Import-Package: com.intellectus.api;version="[0.3,0.4)",org.osgi.framework')
$cp=$cp+[IO.Path]::PathSeparator+$GsonJar
$semantic=Compile 'semantic' $cp
Copy-Item "$sourceRoot/java/semantic/observations.json" $semantic
$journalFeature=''
$probeBundle=''
if ($IncludeProbes) {
$probeBundle="    <bundle>$(Uri $probeJar)</bundle>"
$persistence=Compile 'persistence' $cp "$qualification/persistence/java"
$journal=Bundle 'intellectus.persistence.probe' $persistence @('Bundle-Activator: com.intellectus.persistence.Activator','Import-Package: com.intellectus.api;version="[0.3,0.4)",org.osgi.framework,com.google.gson,com.google.gson.stream')
$journalFeature=@"
  <feature name="intellectus-journal-probe" version="0.3.5">
    <feature version="0.3.5">intellectus-store</feature>
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $journal)</bundle>
  </feature>
"@
}
$engines=@{}
foreach ($engine in 'temporal','composition','council','decision','causal','simulation','alternatives','outcomes') {
    $engines[$engine]=Bundle "intellectus.$engine" $semantic @('Bundle-Activator: com.intellectus.semantic.Activator','Import-Package: com.intellectus.api;version="[0.3,0.4)",org.osgi.framework,com.google.gson,com.google.gson.stream',"Intellectus-Engine: $engine")
}
$xml=@"
<?xml version="1.0" encoding="UTF-8"?>
<features name="intellectus-prototype" xmlns="http://karaf.apache.org/xmlns/features/v1.4.0">
  <feature name="intellectus-core" version="0.3.5">
    <bundle>$(Uri $GsonJar)</bundle>
    <bundle>$(Uri $apiJar)</bundle>
$probeBundle
  </feature>
  <feature name="intellectus-python" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $python)</bundle>
  </feature>
  <feature name="intellectus-typescript" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $typescript)</bundle>
  </feature>
  <feature name="intellectus-temporal" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $engines['temporal'])</bundle>
  </feature>
  <feature name="intellectus-composition" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $engines['composition'])</bundle>
  </feature>
  <feature name="intellectus-outcomes" version="0.3.5">
    <feature version="0.3.5">intellectus-alternatives</feature>
    <feature version="0.3.5">intellectus-store</feature>
    <bundle>$(Uri $engines['outcomes'])</bundle>
  </feature>
  <feature name="intellectus-alternatives" version="0.3.5">
    <feature version="0.3.5">intellectus-simulation</feature>
    <bundle>$(Uri $engines['alternatives'])</bundle>
  </feature>
  <feature name="intellectus-simulation" version="0.3.5">
    <feature version="0.3.5">intellectus-composition</feature>
    <feature version="0.3.5">intellectus-causal</feature>
    <feature version="0.3.5">intellectus-temporal</feature>
    <bundle>$(Uri $engines['simulation'])</bundle>
  </feature>
  <feature name="intellectus-causal" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $engines['causal'])</bundle>
  </feature>
  <feature name="intellectus-council" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $engines['council'])</bundle>
  </feature>
  <feature name="intellectus-decision" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $engines['decision'])</bundle>
  </feature>
  <feature name="intellectus-store" version="0.3.5">
    <feature version="0.3.5">intellectus-core</feature>
    <bundle>$(Uri $storeJar)</bundle>
  </feature>
$journalFeature
  <feature name="intellectus-runtime" version="0.3.5">
    <feature version="0.3.5">intellectus-store</feature>
    <feature version="0.3.5">intellectus-python</feature>
    <feature version="0.3.5">intellectus-typescript</feature>
    <feature version="0.3.5">intellectus-temporal</feature>
    <feature version="0.3.5">intellectus-composition</feature>
    <feature version="0.3.5">intellectus-causal</feature>
    <feature version="0.3.5">intellectus-council</feature>
    <feature version="0.3.5">intellectus-decision</feature>
    <feature version="0.3.5">intellectus-outcomes</feature>
    <feature version="0.3.5">intellectus-alternatives</feature>
    <feature version="0.3.5">intellectus-simulation</feature>
  </feature>
</features>
"@
$features=Join-Path $build 'features.xml'
[IO.File]::WriteAllText($features,$xml,(New-Object System.Text.UTF8Encoding($false)))
[xml](Get-Content -LiteralPath $features -Raw)|Out-Null
Write-Host "Features repository URI: $(([uri]$features).AbsoluteUri)"
