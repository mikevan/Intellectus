[CmdletBinding()]
param(
    [ValidateRange(1,65535)][int]$Port = 8000,
    [ValidateSet(4096,8192,16384,32768)][int]$ContextTokens = 16384,
    [string]$Colibri = $env:COLIBRI_HOME,
    [string]$Model = $env:COLIBRI_MODEL_DIR,
    [string]$Python = $(if ($env:INTELLECTUS_PYTHON) {$env:INTELLECTUS_PYTHON} else {'python'}),
    [string]$Engine = $env:COLI_ENGINE,
    [string]$OutputDirectory,
    [switch]$RestartOwnedServer
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (!$Colibri -or !$Model -or !$Engine) { throw 'Set COLIBRI_HOME, COLIBRI_MODEL_DIR and COLI_ENGINE or pass -Colibri, -Model and -Engine.' }
$sourceLauncher = Join-Path (Resolve-Path -LiteralPath $Colibri).Path 'c/coli'
$pythonPath = (Get-Command $Python -CommandType Application | Select-Object -First 1).Source
$modelPath = (Resolve-Path -LiteralPath $Model).Path
$enginePath = (Resolve-Path -LiteralPath $Engine).Path
if (!(Test-Path -LiteralPath $sourceLauncher -PathType Leaf)) { throw 'Expected the Colibri source launcher at c/coli.' }
if ((Split-Path -Leaf $enginePath) -eq 'colibri.exe' -and
    (Test-Path -LiteralPath (Join-Path (Split-Path -Parent $enginePath) 'qwen36.exe') -PathType Leaf)) {
    throw 'For Qwen3.6 use the adjacent qwen36.exe as -Engine. Check COLI_ENGINE before retrying.'
}
$shaders = Join-Path (Split-Path -Parent $enginePath) 'shaders'
if (!(Test-Path -LiteralPath $shaders -PathType Container)) { throw 'The Vulkan engine shaders directory is missing.' }
$headers = @{}
if ($env:COLI_API_KEY) { $headers.Authorization = 'Bearer ' + $env:COLI_API_KEY }
$uri = "http://127.0.0.1:$Port/v1/models"
function Get-ModelCatalog {
    try { Invoke-RestMethod -Uri $uri -Headers $headers -TimeoutSec 3 } catch { $null }
}
if ($catalog = Get-ModelCatalog) {
    if ($RestartOwnedServer) { throw 'Stop the existing Colibri instance using its original launcher or service manager, then run this command again.' }
    $instance = $catalog.data | Where-Object id -eq 'intellectus-qwen36'
    if (!$instance -or $instance.context_length -ne $ContextTokens -or $instance.max_model_len -ne $ContextTokens) {
        throw 'The existing listener has a different model or context.'
    }
    Write-Host 'Existing listener left in place. Verify its engine GPU cap in its startup log before using it.'
    return
}
$tcp = [Net.Sockets.TcpClient]::new()
try {
    $tcp.Connect('127.0.0.1', $Port)
    throw 'Port occupied by a listener with no verified model catalog.'
} catch [Net.Sockets.SocketException] {} finally { $tcp.Dispose() }
if (!$OutputDirectory) {
    $OutputDirectory = Join-Path $root ('.intellectus-local/colibri-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
}
$out = (New-Item -ItemType Directory -Path $OutputDirectory).FullName
$env:COLI_ENGINE = $enginePath
$env:COLI_VULKAN = '1'
$env:COLI_VK_SHADERS = $shaders
$env:COLI_VK_DEVICE_CAP_MB = '3072'
$env:COLI_VK_TIER_GB = '1'
$env:COLI_VK_TIER_HOST_GB = '4'
$env:OMP_NUM_THREADS = '4'
$arguments = @(('"' + $sourceLauncher + '"'),'serve','--model',('"' + $modelPath + '"'),
               '--model-id','intellectus-qwen36','--host','127.0.0.1','--port',"$Port",
               '--ram','12','--ctx',"$ContextTokens",'--auto-tier','--policy','quality','--no-think','--max-queue','1')
$errLog = Join-Path $out 'stderr.log'
$server = Start-Process -FilePath $pythonPath -ArgumentList $arguments -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $out 'stdout.log') -RedirectStandardError $errLog
$server.Id | Set-Content (Join-Path $out 'pid.txt')
$deadline = (Get-Date).AddSeconds(300)
try {
    do {
        $server.Refresh()
        if ($server.HasExited) { throw "Colibri exited before readiness. See $errLog" }
        $catalog = Get-ModelCatalog
        if ($catalog) {
            $instance = $catalog.data | Where-Object id -eq 'intellectus-qwen36'
            if (!$instance -or $instance.context_length -ne $ContextTokens -or $instance.max_model_len -ne $ContextTokens) {
                throw 'Unexpected model or context after startup.'
            }
            if ((Get-Content -LiteralPath $errLog -Raw) -match 'COLI_VK_DEVICE_CAP_MB=3072\b') {
                $catalog | ConvertTo-Json -Depth 12 | Set-Content (Join-Path $out 'Serving-Configuration.json')
                Write-Host "Colibri ready with $ContextTokens tokens and verified 3072 MiB device cap. Logs: $out"
                return
            }
        }
        Start-Sleep -Seconds 2
    } while ((Get-Date) -lt $deadline)
    throw "Colibri startup or cap verification timed out. Logs: $out"
} catch {
    if (!$server.HasExited) { & taskkill.exe /PID $server.Id /T /F | Out-Null }
    throw
}
