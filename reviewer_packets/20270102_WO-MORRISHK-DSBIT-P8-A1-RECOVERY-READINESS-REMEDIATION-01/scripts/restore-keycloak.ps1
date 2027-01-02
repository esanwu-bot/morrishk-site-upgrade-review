param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$BackupDir = '',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api',
    [int]$TimeoutSeconds = 60,
    [switch]$StartAfterRestore,
    [switch]$TestSkipSecretAclCheck,
    [switch]$TestSkipStop
)

Set-StrictMode -Version Latest
. "$PSScriptRoot\common.ps1" -Root $Root -ProcessName $ProcessName -Port $Port -BaselineRealm $BaselineRealm

function Get-Sha256 {
    param([string]$Path)
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

if ([string]::IsNullOrWhiteSpace($BackupDir)) { throw 'BackupDir is required (complete cold backup batch directory).' }
if (-not (Test-Path -LiteralPath $BackupDir -PathType Container)) { throw "BackupDir not found: $BackupDir" }
$manifestPath = Join-Path $BackupDir 'backup_manifest.json'
$sumsPath = Join-Path $BackupDir 'SHA256SUMS.txt'
if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) { throw "backup_manifest.json not found: $BackupDir" }
if (-not (Test-Path -LiteralPath $sumsPath -PathType Leaf)) { throw "SHA256SUMS.txt not found: $BackupDir" }

$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
$sumCount = 0
foreach ($line in (Get-Content -LiteralPath $sumsPath -Encoding UTF8)) {
    $trim = $line.Trim()
    if ($trim.Length -eq 0) { continue }
    if ($trim -notmatch '^([0-9a-fA-F]{64}) \*(.+)$') { throw "Malformed SHA256SUMS line: $trim" }
    $expected = $Matches[1].ToLowerInvariant()
    $rel = $Matches[2]
    $full = Join-Path $BackupDir ($rel.Replace('/','\'))
    if (-not (Test-Path -LiteralPath $full -PathType Leaf)) { throw "Backup file missing: $rel" }
    if ((Get-Sha256 -Path $full) -ne $expected) { throw "Backup file hash mismatch: $rel" }
    $sumCount++
}
if ($sumCount -lt 1) { throw 'Backup SHA256SUMS.txt has no entries' }

$backupDataDir = Join-Path $BackupDir 'data\keycloak'
$backupH2 = Join-Path $backupDataDir 'dsbit_auth.mv.db'
if (-not (Test-Path -LiteralPath $backupH2 -PathType Leaf)) { throw "Backup active H2 not found: $backupH2" }
if ((Get-Sha256 -Path $backupH2) -ne ([string]$manifest.h2_sha256).ToLowerInvariant()) { throw 'Backup H2 hash does not match manifest.h2_sha256' }

$secretFile = $script:KeycloakSecretFile
if (-not (Test-Path -LiteralPath $secretFile -PathType Leaf)) { throw "Secret file missing; restore aborted before modifying data: $secretFile" }
if (-not $TestSkipSecretAclCheck) { Assert-KeycloakSecretAcl -Path $secretFile }

if (-not $TestSkipStop) {
    $stopOutput = @(& (Join-Path $PSScriptRoot 'stop-keycloak.ps1') -Root $script:KeycloakRoot -ProcessName $script:KeycloakProcessName -Port $script:KeycloakPort -BaselineRealm $script:BaselineRealm -TimeoutSeconds $TimeoutSeconds)
    $stopExit = $LASTEXITCODE
    foreach ($l in $stopOutput) { Write-Output ([string]$l) }
    if ($stopExit -ne 0) { throw "Graceful stop failed (exit=$stopExit); restore aborted." }
}
$remaining = @(Get-KeycloakProcesses)
if ($remaining.Count -gt 0) { throw "Keycloak processes still running; restore aborted: $(@($remaining | ForEach-Object { [int]$_.ProcessId }) -join ',')" }

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$preRestoreDir = Join-Path $script:KeycloakRoot "data\keycloak.pre-restore-$stamp"
if (Test-Path -LiteralPath $preRestoreDir) { throw "Pre-restore directory already exists: $preRestoreDir" }
if (Test-Path -LiteralPath $script:KeycloakData -PathType Container) {
    Move-Item -LiteralPath $script:KeycloakData -Destination $preRestoreDir
    Write-Output "pre_restore_dir=$preRestoreDir"
}

try {
    $destDataParent = Split-Path -Parent $script:KeycloakData
    if (-not (Test-Path -LiteralPath $destDataParent -PathType Container)) { New-Item -ItemType Directory -Path $destDataParent -Force | Out-Null }
    New-Item -ItemType Directory -Path $script:KeycloakData -Force | Out-Null
    foreach ($bf in @(Get-ChildItem -LiteralPath $backupDataDir -File -Force)) {
        $dst = Join-Path $script:KeycloakData $bf.Name
        Copy-Item -LiteralPath $bf.FullName -Destination $dst -Force
        if ((Get-Sha256 -Path $dst) -ne (Get-Sha256 -Path $bf.FullName)) { throw "Restored file hash mismatch: $($bf.Name)" }
    }
    $restoredH2 = Join-Path $script:KeycloakData 'dsbit_auth.mv.db'
    if ((Get-Sha256 -Path $restoredH2) -ne ([string]$manifest.h2_sha256).ToLowerInvariant()) { throw 'Restored H2 hash mismatch' }

    $bootstrapBackup = Join-Path $BackupDir 'run\bootstrap.done'
    if (-not (Test-Path -LiteralPath $script:KeycloakBootstrapDone -PathType Leaf)) {
        if (-not (Test-Path -LiteralPath $bootstrapBackup -PathType Leaf)) { throw "bootstrap.done missing in backup and target" }
        $bootstrapParent = Split-Path -Parent $script:KeycloakBootstrapDone
        if (-not (Test-Path -LiteralPath $bootstrapParent -PathType Container)) { New-Item -ItemType Directory -Path $bootstrapParent -Force | Out-Null }
        Copy-Item -LiteralPath $bootstrapBackup -Destination $script:KeycloakBootstrapDone -Force
    }

    Write-Output "restored_data_dir=$($script:KeycloakData)"
    Write-Output "restored_h2_sha256=$(Get-Sha256 -Path $restoredH2)"
    Write-Output 'restore_verified=true'

    if ($StartAfterRestore) {
        & (Join-Path $PSScriptRoot 'start-keycloak.ps1') -Root $script:KeycloakRoot -ProcessName $script:KeycloakProcessName -Port $script:KeycloakPort -BaselineRealm $script:BaselineRealm -TimeoutSeconds 180 -TestSkipSecretAclCheck:$TestSkipSecretAclCheck
        if ($LASTEXITCODE -ne 0) {
            Write-Output 'restore_start_failed=true'
            Write-Output "manual_rollback_pre_restore_dir=$preRestoreDir"
            exit 1
        }
        Write-Output 'restore_start_verified=true'
    } else {
        Write-Output 'start_after_restore=SKIPPED'
    }
} catch {
    Write-Output "restore_failed=$($_.Exception.Message)"
    if (Test-Path -LiteralPath $preRestoreDir -PathType Container) {
        Write-Output "pre_restore_preserved=$preRestoreDir"
    }
    exit 1
}
exit 0
