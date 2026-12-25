param(
    [Parameter(Mandatory = $true)][string]$Archive,
    [switch]$LeaveStopped
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')

$archivePath = (Resolve-Path -LiteralPath $Archive).Path
$hashFile = "$archivePath.sha256"
if (-not (Test-Path -LiteralPath $hashFile)) { throw "Missing checksum file: $hashFile" }
$expected = ((Get-Content -LiteralPath $hashFile -Raw).Trim() -split '\s+')[0].ToLower()
$actual = (Get-FileHash -LiteralPath $archivePath -Algorithm SHA256).Hash.ToLower()
if ($expected -ne $actual) { throw "Backup archive SHA-256 mismatch: expected=$expected actual=$actual" }

& (Join-Path $PSScriptRoot 'stop-keycloak.ps1')
if (Get-KeycloakJavaProcesses) { throw 'Keycloak is still running; refusing restore.' }

$timestamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$restoreStage = Join-Path $script:KeycloakRoot "backups\restore-$timestamp"
New-Item -ItemType Directory -Force -Path $restoreStage | Out-Null
Expand-Archive -LiteralPath $archivePath -DestinationPath $restoreStage -Force
$restoredData = Join-Path $restoreStage 'keycloak'
if (-not (Test-Path -LiteralPath $restoredData)) { throw "Archive does not contain expected 'keycloak' directory: $archivePath" }

$dataParent = Split-Path $script:KeycloakData
$preRestore = Join-Path $dataParent "keycloak.pre-restore-$timestamp"
if (Test-Path -LiteralPath $script:KeycloakData) { Move-Item -LiteralPath $script:KeycloakData -Destination $preRestore }
Copy-Item -LiteralPath $restoredData -Destination $script:KeycloakData -Recurse
Write-Output "restored_data=$($script:KeycloakData)"
Write-Output "pre_restore_copy=$preRestore"

if (-not $LeaveStopped) {
    & (Join-Path $PSScriptRoot 'start-keycloak.ps1') | Out-Host
}