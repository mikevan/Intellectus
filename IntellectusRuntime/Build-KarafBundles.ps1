[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$OsgiJar,[string]$Java = 'java',[string]$JavaHome = $env:JAVA_HOME,[string]$OutputDirectory)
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
$root=$PSScriptRoot
$build=if($OutputDirectory){[IO.Path]::GetFullPath($OutputDirectory)}else{Join-Path $root ('build-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))}
New-Item -ItemType Directory -Path $build | Out-Null
function Compile([string]$kind,[string]$cp) {
    $out=Join-Path $build $kind
    New-Item -ItemType Directory -Path $out | Out-Null
    $java=@(Get-ChildItem (Join-Path $root "java\$kind") -Recurse -Filter '*.java' | ForEach-Object FullName)
    if($cp){& $javacPath --release 17 -encoding UTF-8 -cp $cp -d $out @java}else{& $javacPath --release 17 -encoding UTF-8 -d $out @java}
    if($LASTEXITCODE -ne 0){throw "javac failed: $kind"}
    return $out
}
function Bundle([string]$id,[string]$classes,[string[]]$headers){
    $mf=Join-Path $build "$id.mf"
    $jarFile=Join-Path $build "$id.jar"
    @('Manifest-Version: 1.0','Bundle-ManifestVersion: 2',"Bundle-SymbolicName: $id",'Bundle-Version: 0.1.0','Bundle-RequiredExecutionEnvironment: JavaSE-17') + $headers + @('') | Set-Content -LiteralPath $mf -Encoding ascii
    & $jarPath --create --file $jarFile --manifest $mf -C $classes .
    if($LASTEXITCODE -ne 0){throw "jar failed: $id"}
    return $jarFile
}
$api=Compile 'api' ''
$apiJar=Bundle 'intellectus.api' $api @('Export-Package: com.intellectus.api;version="0.1.0"')
$cp=$apiJar+[IO.Path]::PathSeparator+$OsgiJar
$provider=Compile 'provider' $cp
$probe=Compile 'probe' $cp
$python=Bundle 'intellectus.linguistic.python' $provider @('Bundle-Activator: com.intellectus.provider.Activator','Import-Package: com.intellectus.api,org.osgi.framework','Intellectus-Language: python')
$typescript=Bundle 'intellectus.linguistic.typescript' $provider @('Bundle-Activator: com.intellectus.provider.Activator','Import-Package: com.intellectus.api,org.osgi.framework','Intellectus-Language: typescript')
$probeJar=Bundle 'intellectus.probe' $probe @('Bundle-Activator: com.intellectus.probe.Activator','Import-Package: com.intellectus.api,org.osgi.framework')
function Uri([string]$path){[Security.SecurityElement]::Escape(([uri]$path).AbsoluteUri)}
$xml=@"
<?xml version="1.0" encoding="UTF-8"?>
<features name="intellectus-prototype" xmlns="http://karaf.apache.org/xmlns/features/v1.4.0">
  <feature name="intellectus-core" version="0.1.0">
    <bundle>$(Uri $apiJar)</bundle>
    <bundle>$(Uri $probeJar)</bundle>
  </feature>
  <feature name="intellectus-python" version="0.1.0">
    <feature version="0.1.0">intellectus-core</feature>
    <bundle>$(Uri $python)</bundle>
  </feature>
  <feature name="intellectus-typescript" version="0.1.0">
    <feature version="0.1.0">intellectus-core</feature>
    <bundle>$(Uri $typescript)</bundle>
  </feature>
</features>
"@
$features=Join-Path $build 'features.xml'
[IO.File]::WriteAllText($features,$xml,(New-Object System.Text.UTF8Encoding($false)))
[xml](Get-Content -LiteralPath $features -Raw)|Out-Null
Write-Host "Features repository URI: $(([uri]$features).AbsoluteUri)"
