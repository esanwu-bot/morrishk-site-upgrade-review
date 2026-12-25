$ErrorActionPreference = 'Continue'
. (Join-Path $PSScriptRoot 'common.ps1')

$procs = @(Get-KeycloakJavaProcesses)
$listener = Get-NetTCPConnection -State Listen -LocalPort $script:KeycloakPort -ErrorAction SilentlyContinue
$mgmt = Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.OwningProcess -in $procs.ProcessId }
Write-Output "java_processes=$($procs.Count)"
if ($procs) { $procs | ForEach-Object { Write-Output "  pid=$($_.ProcessId) command=$($_.CommandLine)" } }
if ($listener) { $listener | ForEach-Object { Write-Output "  listen=$($_.LocalAddress):$($_.LocalPort) pid=$($_.OwningProcess)" } } else { Write-Output "  listen_$($script:KeycloakPort)=none" }
try {
    $h = Invoke-WebRequest -Uri "$($script:KeycloakBaseUrl)/health/ready" -TimeoutSec 5 -UseBasicParsing
    Write-Output "health_ready_status=$($h.StatusCode) body=$($h.Content)"
} catch { Write-Output "health_ready_error=$($_.Exception.Message)" }
try {
    $d = Invoke-WebRequest -Uri "$($script:KeycloakBaseUrl)/realms/master/.well-known/openid-configuration" -TimeoutSec 5 -UseBasicParsing
    Write-Output "master_discovery_status=$($d.StatusCode)"
} catch { Write-Output "master_discovery_error=$($_.Exception.Message)" }