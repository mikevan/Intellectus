[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$launcher = Join-Path $PSScriptRoot 'Start-IntellectusCU2Colibri.ps1'
$retry = Join-Path $PSScriptRoot 'investigation\retry-expression-context.py'
$headers = @{}
if ($env:COLI_API_KEY) { $headers.Authorization = 'Bearer ' + $env:COLI_API_KEY }
try { $models = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/v1/models' -Headers $headers -TimeoutSec 5 } catch { $models = $null }
$model = @($models.data) | Where-Object { $_.id -eq 'intellectus-qwen36' } | Select-Object -First 1
if ($model.context_length -ne 16384) {
    & $launcher -RestartOwnedServer -ContextTokens 16384
}
$models = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/v1/models' -Headers $headers -TimeoutSec 5
$model = @($models.data) | Where-Object { $_.id -eq 'intellectus-qwen36' } | Select-Object -First 1
if ($model.context_length -ne 16384) { throw 'Colibri did not report the required 16384-token context.' }
Write-Host 'Verified context: 16384 tokens. Running frozen synthesis correction.'
& python -B $retry run
if ($LASTEXITCODE -ne 0) { throw "Correction runner exited with code $LASTEXITCODE. Inspect retained evidence." }
