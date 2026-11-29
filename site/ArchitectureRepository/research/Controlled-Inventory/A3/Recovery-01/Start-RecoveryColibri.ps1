[CmdletBinding()]
param([int]$Port=8000,[ValidateSet(32768)][int]$ContextTokens=32768,[switch]$RestartOwnedServer,[string]$Colibri='C:\workspace\colibri')
$ErrorActionPreference='Stop'
$headers=@{};if($env:COLI_API_KEY){$headers.Authorization='Bearer '+$env:COLI_API_KEY}
function Get-Models {try{Invoke-RestMethod -Uri "http://127.0.0.1:$Port/v1/models" -Headers $headers -TimeoutSec 3}catch{$null}}
$existing=Get-Models
if($existing){
 if(@($existing.data.id) -notcontains 'intellectus-qwen36'){throw 'Unexpected service on requested port'}
 if(-not $RestartOwnedServer){Write-Host 'Colibri already online; existing configuration unchanged.';return}
 $old=Get-Process -Id 37044 -ErrorAction Stop
 if($old.ProcessName -ne 'python' -or $old.StartTime.ToString('yyyyMMdd-HHmmss') -ne '20261127-210506'){throw 'Previously launched server identity no longer matches; do not stop an unrelated process'}
 & taskkill.exe /PID $old.Id /T /F
 if($LASTEXITCODE -ne 0){throw 'Could not stop the previously owned server'}
 Start-Sleep -Seconds 3
 if(Get-Models){throw 'Existing endpoint still active; no second server started'}
}
$tcp=[Net.Sockets.TcpClient]::new()
try{$tcp.Connect('127.0.0.1',$Port);throw 'Port is occupied; refusing to replace an existing process'}catch [Net.Sockets.SocketException]{}finally{$tcp.Dispose()}
$receipt=Get-Content -LiteralPath (Join-Path $Colibri 'runtime/notella-teacher-intake/receipt.json') -Raw|ConvertFrom-Json
$engine=(Resolve-Path -LiteralPath $receipt.enginePath).Path
if((Get-FileHash -LiteralPath $engine -Algorithm SHA256).Hash -ine $receipt.engineSha256){throw 'Engine hash differs from verified intake'}
$python='C:\workspace\TUltra-Project\LayerTime\tools\ai-training\.venv\Scripts\python.exe'
$launcher=Join-Path $Colibri 'c/coli'
$weights=Join-Path $Colibri 'models/qwen36-35b'
foreach($f in @($python,$launcher,$weights)){if(-not(Test-Path -LiteralPath $f)){throw "Missing $f"}}
$env:COLI_ENGINE=$engine
$env:COLI_VULKAN='1'
$env:COLI_VK_SHADERS=Join-Path (Split-Path -Parent $engine) 'shaders'
$env:COLI_VK_DEVICE_CAP_MB='3072'
$env:COLI_VK_TIER_GB='1'
$env:COLI_VK_TIER_HOST_GB='4'
$env:OMP_NUM_THREADS='4'
$args=@(('"' + $launcher + '"'),'serve','--model',('"' + $weights + '"'),'--model-id','intellectus-qwen36','--host','127.0.0.1','--port',"$Port",'--ram','12','--ctx',"$ContextTokens",'--auto-tier','--policy','quality','--no-think','--max-queue','1')
$out=Join-Path $PSScriptRoot ('Colibri-A3-Recovery-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $out|Out-Null
$server=Start-Process -FilePath $python -ArgumentList $args -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $out 'stdout.log') -RedirectStandardError (Join-Path $out 'stderr.log')
$server.Id | Set-Content (Join-Path $out 'pid.txt')
Write-Host "Starting Colibri PID $($server.Id); logs $out; GPU cap 3072 MiB; context $ContextTokens tokens"
$deadline=(Get-Date).AddSeconds(300)
try{
 do{
  $server.Refresh();if($server.HasExited){throw "Colibri exited ($($server.ExitCode)); logs $out"}
  $m=Get-Models
  if($m -and @($m.data.id) -contains 'intellectus-qwen36'){$model=@($m.data) | Where-Object {$_.id -eq 'intellectus-qwen36'} | Select-Object -First 1; if($model.context_length -ne $ContextTokens -or $model.max_model_len -ne $ContextTokens){throw 'Server context does not match requested capacity'}; Write-Host "SUCCESS: Colibri ready at http://127.0.0.1:$Port/v1; PID $($server.Id); logs $out";return}
  if((Get-Date) -ge $deadline){throw 'Startup timeout'}
  Start-Sleep -Seconds 2
 }while($true)
}catch{if(-not $server.HasExited){& taskkill.exe /PID $server.Id /T /F|Out-Null};throw}
