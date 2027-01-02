param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api'
)

Set-StrictMode -Version Latest
. "$PSScriptRoot\common.ps1" -Root $Root -ProcessName $ProcessName -Port $Port -BaselineRealm $BaselineRealm

$procs = @(Get-KeycloakProcesses)
Write-Output "java_process_count=$($procs.Count)"
foreach ($p in $procs) {
    Write-Output "java_pid=$([int]$p.ProcessId)"
    Write-Output "java_cmdline=$([string]$p.CommandLine)"
}
$listeners = @(Get-KeycloakPortListeners -ListenPort $script:KeycloakPort)
Write-Output "port=$($script:KeycloakPort) listener_count=$($listeners.Count)"
$javaPids = @($procs | ForEach-Object { [int]$_.ProcessId })
$portOwnedByKeycloak = $false
foreach ($l in $listeners) {
    $ownerPid = [int]$l.OwningProcess
    $owned = ($javaPids -contains $ownerPid)
    if ($owned) { $portOwnedByKeycloak = $true }
    Write-Output "listener_pid=$ownerPid owned_by_keycloak=$owned"
}
$ready = Test-KeycloakHttpReady -BaseUrl $script:KeycloakBaseUrl -TimeoutSec 5
Write-Output "http_ready=$ready"
if ($ready) {
    try {
        $baseline = Test-KeycloakBaselineDiscovery -BaseUrl $script:KeycloakBaseUrl
        Write-Output "baseline_issuer=$($baseline.Issuer)"
        Write-Output "baseline_jwks_keys=$($baseline.JwksKeyCount)"
        Write-Output 'baseline_verified=true'
    } catch {
        Write-Output "baseline_verified=false"
        Write-Output "baseline_error=$($_.Exception.Message)"
    }
} else {
    Write-Output 'baseline_verified=false'
}
if ($procs.Count -gt 0 -and $portOwnedByKeycloak -and $ready) { exit 0 }
exit 1
