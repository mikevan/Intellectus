[CmdletBinding()]
param([int]$Port=8000,[ValidateSet(32768)][int]$ContextTokens=32768,[switch]$RestartOwnedServer,[string]$Colibri=$env:COLIBRI_HOME,[string]$Model=$env:COLIBRI_MODEL_DIR,[string]$Python,[string]$Engine=$env:COLI_ENGINE,[string]$OutputDirectory)
$parameters = @{ Port = $Port; ContextTokens = $ContextTokens }
foreach ($key in $PSBoundParameters.Keys) { $parameters[$key] = $PSBoundParameters[$key] }
& (Join-Path $PSScriptRoot Start-Colibri.ps1) @parameters
