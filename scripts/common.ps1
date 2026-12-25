# Shared helpers for the local Keycloak 26.8.4 development deployment.
# Secrets are loaded at runtime from an ACL-restricted file outside this repository.
Set-StrictMode -Version Latest

$script:KeycloakRoot = 'F:\DsBit-Keycloak'
$script:KeycloakVersion = '26.8.4'
$script:KeycloakHome = Join-Path $script:KeycloakRoot "app\keycloak-$($script:KeycloakVersion)"
$script:KeycloakData = Join-Path $script:KeycloakRoot 'data\keycloak'
$script:KeycloakLog = Join-Path $script:KeycloakRoot 'logs\keycloak.log'
$script:KeycloakPid = Join-Path $script:KeycloakRoot 'run\keycloak.pid'
$script:KeycloakSecretFile = Join-Path $script:KeycloakRoot 'secrets\local-secrets.env'
$script:KeycloakHost = '127.0.0.1'
$script:KeycloakPort = 8081
$script:KeycloakManagementPort = 9001
$script:KeycloakBaseUrl = 'http://127.0.0.1:8081'

function Get-KeycloakSecretMap {
    param([string]$Path = $script:KeycloakSecretFile)
    if (-not (Test-Path -LiteralPath $Path)) { throw "Secret file not found: $Path" }
    $map = @{}
    foreach ($line in Get-Content -LiteralPath $Path -Encoding UTF8) {
        if ($line -match '^\s*([^#=]+)=(.*)$') { $map[$matches[1].Trim()] = $matches[2].Trim() }
    }
    return $map
}

function Get-KeycloakJavaProcesses {
    Get-CimInstance Win32_Process -Filter "Name='java.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -and $_.CommandLine -like "*$($script:KeycloakHome)*" }
}

function Get-KeycloakInstanceProcess {
    # Return the process only when its command line proves it belongs to THIS
    # Keycloak installation (contains the fixed Keycloak home path). Used before
    # terminating a PID read from the PID file so reused PIDs are never killed.
    param([int]$ProcessId)
    if ($ProcessId -le 0) { return $null }
    $p = Get-CimInstance Win32_Process -Filter "ProcessId=$ProcessId" -ErrorAction SilentlyContinue
    if (-not $p -or -not $p.CommandLine) { return $null }
    $normCl = ([string]$p.CommandLine).Replace('/', '\').ToLowerInvariant()
    $normHome = $script:KeycloakHome.Replace('/', '\').ToLowerInvariant()
    if ($normCl.Contains($normHome)) { return $p }
    return $null
}

function Test-KeycloakHttpReady {
    param([int]$TimeoutSeconds = 3)
    try {
        $r = Invoke-WebRequest -Uri "$($script:KeycloakBaseUrl)/realms/master/.well-known/openid-configuration" -TimeoutSec $TimeoutSeconds -UseBasicParsing
        return ($r.StatusCode -eq 200)
    } catch { return $false }
}

function Wait-KeycloakHttpReady {
    param([int]$TimeoutSeconds = 180)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        if (Test-KeycloakHttpReady) { return $true }
        Start-Sleep -Seconds 2
    }
    return $false
}

function Assert-KeycloakSecretAcl {
    $acl = & icacls $script:KeycloakSecretFile 2>&1 | Out-String
    if ($acl -match 'Everyone|BUILTIN\\Users|Authenticated Users') {
        throw "Secret file ACL is broader than expected: $script:KeycloakSecretFile"
    }
}