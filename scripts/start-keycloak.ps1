param(
    [int]$TimeoutSeconds = 180
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'common.ps1')

Assert-KeycloakSecretAcl

$existing = Get-KeycloakJavaProcesses
if ($existing) {
    $pids = ($existing | ForEach-Object { $_.ProcessId }) -join ','
    throw "Keycloak appears to be running already (java pid: $pids); use stop-keycloak.ps1 first."
}

$kc = Join-Path $script:KeycloakHome 'bin\kc.bat'
if (-not (Test-Path -LiteralPath $kc)) { throw "kc.bat not found: $kc" }
New-Item -ItemType Directory -Force -Path (Split-Path $script:KeycloakData) | Out-Null
New-Item -ItemType Directory -Force -Path (Split-Path $script:KeycloakLog) | Out-Null
New-Item -ItemType Directory -Force -Path (Split-Path $script:KeycloakPid) | Out-Null

# Load only bootstrap admin credentials until the initial admin is confirmed.
if (-not (Test-Path -LiteralPath (Join-Path $script:KeycloakRoot 'run\bootstrap.done'))) {
    $secrets = Get-KeycloakSecretMap
    if (-not $secrets.ContainsKey('KC_BOOTSTRAP_ADMIN_USERNAME') -or -not $secrets.ContainsKey('KC_BOOTSTRAP_ADMIN_PASSWORD')) {
        throw 'Bootstrap admin credentials missing from protected secret file.'
    }
    $env:KC_BOOTSTRAP_ADMIN_USERNAME = $secrets['KC_BOOTSTRAP_ADMIN_USERNAME']
    $env:KC_BOOTSTRAP_ADMIN_PASSWORD = $secrets['KC_BOOTSTRAP_ADMIN_PASSWORD']
    if ($secrets.ContainsKey('TEST_CLIENT_ID')) { $env:DSBIT_TEST_CLIENT_ID = $secrets['TEST_CLIENT_ID'] }
}

# Non-secret local-only configuration.
$env:KC_DB = 'dev-file'
$env:KC_DB_URL = "jdbc:h2:file:$($script:KeycloakData.Replace('\','/'))/dsbit_auth;NON_KEYWORDS=VALUE;DB_CLOSE_ON_EXIT=FALSE;WRITE_DELAY=0"
$env:KC_HTTP_HOST = $script:KeycloakHost
$env:KC_HTTP_PORT = "$($script:KeycloakPort)"
$env:KC_HOSTNAME = $script:KeycloakBaseUrl
$env:KC_HEALTH_ENABLED = 'true'
$env:KC_HTTP_MANAGEMENT_HEALTH_ENABLED = 'false'
$env:KC_LOG_CONSOLE_COLOR = 'false'

$argsLine = "start-dev --http-host=$($script:KeycloakHost) --http-port=$($script:KeycloakPort) --hostname=$($script:KeycloakBaseUrl) --health-enabled=true --http-management-health-enabled=false"
$logDir = Split-Path $script:KeycloakLog
$stdoutLog = Join-Path $logDir 'keycloak.stdout.log'
$stderrLog = Join-Path $logDir 'keycloak.stderr.log'
# Rotate previous logs, then let Start-Process attach the child directly to files.
# Avoid cmd ">>" redirection: otherwise the long-lived Java child can inherit and hold
# open the caller's stdout/stderr pipes, hanging non-interactive callers (e.g. Python subprocess).
# Directory/file cleanup for a stale launcher recorded from a previous run.
if (Test-Path -LiteralPath $script:KeycloakPid) {
    $stale = (Get-Content -LiteralPath $script:KeycloakPid -Raw).Trim()
    if ($stale -match '^\d+$') {
        $sp = Get-KeycloakInstanceProcess -ProcessId ([int]$stale)
        if ($sp) {
            try { Stop-Process -Id ([int]$stale) -Force -ErrorAction Stop; Start-Sleep -Milliseconds 300 } catch { }
        } else {
            Write-Output "stale_pid_not_terminated=$stale"
        }
    }
    Remove-Item -LiteralPath $script:KeycloakPid -Force -ErrorAction SilentlyContinue
}

if (Test-Path -LiteralPath $stdoutLog) { Move-Item -LiteralPath $stdoutLog -Destination "$stdoutLog.prev" -Force }
if (Test-Path -LiteralPath $stderrLog) { Move-Item -LiteralPath $stderrLog -Destination "$stderrLog.prev" -Force }
$cmdLine = "/c $kc $argsLine"
$proc = Start-Process -FilePath $env:ComSpec -ArgumentList $cmdLine -PassThru -WindowStyle Hidden -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
Set-Content -LiteralPath $script:KeycloakPid -Value $proc.Id -Encoding ASCII

if (-not (Wait-KeycloakHttpReady -TimeoutSeconds $TimeoutSeconds)) {
    $tail = if (Test-Path $stdoutLog) { (Get-Content -LiteralPath $stdoutLog -Tail 40 -ErrorAction SilentlyContinue) -join "`n" } else { '' }
    throw "Keycloak did not become ready within $TimeoutSeconds seconds. Recent log tail:`n$tail"
}

Write-Output "Keycloak HTTP ready at $($script:KeycloakBaseUrl)"
Write-Output "Health ready endpoint: $($script:KeycloakBaseUrl)/health/ready"
$procs = Get-KeycloakJavaProcesses
if ($procs) { $procs | ForEach-Object { Write-Output "java_pid=$($_.ProcessId)" } }
Write-Output "launcher_pid=$($proc.Id)"