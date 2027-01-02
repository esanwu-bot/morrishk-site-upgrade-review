param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$BackupRoot = 'H:\backup\DsBit-Morrishk-Disaster-Recovery',
    [string]$DeliveryPackage = 'C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local',
    [string]$Label = '',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api',
    [int]$StabilitySeconds = 2,
    [int]$StopTimeoutSeconds = 60,
    [switch]$IncludeLogs,
    [switch]$IncludeSecrets,
    [string]$SecretsSource = '',
    [switch]$HardenDestinationAcl,
    [switch]$RestartAfterBackup,
    [string]$ExpectedDeliveryHead = 'abae2188601660bea2aa4eb02db6931755f76ee1',
    [switch]$TestSkipSecretAclCheck,
    [switch]$TestSkipDestinationAclCheck,
    [switch]$TestSkipDeliveryGitCheck
)

Set-StrictMode -Version Latest
. "$PSScriptRoot\common.ps1" -Root $Root -ProcessName $ProcessName -Port $Port -BaselineRealm $BaselineRealm

function Get-Sha256 {
    param([string]$Path)
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Get-BroadAclPrincipals {
    param([string]$Path)
    $badSids = @('S-1-1-0', 'S-1-5-11', 'S-1-5-32-545')
    $found = @()
    $acl = Get-Acl -LiteralPath $Path
    foreach ($rule in $acl.Access) {
        if ($rule.AccessControlType -ne 'Allow') { continue }
        $sidValue = $null
        try { $sidValue = $rule.IdentityReference.Translate([System.Security.Principal.SecurityIdentifier]).Value } catch { }
        if ($null -ne $sidValue -and ($badSids -contains $sidValue)) { $found += "$($rule.IdentityReference.Value)($sidValue)" }
    }
    return $found
}

function Set-RestrictedAcl {
    param([string]$Path)
    $out = & icacls $Path /inheritance:r /grant:r '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Failed to set restricted ACL on $Path : $out" }
}

function Assert-DestinationAcl {
    param([string]$Path)
    if ($HardenDestinationAcl) { Set-RestrictedAcl -Path $Path }
    if ($TestSkipDestinationAclCheck) { return }
    $broad = @(Get-BroadAclPrincipals -Path $Path)
    if ($broad.Count -gt 0) {
        throw "Destination ACL contains broad principals ($($broad -join ', ')): $Path. Use an explicitly authorized ACL hardening or restricted target."
    }
}

function Assert-DeliveryPackage {
    param([string]$PackagePath)
    if (-not (Test-Path -LiteralPath $PackagePath -PathType Container)) { throw "Delivery package not found: $PackagePath" }
    $sumsFile = Join-Path $PackagePath 'SHA256SUMS.txt'
    if (-not (Test-Path -LiteralPath $sumsFile -PathType Leaf)) { throw "Delivery package SHA256SUMS.txt not found: $sumsFile" }
    $checked = 0
    foreach ($line in (Get-Content -LiteralPath $sumsFile -Encoding UTF8)) {
        $trim = $line.Trim()
        if ($trim.Length -eq 0) { continue }
        if ($trim -notmatch '^([0-9a-fA-F]{64})\s+\*?(.+)$') { throw "Malformed SHA256SUMS line: $trim" }
        $expected = $Matches[1].ToLowerInvariant()
        $rel = $Matches[2].Trim()
        $file = Join-Path $PackagePath $rel
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Delivery package file missing: $rel" }
        $actual = Get-Sha256 -Path $file
        if ($actual -ne $expected) { throw "Delivery package hash mismatch: $rel" }
        $checked++
    }
    if ($checked -lt 1) { throw 'Delivery package SHA256SUMS.txt has no entries' }
    $head = 'NO_GIT_DIR'
    $gitDir = Join-Path $PackagePath '.git'
    if (Test-Path -LiteralPath $gitDir -PathType Container) {
        $headOut = & git -C $PackagePath rev-parse HEAD 2>$null
        if ($LASTEXITCODE -ne 0) { throw 'Unable to read delivery package Git HEAD' }
        $head = ([string]$headOut).Trim()
        if (-not $TestSkipDeliveryGitCheck -and $head -ne $ExpectedDeliveryHead) {
            throw "Delivery package Git HEAD mismatch: expected=$ExpectedDeliveryHead actual=$head"
        }
    } elseif (-not $TestSkipDeliveryGitCheck) {
        throw "Delivery package .git directory not found: $PackagePath"
    }
    return [pscustomobject]@{ CheckedEntries = $checked; GitHead = $head; SumsFile = $sumsFile }
}

function Get-RelativePath {
    param([string]$Base, [string]$FullName)
    $baseNorm = [System.IO.Path]::GetFullPath($Base).TrimEnd('\') + '\'
    $fullNorm = [System.IO.Path]::GetFullPath($FullName)
    if (-not $fullNorm.StartsWith($baseNorm, [System.StringComparison]::OrdinalIgnoreCase)) { throw "Path outside base: $FullName" }
    return $fullNorm.Substring($baseNorm.Length)
}

function Copy-TreeWithIntegrity {
    param(
        [string]$SourceDir,
        [string]$DestinationDir,
        [string]$ManifestPrefix,
        [string]$Component,
        [System.Collections.Generic.List[object]]$Entries,
        [System.Collections.Generic.List[object]]$SourceChecks
    )
    if (-not (Test-Path -LiteralPath $SourceDir -PathType Container)) { throw "Source directory not found: $SourceDir" }
    $files = @(Get-ChildItem -LiteralPath $SourceDir -Recurse -File -Force)
    foreach ($f in $files) {
        $relInside = Get-RelativePath -Base $SourceDir -FullName $f.FullName
        $relManifest = ($ManifestPrefix.TrimEnd('\') + '\' + $relInside).Replace('/','\')
        $destFile = Join-Path $DestinationDir $relInside
        $destParent = Split-Path -Parent $destFile
        if (-not (Test-Path -LiteralPath $destParent -PathType Container)) { New-Item -ItemType Directory -Path $destParent -Force | Out-Null }
        $srcHashBefore = Get-Sha256 -Path $f.FullName
        Copy-Item -LiteralPath $f.FullName -Destination $destFile -Force
        $dstHash = Get-Sha256 -Path $destFile
        $srcHashAfter = Get-Sha256 -Path $f.FullName
        if ($srcHashBefore -ne $dstHash -or $srcHashBefore -ne $srcHashAfter) {
            throw "Copy integrity mismatch: $relManifest"
        }
        $fi = Get-Item -LiteralPath $destFile
        $Entries.Add([ordered]@{
            relative_path = $relManifest
            component = $Component
            size_bytes = $fi.Length
            mtime = $fi.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
            sha256 = $dstHash
        })
        $SourceChecks.Add([ordered]@{ source_path = $f.FullName; sha256 = $srcHashBefore })
    }
}

function Copy-SingleFileWithIntegrity {
    param(
        [string]$SourceFile,
        [string]$DestinationFile,
        [string]$ManifestRelPath,
        [string]$Component,
        [System.Collections.Generic.List[object]]$Entries,
        [System.Collections.Generic.List[object]]$SourceChecks
    )
    if (-not (Test-Path -LiteralPath $SourceFile -PathType Leaf)) { throw "Source file not found: $SourceFile" }
    $destParent = Split-Path -Parent $DestinationFile
    if (-not (Test-Path -LiteralPath $destParent -PathType Container)) { New-Item -ItemType Directory -Path $destParent -Force | Out-Null }
    $srcHashBefore = Get-Sha256 -Path $SourceFile
    Copy-Item -LiteralPath $SourceFile -Destination $DestinationFile -Force
    $dstHash = Get-Sha256 -Path $DestinationFile
    $srcHashAfter = Get-Sha256 -Path $SourceFile
    if ($srcHashBefore -ne $dstHash -or $srcHashBefore -ne $srcHashAfter) { throw "Copy integrity mismatch: $ManifestRelPath" }
    $fi = Get-Item -LiteralPath $DestinationFile
    $Entries.Add([ordered]@{
        relative_path = $ManifestRelPath
        component = $Component
        size_bytes = $fi.Length
        mtime = $fi.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
        sha256 = $dstHash
    })
    $SourceChecks.Add([ordered]@{ source_path = $SourceFile; sha256 = $srcHashBefore })
}

function Test-H2Stable {
    param([string]$H2Path, [int]$WaitSeconds)
    if (-not (Test-Path -LiteralPath $H2Path -PathType Leaf)) { throw "H2 file not found: $H2Path" }
    try {
        $fs = [System.IO.File]::Open($H2Path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::None)
        $fs.Close()
    } catch {
        throw "H2 file is locked by another process: $H2Path"
    }
    $m1 = Get-Item -LiteralPath $H2Path
    $h1 = Get-Sha256 -Path $H2Path
    Start-Sleep -Seconds $WaitSeconds
    $m2 = Get-Item -LiteralPath $H2Path
    $h2 = Get-Sha256 -Path $H2Path
    if ($m1.Length -ne $m2.Length -or $m1.LastWriteTimeUtc -ne $m2.LastWriteTimeUtc -or $h1 -ne $h2) {
        throw "H2 file changed during stability check: $H2Path"
    }
    return [pscustomobject]@{ SizeBytes = $m2.Length; Mtime = $m2.LastWriteTime; MtimeUtc = $m2.LastWriteTimeUtc; Sha256 = $h2 }
}

if ([string]::IsNullOrWhiteSpace($Label)) { $Label = Get-Date -Format 'yyyyMMdd-HHmmss' }
if ($Label -notmatch '^[A-Za-z0-9._-]+$') { throw "Invalid backup label: $Label" }
if (-not (Test-Path -LiteralPath $BackupRoot -PathType Container)) { throw "BackupRoot not found: $BackupRoot" }
$batchDir = Join-Path $BackupRoot "keycloak-cold-backup-$Label"
if (Test-Path -LiteralPath $batchDir) { throw "Backup batch already exists (refuse overwrite): $batchDir" }
$secretsDir = Join-Path $BackupRoot "keycloak-secrets-$Label"
if ($IncludeSecrets -and (Test-Path -LiteralPath $secretsDir)) { throw "Secrets backup dir already exists (refuse overwrite): $secretsDir" }

$startedAt = Get-Date
$preProcs = @(Get-KeycloakProcesses)
$instanceWasRunning = ($preProcs.Count -gt 0)
$stopOutput = @()
if ($instanceWasRunning) {
    $stopOutput = @(& (Join-Path $PSScriptRoot 'stop-keycloak.ps1') -Root $script:KeycloakRoot -ProcessName $script:KeycloakProcessName -Port $script:KeycloakPort -BaselineRealm $script:BaselineRealm -TimeoutSeconds $StopTimeoutSeconds)
    $stopExit = $LASTEXITCODE
    foreach ($l in $stopOutput) { Write-Output ([string]$l) }
    if ($stopExit -ne 0) { throw "Graceful stop failed (exit=$stopExit); aborting cold backup without force fallback." }
}
$remaining = @(Get-KeycloakProcesses)
if ($remaining.Count -gt 0) { throw "Keycloak processes still running after stop: $(@($remaining | ForEach-Object { [int]$_.ProcessId }) -join ',')" }

$h2Path = Join-Path $script:KeycloakData 'dsbit_auth.mv.db'
$h2State = Test-H2Stable -H2Path $h2Path -WaitSeconds $StabilitySeconds
if ((Get-Date) -le $h2State.Mtime) { throw "Backup timestamp is not later than last H2 write: h2_mtime=$($h2State.Mtime.ToString('yyyy-MM-dd HH:mm:ss'))" }

New-Item -ItemType Directory -Path $batchDir -Force | Out-Null
try {
    Assert-DestinationAcl -Path $batchDir

    $deliveryCheck = Assert-DeliveryPackage -PackagePath $DeliveryPackage
    $entries = New-Object System.Collections.Generic.List[object]
    $sourceChecks = New-Object System.Collections.Generic.List[object]

    Copy-TreeWithIntegrity -SourceDir $script:KeycloakHome -DestinationDir (Join-Path $batchDir 'app\keycloak-26.8.4') -ManifestPrefix 'app\keycloak-26.8.4' -Component 'app' -Entries $entries -SourceChecks $sourceChecks
    Copy-TreeWithIntegrity -SourceDir $script:KeycloakData -DestinationDir (Join-Path $batchDir 'data\keycloak') -ManifestPrefix 'data\keycloak' -Component 'data' -Entries $entries -SourceChecks $sourceChecks

    $packageFiles = @(Get-ChildItem -LiteralPath $DeliveryPackage -Recurse -File -Force | Where-Object { $_.FullName -notmatch '\\\.git\\' })
    foreach ($pf in $packageFiles) {
        $rel = Get-RelativePath -Base $DeliveryPackage -FullName $pf.FullName
        $dst = Join-Path $batchDir ('delivery_package\' + $rel)
        Copy-SingleFileWithIntegrity -SourceFile $pf.FullName -DestinationFile $dst -ManifestRelPath ('delivery_package\' + $rel) -Component 'delivery_package' -Entries $entries -SourceChecks $sourceChecks
    }

    Copy-SingleFileWithIntegrity -SourceFile $script:KeycloakBootstrapDone -DestinationFile (Join-Path $batchDir 'run\bootstrap.done') -ManifestRelPath 'run\bootstrap.done' -Component 'run-marker' -Entries $entries -SourceChecks $sourceChecks

    if ($IncludeLogs) {
        $logsDir = Join-Path $script:KeycloakRoot 'logs'
        if (Test-Path -LiteralPath $logsDir -PathType Container) {
            foreach ($lf in @(Get-ChildItem -LiteralPath $logsDir -File -Force)) {
                $dst = Join-Path $batchDir ('logs\' + $lf.Name)
                Copy-SingleFileWithIntegrity -SourceFile $lf.FullName -DestinationFile $dst -ManifestRelPath ('logs\' + $lf.Name) -Component 'logs' -Entries $entries -SourceChecks $sourceChecks
            }
        }
    }

    $javaExe = Get-JavaExecutablePath
    $metadata = [ordered]@{
        batch_id = "keycloak-cold-backup-$Label"
        created_at = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
        source_root = $script:KeycloakRoot
        keycloak_version = $script:KeycloakVersion
        baseline_realm = $script:BaselineRealm
        expected_issuer = $script:BaselineIssuer
        h2_size_bytes = $h2State.SizeBytes
        h2_mtime = $h2State.Mtime.ToString('yyyy-MM-dd HH:mm:ss')
        h2_sha256 = $h2State.Sha256
        backup_after_last_h2_write = $true
        instance_was_running = $instanceWasRunning
        stop_graceful = $true
        stop_output = @($stopOutput | ForEach-Object { [string]$_ })
        java_exe = $javaExe
        java_home = $env:JAVA_HOME
        delivery_package = $DeliveryPackage
        delivery_package_git_head = $deliveryCheck.GitHead
        delivery_package_sums_checked = $deliveryCheck.CheckedEntries
        start_params = [ordered]@{
            command = 'start-dev'
            http_host = '127.0.0.1'
            http_port = $script:KeycloakPort
            hostname = $script:KeycloakBaseUrl
            db = 'dev-file'
            db_url = "jdbc:h2:file:$($script:KeycloakData.Replace('\','/'))/dsbit_auth;NON_KEYWORDS=VALUE;DB_CLOSE_ON_EXIT=FALSE;WRITE_DELAY=0"
        }
        excluded = @('secrets (separate protected handling)', '.git', 'historical backups and pre-restore snapshots')
    }
    $metaPath = Join-Path $batchDir 'metadata\backup-info.json'
    New-Item -ItemType Directory -Path (Split-Path -Parent $metaPath) -Force | Out-Null
    $metadata | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $metaPath -Encoding UTF8
    $metaHash = Get-Sha256 -Path $metaPath
    $metaFi = Get-Item -LiteralPath $metaPath
    $entries.Add([ordered]@{
        relative_path = 'metadata\backup-info.json'
        component = 'metadata'
        size_bytes = $metaFi.Length
        mtime = $metaFi.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
        sha256 = $metaHash
    })

    foreach ($check in $sourceChecks) {
        $afterHash = Get-Sha256 -Path $check.source_path
        if ($afterHash -ne $check.sha256) { throw "Source file changed during backup: $($check.source_path)" }
    }

    $manifest = @{}
    $manifest['batch_id'] = "keycloak-cold-backup-$Label"
    $manifest['created_at'] = $metadata.created_at
    $manifest['source_root'] = $script:KeycloakRoot
    $manifest['keycloak_version'] = $script:KeycloakVersion
    $manifest['h2_size_bytes'] = $h2State.SizeBytes
    $manifest['h2_mtime'] = $h2State.Mtime.ToString('yyyy-MM-dd HH:mm:ss')
    $manifest['h2_sha256'] = $h2State.Sha256
    $manifest['backup_after_last_h2_write'] = $true
    $manifest['instance_was_running'] = $instanceWasRunning
    $manifest['stop_graceful'] = $true
    $manifest['delivery_package_git_head'] = $deliveryCheck.GitHead
    $manifest['files'] = $entries.ToArray()
    $manifestPath = Join-Path $batchDir 'backup_manifest.json'
    $manifest | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $manifestPath -Encoding UTF8
    $manifestHash = Get-Sha256 -Path $manifestPath
    $manifestFi = Get-Item -LiteralPath $manifestPath
    $entries.Add([ordered]@{
        relative_path = 'backup_manifest.json'
        component = 'manifest'
        size_bytes = $manifestFi.Length
        mtime = $manifestFi.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
        sha256 = $manifestHash
    })

    $sumLines = New-Object System.Collections.Generic.List[string]
    foreach ($e in $entries) {
        $full = Join-Path $batchDir ($e.relative_path -replace '\\','\')
        $actual = Get-Sha256 -Path $full
        if ($actual -ne $e.sha256) { throw "Post-copy verification failed: $($e.relative_path)" }
        $sumLines.Add("$actual *$($e.relative_path.Replace('\','/'))")
    }
    $sumsPath = Join-Path $batchDir 'SHA256SUMS.txt'
    Set-Content -LiteralPath $sumsPath -Value $sumLines -Encoding UTF8
    foreach ($line in (Get-Content -LiteralPath $sumsPath -Encoding UTF8)) {
        $trim = $line.Trim()
        if ($trim.Length -eq 0) { continue }
        if ($trim -notmatch '^([0-9a-f]{64}) \*(.+)$') { throw "Malformed generated SHA256SUMS line: $trim" }
        $expected = $Matches[1]
        $rel = $Matches[2]
        $full = Join-Path $batchDir ($rel.Replace('/','\'))
        if ((Get-Sha256 -Path $full) -ne $expected) { throw "Generated SHA256SUMS verification failed: $rel" }
    }

    $secretsBackupStatus = 'NOT_REQUESTED'
    if ($IncludeSecrets) {
        if ([string]::IsNullOrWhiteSpace($SecretsSource)) { $SecretsSource = $script:KeycloakSecretFile }
        if (-not (Test-Path -LiteralPath $SecretsSource -PathType Leaf)) { throw "Secrets source not found: $SecretsSource" }
        if (-not $TestSkipSecretAclCheck) { Assert-KeycloakSecretAcl -Path $SecretsSource }
        New-Item -ItemType Directory -Path $secretsDir -Force | Out-Null
        if ($HardenDestinationAcl) { Set-RestrictedAcl -Path $secretsDir }
        if (-not $TestSkipDestinationAclCheck) {
            $broadSec = @(Get-BroadAclPrincipals -Path $secretsDir)
            if ($broadSec.Count -gt 0) { throw "Secrets destination ACL contains broad principals: $($broadSec -join ', ')" }
        }
        $secretBytes = [System.IO.File]::ReadAllBytes($SecretsSource)
        $secretHashBefore = (Get-FileHash -LiteralPath $SecretsSource -Algorithm SHA256).Hash.ToLowerInvariant()
        $secretDst = Join-Path $secretsDir 'local-secrets.env'
        [System.IO.File]::WriteAllBytes($secretDst, $secretBytes)
        $secretHashCopy = Get-Sha256 -Path $secretDst
        $secretHashAfter = (Get-FileHash -LiteralPath $SecretsSource -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($secretHashBefore -ne $secretHashCopy -or $secretHashBefore -ne $secretHashAfter) { throw 'Secret copy integrity mismatch' }
        $secretFi = Get-Item -LiteralPath $SecretsSource
        $secretManifest = [ordered]@{
            batch_id = "keycloak-secrets-$Label"
            created_at = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
            source_path = $SecretsSource
            size_bytes = $secretFi.Length
            mtime = $secretFi.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
            sha256 = $secretHashCopy
            note = 'Secret material kept separate from ordinary cold backup; do not copy into ordinary archives.'
        }
        $secretManifestPath = Join-Path $secretsDir 'secrets_manifest.json'
        $secretManifest | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $secretManifestPath -Encoding UTF8
        $secretsBackupStatus = "CREATED:$secretsDir"
    }

    Write-Output "backup_batch_dir=$batchDir"
    Write-Output "backup_manifest_sha256=$manifestHash"
    Write-Output "backup_file_count=$($entries.Count)"
    Write-Output 'backup_after_last_h2_write=true'
    Write-Output 'stop_graceful=true'
    Write-Output "secrets_backup=$secretsBackupStatus"
    Write-Output "backup_verified=true"
} catch {
    try {
        Set-Content -LiteralPath (Join-Path $batchDir 'FAILED.txt') -Value $_.Exception.Message -Encoding UTF8
    } catch { }
    throw
}

if ($RestartAfterBackup -and $instanceWasRunning) {
    & (Join-Path $PSScriptRoot 'start-keycloak.ps1') -Root $script:KeycloakRoot -ProcessName $script:KeycloakProcessName -Port $script:KeycloakPort -BaselineRealm $script:BaselineRealm
    if ($LASTEXITCODE -ne 0) {
        Write-Output 'restart_after_backup_failed=true'
        exit 1
    }
}
exit 0
