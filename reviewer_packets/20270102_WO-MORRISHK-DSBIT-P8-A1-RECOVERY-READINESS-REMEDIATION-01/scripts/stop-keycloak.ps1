param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api',
    [int]$TimeoutSeconds = 60,
    [switch]$AllowForceFallback
)

Set-StrictMode -Version Latest
. "$PSScriptRoot\common.ps1" -Root $Root -ProcessName $ProcessName -Port $Port -BaselineRealm $BaselineRealm

function Send-GracefulCtrlBreak {
    param([int]$TargetPid, [int]$GroupId)
    $helperPath = Join-Path $env:TEMP ("kc-send-ctrlc-{0}-{1}-{2}.ps1" -f $PID, $TargetPid, $GroupId)
    $helper = @'
param([int]$TargetPid, [int]$GroupId)
$src = @"
using System;
using System.Runtime.InteropServices;
public static class KcCtrlC {
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool AttachConsole(uint dwProcessId);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool FreeConsole();
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GenerateConsoleCtrlEvent(uint dwCtrlEvent, uint dwProcessGroupId);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetConsoleCtrlHandler(IntPtr handler, bool add);
}
"@
Add-Type -TypeDefinition $src
[void][KcCtrlC]::FreeConsole()
if (-not [KcCtrlC]::AttachConsole([uint32]$TargetPid)) { Write-Output "attach_console_failed_pid=$TargetPid"; exit 2 }
[void][KcCtrlC]::SetConsoleCtrlHandler([IntPtr]::Zero, $true)
if (-not [KcCtrlC]::GenerateConsoleCtrlEvent(1, [uint32]$GroupId)) { Write-Output "generate_ctrl_break_failed_group=$GroupId"; exit 3 }
Start-Sleep -Milliseconds 800
[void][KcCtrlC]::FreeConsole()
exit 0
'@
    try {
        Set-Content -LiteralPath $helperPath -Value $helper -Encoding UTF8
        $hostExe = Get-PowerShellHostPath
        $output = & $hostExe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $helperPath -TargetPid $TargetPid -GroupId $GroupId 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-Output "send_ctrl_break_failed_target_pid=$TargetPid group_id=$GroupId exit=$LASTEXITCODE detail=$($output -join ' ')"
            return $false
        }
        return $true
    } catch {
        Write-Output "send_ctrl_break_failed_target_pid=$TargetPid group_id=$GroupId error=$($_.Exception.Message)"
        return $false
    } finally {
        if (Test-Path -LiteralPath $helperPath) { Remove-Item -LiteralPath $helperPath -Force -ErrorAction SilentlyContinue }
    }
}

$javaProcesses = @(Get-KeycloakProcesses)
$launcherPid = 0
if (Test-Path -LiteralPath $script:KeycloakPid -PathType Leaf) {
    $raw = (Get-Content -LiteralPath $script:KeycloakPid -Raw -Encoding UTF8).Trim()
    [void][int]::TryParse($raw, [ref]$launcherPid)
}

if ($javaProcesses.Count -eq 0) {
    Write-Output 'Keycloak is not running.'
    if ($launcherPid -gt 0) {
        $launcher = Get-KeycloakInstanceProcess -ProcessId $launcherPid
        if ($null -ne $launcher) {
            Stop-Process -Id $launcherPid -Force -ErrorAction SilentlyContinue
            Write-Output "closed_launcher_pid=$launcherPid"
        } else {
            Write-Output "stale_pid_not_terminated=$launcherPid"
        }
    }
    if (Test-Path -LiteralPath $script:KeycloakPid) { Remove-Item -LiteralPath $script:KeycloakPid -Force -ErrorAction SilentlyContinue }
    exit 0
}

$firstTargetPid = [int]$javaProcesses[0].ProcessId
$groupCandidates = New-Object System.Collections.Generic.List[int]
if ($launcherPid -gt 0) {
    $launcherProc = Get-KeycloakInstanceProcess -ProcessId $launcherPid
    if ($null -ne $launcherProc) {
        Write-Output "found_launcher_group_id=$launcherPid"
        $groupCandidates.Add($launcherPid)
    }
}
if ($groupCandidates.Count -eq 0) {
    foreach ($jp in $javaProcesses) {
        $jpId = [int]$jp.ProcessId
        if (-not $groupCandidates.Contains($jpId)) { $groupCandidates.Add($jpId) }
    }
}

$gracefulSent = $false
foreach ($gid in $groupCandidates) {
    Write-Output "found_java_pid=$firstTargetPid"
    if (Send-GracefulCtrlBreak -TargetPid $firstTargetPid -GroupId $gid) {
        $gracefulSent = $true
        Write-Output "sent_ctrl_break_target_pid=$firstTargetPid group_id=$gid"
    }
}

$deadline = (Get-Date).AddSeconds($TimeoutSeconds)
do {
    Start-Sleep -Milliseconds 500
    $remaining = @(Get-KeycloakProcesses)
} while ($remaining.Count -gt 0 -and (Get-Date) -lt $deadline)

if ($remaining.Count -gt 0) {
    if (-not $AllowForceFallback) {
        Write-Output 'graceful_shutdown_incomplete_no_force_fallback=true'
        Write-Output "remaining_java_pids=$(@($remaining | ForEach-Object { [int]$_.ProcessId }) -join ',')"
        exit 2
    }
    Write-Output 'graceful_shutdown_incomplete_fallback_force=true'
    foreach ($p in $remaining) {
        $validated = Get-KeycloakInstanceProcess -ProcessId ([int]$p.ProcessId)
        if ($null -ne $validated) {
            Stop-Process -Id ([int]$validated.ProcessId) -Force -ErrorAction SilentlyContinue
            Write-Output "force_stopped_java_pid=$([int]$validated.ProcessId)"
        }
    }
    if ($launcherPid -gt 0) {
        $launcher = Get-KeycloakInstanceProcess -ProcessId $launcherPid
        if ($null -ne $launcher) {
            Stop-Process -Id $launcherPid -Force -ErrorAction SilentlyContinue
            Write-Output "force_stopped_launcher_pid=$launcherPid"
        }
    }
    Start-Sleep -Seconds 2
    $still = @(Get-KeycloakProcesses)
    if ($still.Count -gt 0) {
        Write-Output "remaining_java_pids=$(@($still | ForEach-Object { [int]$_.ProcessId }) -join ',')"
        exit 1
    }
}

if ($launcherPid -gt 0) {
    $launcher = Get-KeycloakInstanceProcess -ProcessId $launcherPid
    if ($null -ne $launcher) {
        Stop-Process -Id $launcherPid -Force -ErrorAction SilentlyContinue
        Write-Output "closed_launcher_pid=$launcherPid"
    }
}
if (Test-Path -LiteralPath $script:KeycloakPid) { Remove-Item -LiteralPath $script:KeycloakPid -Force -ErrorAction SilentlyContinue }
Write-Output "graceful_shutdown_ok=$gracefulSent"
Write-Output 'Keycloak stopped.'
exit 0
