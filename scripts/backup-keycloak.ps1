param(
    [string]$Label = (Get-Date -Format 'yyyyMMdd-HHmmss'),
    [switch]$LeaveStopped
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')

$backupsRoot = Join-Path $script:KeycloakRoot 'backups'
New-Item -ItemType Directory -Force -Path $backupsRoot | Out-Null
if (-not (Test-Path -LiteralPath $script:KeycloakData)) { throw "Keycloak data directory not found: $($script:KeycloakData)" }

& (Join-Path $PSScriptRoot 'stop-keycloak.ps1')
if (Get-KeycloakJavaProcesses) { throw 'Keycloak is still running; refusing inconsistent backup.' }

$stage = Join-Path $backupsRoot "keycloak-backup-$Label"
if (Test-Path -LiteralPath $stage) { throw "backup staging directory already exists: $stage" }
New-Item -ItemType Directory -Force -Path $stage | Out-Null
Copy-Item -LiteralPath $script:KeycloakData -Destination (Join-Path $stage 'keycloak') -Recurse
$files = Get-ChildItem -LiteralPath $stage -Recurse -File | Sort-Object FullName
$manifest = [ordered]@{
    backup_label = $Label
    created_at = (Get-Date).ToString('o')
    keycloak_version = $script:KeycloakVersion
    database_backend = 'keycloak dev-file (H2 file database)'
    source_data_dir = $script:KeycloakData
    note = 'Auth database backup only; secrets are kept separately under F:\DsBit-Keycloak\secrets and are not copied into the backup archive.'
    files = @()
}
foreach ($f in $files) {
    $manifest.files += [ordered]@{
        path = $f.FullName.Substring($stage.Length + 1).Replace('\', '/')
        bytes = $f.Length
        sha256 = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLower()
    }
}
$manifestPath = Join-Path $stage 'backup_manifest.json'
$manifest | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $manifestPath -Encoding UTF8

$zipPath = Join-Path $backupsRoot "keycloak-backup-$Label.zip"
if (Test-Path -LiteralPath $zipPath) { throw "backup archive already exists: $zipPath" }
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zipPath -CompressionLevel Optimal
$zipHash = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLower()
Set-Content -LiteralPath "$zipPath.sha256" -Value "$zipHash  keycloak-backup-$Label.zip" -Encoding ASCII
Write-Output "backup_archive=$zipPath"
Write-Output "backup_sha256=$zipHash"
Write-Output "backup_files=$($files.Count)"

if (-not $LeaveStopped) {
    & (Join-Path $PSScriptRoot 'start-keycloak.ps1') | Out-Host
}