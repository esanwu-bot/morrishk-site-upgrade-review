param(
    [int]$TimeoutSeconds = 60
)
$ErrorActionPreference = 'Continue'
. (Join-Path $PSScriptRoot 'common.ps1')

# Graceful shutdown: a short-lived helper process attaches to the hidden console
# of the Keycloak Java process and sends CTRL_C_EVENT so Quarkus/JVM shutdown
# hooks run and H2 flushes its latest committed data. The helper runs out-of-process
# so this script keeps its own stdout/stderr pipe for caller logs.
$helperScript = @'
param([uint32]$TargetPid)
$src = @"
using System;
using System.Runtime.InteropServices;
public static class KeycloakConsoleCtrlC {
    [DllImport("kernel32.dll", SetLastError=true)] private static extern bool AttachConsole(uint dwProcessId);
    [DllImport("kernel32.dll", SetLastError=true)] private static extern bool FreeConsole();
    [DllImport("kernel32.dll", SetLastError=true)] private static extern bool SetConsoleCtrlHandler(IntPtr HandlerRoutine, bool Add);
    [DllImport("kernel32.dll", SetLastError=true)] private static extern bool GenerateConsoleCtrlEvent(uint dwCtrlEvent, uint dwProcessGroupId);
    public static bool Send(uint pid) {
        FreeConsole();
        if (!AttachConsole(pid)) return false;
        SetConsoleCtrlHandler(IntPtr.Zero, true);
        bool ok = GenerateConsoleCtrlEvent(0, 0);
        System.Threading.Thread.Sleep(500);
        FreeConsole();
        return ok;
    }
}
"@
Add-Type -TypeDefinition $src
[KeycloakConsoleCtrlC]::Send($TargetPid) | Out-Null
'@

function Send-GracefulCtrlC {
    param([int]$TargetPid)
    $helperPath = Join-Path $env:TEMP "kc-send-ctrlc-$PID-$TargetPid.ps1"
    Set-Content -LiteralPath $helperPath -Value $helperScript -Encoding UTF8
    try {
        & pwsh.exe -NoProfile -ExecutionPolicy Bypass -File $helperPath -TargetPid $TargetPid *> $null
    } finally {
        Remove-Item -LiteralPath $helperPath -Force -ErrorAction SilentlyContinue
    }
}

$procs = @(Get-KeycloakJavaProcesses)
$launcherPid = $null
if (Test-Path -LiteralPath $script:KeycloakPid) {
    $rawLauncher = (Get-Content -LiteralPath $script:KeycloakPid -Raw).Trim()
    if ($rawLauncher -match '^\d+$') { $launcherPid = [int]$rawLauncher }
}
if (-not $procs) {
    Write-Output 'Keycloak is not running.'
    if ($launcherPid) {
        $lp = Get-KeycloakInstanceProcess -ProcessId $launcherPid
        if ($lp) {
            try { Stop-Process -Id $launcherPid -Force -ErrorAction Stop } catch { }
        } else {
            Write-Output "stale_pid_not_terminated=$launcherPid"
        }
    }
    Remove-Item -LiteralPath $script:KeycloakPid -Force -ErrorAction SilentlyContinue
    exit 0
}

$gracefulSent = $false
foreach ($p in $procs) {
    try {
        Send-GracefulCtrlC -TargetPid ([int]$p.ProcessId)
        Write-Output "sent_ctrl_c_pid=$($p.ProcessId)"
        $gracefulSent = $true
    } catch {
        Write-Output "send_ctrl_c_failed_pid=$($p.ProcessId) error=$($_.Exception.Message)"
    }
}

if ($gracefulSent) {
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        if (-not (Get-KeycloakJavaProcesses)) { break }
        Start-Sleep -Milliseconds 500
    }
}

$remaining = @(Get-KeycloakJavaProcesses)
if ($remaining) {
    Write-Output 'graceful_shutdown_incomplete_fallback_force=true'
    $forcePids = @($remaining | ForEach-Object { [int]$_.ProcessId })
    if ($launcherPid) {
        $lp = Get-KeycloakInstanceProcess -ProcessId $launcherPid
        if ($lp) { $forcePids += $launcherPid } else { Write-Output "stale_pid_not_terminated=$launcherPid" }
    }
    foreach ($id in ($forcePids | Sort-Object -Unique)) {
        try { Stop-Process -Id $id -Force -ErrorAction Stop; Write-Output "forced_stop_pid=$id" } catch { Write-Output "stop_failed_pid=$id error=$($_.Exception.Message)" }
    }
    $deadline = (Get-Date).AddSeconds(15)
    while ((Get-Date) -lt $deadline) {
        if (-not (Get-KeycloakJavaProcesses)) { break }
        Start-Sleep -Milliseconds 500
    }
    $still = @(Get-KeycloakJavaProcesses)
    if ($still) {
        $still | ForEach-Object { Write-Output "still_running_pid=$($_.ProcessId)" }
        exit 1
    }
}

# Ctrl+C makes the wrapping cmd.exe ask whether to terminate the batch; the
# Java process has already flushed and exited, so close the launcher too.
if ($launcherPid) {
    $lp = Get-KeycloakInstanceProcess -ProcessId $launcherPid
    if ($lp) {
        try { Stop-Process -Id $launcherPid -Force -ErrorAction Stop; Write-Output "closed_launcher_pid=$launcherPid" } catch { }
    } else {
        Write-Output "stale_pid_not_terminated=$launcherPid"
    }
}
Remove-Item -LiteralPath $script:KeycloakPid -Force -ErrorAction SilentlyContinue
Write-Output 'Keycloak stopped.'