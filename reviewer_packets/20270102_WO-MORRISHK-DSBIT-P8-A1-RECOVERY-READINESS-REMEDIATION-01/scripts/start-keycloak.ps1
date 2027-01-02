param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api',
    [int]$TimeoutSeconds = 180,
    [string]$ExpectedH2Sha256 = '',
    [switch]$TestSkipSecretAclCheck
)

Set-StrictMode -Version Latest
. "$PSScriptRoot\common.ps1" -Root $Root -ProcessName $ProcessName -Port $Port -BaselineRealm $BaselineRealm

$pre = Test-KeycloakPreflight -ExpectedH2Sha256 $ExpectedH2Sha256 -TestSkipSecretAclCheck:$TestSkipSecretAclCheck
if (-not $pre.Ok) {
    foreach ($e in $pre.Errors) { Write-Output "preflight_error=$e" }
    Write-Output 'start_aborted_by_preflight=true'
    exit 1
}

$kcBat = Join-Path $script:KeycloakHome 'bin\kc.bat'
$logsDir = Join-Path $script:KeycloakRoot 'logs'
$runDir = Join-Path $script:KeycloakRoot 'run'
$dataParent = Join-Path $script:KeycloakRoot 'data'
foreach ($d in @($dataParent, $logsDir, $runDir)) {
    if (-not (Test-Path -LiteralPath $d -PathType Container)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
}

if (-not (Test-Path -LiteralPath $script:KeycloakBootstrapDone -PathType Leaf)) {
    $secrets = Get-KeycloakSecretMap
    if ([string]::IsNullOrWhiteSpace([string]$secrets['KC_BOOTSTRAP_ADMIN_USERNAME']) -or [string]::IsNullOrWhiteSpace([string]$secrets['KC_BOOTSTRAP_ADMIN_PASSWORD'])) {
        Write-Output 'preflight_error=KC_BOOTSTRAP_ADMIN_USERNAME/KC_BOOTSTRAP_ADMIN_PASSWORD missing while bootstrap.done absent'
        exit 1
    }
    $env:KC_BOOTSTRAP_ADMIN_USERNAME = [string]$secrets['KC_BOOTSTRAP_ADMIN_USERNAME']
    $env:KC_BOOTSTRAP_ADMIN_PASSWORD = [string]$secrets['KC_BOOTSTRAP_ADMIN_PASSWORD']
    if (-not [string]::IsNullOrWhiteSpace([string]$secrets['DSBIT_TEST_CLIENT_ID'])) { $env:DSBIT_TEST_CLIENT_ID = [string]$secrets['DSBIT_TEST_CLIENT_ID'] }
}

if (Test-Path -LiteralPath $script:KeycloakPid -PathType Leaf) {
    $stalePid = 0
    $raw = (Get-Content -LiteralPath $script:KeycloakPid -Raw -Encoding UTF8).Trim()
    [void][int]::TryParse($raw, [ref]$stalePid)
    if ($stalePid -gt 0) {
        $staleProc = Get-KeycloakInstanceProcess -ProcessId $stalePid
        if ($null -ne $staleProc) {
            Stop-Process -Id $stalePid -Force -ErrorAction SilentlyContinue
            Write-Output "stale_launcher_cleaned=$stalePid"
        } else {
            Write-Output "stale_pid_not_terminated=$stalePid"
        }
    }
    Remove-Item -LiteralPath $script:KeycloakPid -Force -ErrorAction SilentlyContinue
}

$stdoutLog = Join-Path $logsDir 'keycloak.stdout.log'
$stderrLog = Join-Path $logsDir 'keycloak.stderr.log'

$launcherSrc = @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class KcLauncher {
    [StructLayout(LayoutKind.Sequential)]
    public struct STARTUPINFO {
        public int cb;
        public IntPtr lpReserved;
        public IntPtr lpDesktop;
        public IntPtr lpTitle;
        public int dwX;
        public int dwY;
        public int dwXSize;
        public int dwYSize;
        public int dwXCountChars;
        public int dwYCountChars;
        public int dwFillAttribute;
        public int dwFlags;
        public short wShowWindow;
        public short cbReserved2;
        public IntPtr lpReserved2;
        public IntPtr hStdInput;
        public IntPtr hStdOutput;
        public IntPtr hStdError;
    }
    [StructLayout(LayoutKind.Sequential)]
    public struct PROCESS_INFORMATION {
        public IntPtr hProcess;
        public IntPtr hThread;
        public int dwProcessId;
        public int dwThreadId;
    }
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
    public static extern bool CreateProcess(string lpApplicationName, StringBuilder lpCommandLine, IntPtr lpProcessAttributes, IntPtr lpThreadAttributes, bool bInheritHandles, uint dwCreationFlags, IntPtr lpEnvironment, string lpCurrentDirectory, ref STARTUPINFO lpStartupInfo, out PROCESS_INFORMATION lpProcessInformation);
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern bool CloseHandle(IntPtr hObject);
    public static int StartNewGroup(string cmdLine, string cwd) {
        STARTUPINFO si = new STARTUPINFO();
        si.cb = Marshal.SizeOf(typeof(STARTUPINFO));
        PROCESS_INFORMATION pi;
        StringBuilder sb = new StringBuilder(cmdLine);
        bool ok = CreateProcess(null, sb, IntPtr.Zero, IntPtr.Zero, false, 0x00000010 | 0x00000200, IntPtr.Zero, cwd, ref si, out pi);
        if (!ok) throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error());
        CloseHandle(pi.hThread);
        CloseHandle(pi.hProcess);
        return pi.dwProcessId;
    }
}
"@
Add-Type -TypeDefinition $launcherSrc
$hostExe = Get-PowerShellHostPath
$launchScript = Join-Path $PSScriptRoot 'launch-keycloak.ps1'
$cmdLine = "`"$hostExe`" -NoProfile -NonInteractive -ExecutionPolicy Bypass -File `"$launchScript`" -Root `"$($script:KeycloakRoot)`" -ProcessName `"$($script:KeycloakProcessName)`" -Port $($script:KeycloakPort) -BaselineRealm `"$($script:BaselineRealm)`""
$launcherPid = [KcLauncher]::StartNewGroup($cmdLine, $script:KeycloakRoot)
Set-Content -LiteralPath $script:KeycloakPid -Value ([string]$launcherPid) -Encoding ASCII

if (-not (Wait-KeycloakHttpReady -BaseUrl $script:KeycloakBaseUrl -TimeoutSeconds $TimeoutSeconds)) {
    Write-Output 'start_failed=master_discovery_timeout'
    if (Test-Path -LiteralPath $stderrLog) { Get-Content -LiteralPath $stderrLog -Tail 20 -ErrorAction SilentlyContinue }
    exit 1
}

$javaProcesses = @(Get-KeycloakProcesses)
if ($javaProcesses.Count -eq 0) {
    Write-Output 'start_failed=no_keycloak_process_for_root'
    exit 1
}
$javaPids = @($javaProcesses | ForEach-Object { [int]$_.ProcessId })
$listeners = @(Get-KeycloakPortListeners -ListenPort $script:KeycloakPort)
if ($listeners.Count -eq 0) {
    Write-Output 'start_failed=no_listener_on_expected_port'
    exit 1
}
foreach ($l in $listeners) {
    if ($javaPids -notcontains [int]$l.OwningProcess) {
        Write-Output "start_failed=port_listener_not_owned_by_keycloak listener_pid=$([int]$l.OwningProcess) java_pids=$($javaPids -join ',')"
        exit 1
    }
}

try {
    $baseline = Test-KeycloakBaselineDiscovery -BaseUrl $script:KeycloakBaseUrl
} catch {
    Write-Output "start_failed=baseline_verification_error=$($_.Exception.Message)"
    exit 1
}

Write-Output 'Keycloak is ready.'
Write-Output "java_pids=$($javaPids -join ',')"
Write-Output "launcher_pid=$launcherPid"
Write-Output "baseline_issuer=$($baseline.Issuer)"
Write-Output "baseline_jwks_keys=$($baseline.JwksKeyCount)"
Write-Output 'baseline_verified=true'
exit 0
