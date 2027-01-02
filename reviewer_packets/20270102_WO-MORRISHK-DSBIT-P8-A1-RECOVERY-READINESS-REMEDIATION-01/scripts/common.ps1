param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api'
)

Set-StrictMode -Version Latest

$script:KeycloakRoot = [System.IO.Path]::GetFullPath($Root)
$script:KeycloakVersion = '26.8.4'
$script:KeycloakHome = Join-Path $script:KeycloakRoot 'app\keycloak-26.8.4'
$script:KeycloakData = Join-Path $script:KeycloakRoot 'data\keycloak'
$script:KeycloakLog = Join-Path $script:KeycloakRoot 'logs\keycloak.log'
$script:KeycloakPid = Join-Path $script:KeycloakRoot 'run\keycloak.pid'
$script:KeycloakBootstrapDone = Join-Path $script:KeycloakRoot 'run\bootstrap.done'
$script:KeycloakSecretFile = Join-Path $script:KeycloakRoot 'secrets\local-secrets.env'
$script:KeycloakPort = $Port
$script:KeycloakProcessName = $ProcessName
$script:KeycloakBaseUrl = "http://127.0.0.1:$Port"
$script:BaselineRealm = $BaselineRealm
$script:BaselineIssuer = "$($script:KeycloakBaseUrl)/realms/$BaselineRealm"

function Get-KeycloakSecretMap {
    param([string]$Path = $script:KeycloakSecretFile)
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Secret file not found: $Path"
    }
    $map = @{}
    foreach ($line in (Get-Content -LiteralPath $Path -Encoding UTF8)) {
        $trim = $line.Trim()
        if ($trim.Length -eq 0 -or $trim.StartsWith('#')) { continue }
        $idx = $trim.IndexOf('=')
        if ($idx -lt 1) { continue }
        $key = $trim.Substring(0, $idx).Trim()
        $value = $trim.Substring($idx + 1).Trim()
        if ($value.Length -ge 2 -and (($value.StartsWith('"') -and $value.EndsWith('"')) -or ($value.StartsWith("'") -and $value.EndsWith("'")))) {
            $value = $value.Substring(1, $value.Length - 2)
        }
        $map[$key] = $value
    }
    return $map
}

function Get-KeycloakProcesses {
    $escapedName = $script:KeycloakProcessName.Replace("'", "''")
    $procs = @(Get-CimInstance Win32_Process -Filter "Name='$escapedName'" -ErrorAction Stop)
    $rootNorm = $script:KeycloakRoot.Replace('/', '\').TrimEnd('\').ToLowerInvariant()
    $matched = @()
    foreach ($p in $procs) {
        $cmd = [string]$p.CommandLine
        if ([string]::IsNullOrWhiteSpace($cmd)) { continue }
        $cmdNorm = $cmd.Replace('/', '\').ToLowerInvariant()
        if ($cmdNorm.Contains($rootNorm)) { $matched += $p }
    }
    return $matched
}

function Get-KeycloakInstanceProcess {
    param([int]$ProcessId)
    if ($ProcessId -le 0) { return $null }
    try {
        $p = Get-CimInstance Win32_Process -Filter "ProcessId=$ProcessId" -ErrorAction Stop
    } catch {
        return $null
    }
    if ($null -eq $p) { return $null }
    $cmd = [string]$p.CommandLine
    if ([string]::IsNullOrWhiteSpace($cmd)) { return $null }
    $rootNorm = $script:KeycloakRoot.Replace('/', '\').TrimEnd('\').ToLowerInvariant()
    $cmdNorm = $cmd.Replace('/', '\').ToLowerInvariant()
    if ($cmdNorm.Contains($rootNorm)) { return $p }
    return $null
}

function Get-KeycloakPortListeners {
    param([int]$ListenPort = $script:KeycloakPort)
    $listeners = @()
    $cmd = Get-Command Get-NetTCPConnection -ErrorAction SilentlyContinue
    if ($null -ne $cmd) {
        try {
            $listeners = @(Get-NetTCPConnection -LocalPort $ListenPort -State Listen -ErrorAction Stop)
            return $listeners
        } catch {
            # fall through to netstat if cmdlet fails
        }
    }
    $lines = @(netstat -ano -p tcp 2>$null)
    foreach ($line in $lines) {
        if ($line -match '^\s*TCP\s+\S+:(\d+)\s+\S+\s+LISTENING\s+(\d+)\s*$') {
            if ([int]$Matches[1] -eq $ListenPort) {
                $listeners += [pscustomobject]@{ LocalPort = $ListenPort; State = 'Listen'; OwningProcess = [int]$Matches[2] }
            }
        }
    }
    return $listeners
}

function Invoke-KeycloakHttpJson {
    param([string]$Url, [int]$TimeoutSec = 5)
    try {
        $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec $TimeoutSec -ErrorAction Stop
        $json = $resp.Content | ConvertFrom-Json
        return [pscustomobject]@{ StatusCode = [int]$resp.StatusCode; Json = $json }
    } catch {
        $status = 0
        try {
            if ($null -ne $_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
        } catch { }
        return [pscustomobject]@{ StatusCode = $status; Json = $null; Error = $_.Exception.Message }
    }
}

function Test-KeycloakHttpReady {
    param([string]$BaseUrl = $script:KeycloakBaseUrl, [int]$TimeoutSec = 5)
    $url = "$BaseUrl/realms/master/.well-known/openid-configuration"
    $r = Invoke-KeycloakHttpJson -Url $url -TimeoutSec $TimeoutSec
    return ($r.StatusCode -eq 200)
}

function Wait-KeycloakHttpReady {
    param([string]$BaseUrl = $script:KeycloakBaseUrl, [int]$TimeoutSeconds = 180)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        if (Test-KeycloakHttpReady -BaseUrl $BaseUrl -TimeoutSec 5) { return $true }
        Start-Sleep -Seconds 1
    }
    return $false
}

function Test-KeycloakBaselineDiscovery {
    param([string]$BaseUrl = $script:KeycloakBaseUrl)
    if ($script:BaselineRealm -match '-local$') {
        throw "Baseline realm must not use the -local suffix: $($script:BaselineRealm)"
    }
    $expectedIssuer = "$BaseUrl/realms/$($script:BaselineRealm)"
    $discUrl = "$BaseUrl/realms/$($script:BaselineRealm)/.well-known/openid-configuration"
    $disc = Invoke-KeycloakHttpJson -Url $discUrl -TimeoutSec 10
    if ($disc.StatusCode -ne 200 -or $null -eq $disc.Json) {
        throw "Baseline Discovery failed: HTTP $($disc.StatusCode) url=$discUrl"
    }
    $actualIssuer = [string]$disc.Json.issuer
    if ($actualIssuer -cne $expectedIssuer) {
        throw "Baseline issuer mismatch: expected='$expectedIssuer' actual='$actualIssuer'"
    }
    if ($actualIssuer -match '-local') {
        throw "Baseline issuer contains -local: '$actualIssuer'"
    }
    $tokenEndpoint = [string]$disc.Json.token_endpoint
    if ([string]::IsNullOrWhiteSpace($tokenEndpoint) -or -not $tokenEndpoint.StartsWith($expectedIssuer)) {
        throw "Baseline token_endpoint mismatch: '$tokenEndpoint' expected prefix '$expectedIssuer'"
    }
    $jwksUrl = "$BaseUrl/realms/$($script:BaselineRealm)/protocol/openid-connect/certs"
    $jwks = Invoke-KeycloakHttpJson -Url $jwksUrl -TimeoutSec 10
    if ($jwks.StatusCode -ne 200 -or $null -eq $jwks.Json) {
        throw "Baseline JWKS failed: HTTP $($jwks.StatusCode) url=$jwksUrl"
    }
    $keys = @($jwks.Json.keys)
    if ($keys.Count -lt 2) {
        throw "Baseline JWKS expected at least 2 keys, got $($keys.Count)"
    }
    foreach ($k in $keys) {
        if ([string]$k.kty -ne 'RSA' -or [string]::IsNullOrWhiteSpace([string]$k.kid)) {
            throw "Baseline JWKS contains non-RSA or missing kid key"
        }
    }
    return [pscustomobject]@{
        Issuer = $actualIssuer
        ExpectedIssuer = $expectedIssuer
        TokenEndpoint = $tokenEndpoint
        JwksKeyCount = $keys.Count
        JwksKids = @($keys | ForEach-Object { [string]$_.kid })
    }
}

function Assert-KeycloakSecretAcl {
    param([string]$Path = $script:KeycloakSecretFile)
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Secret path not found: $Path"
    }
    $badSids = @('S-1-1-0', 'S-1-5-11', 'S-1-5-32-545')
    $acl = Get-Acl -LiteralPath $Path
    foreach ($rule in $acl.Access) {
        if ($rule.AccessControlType -ne 'Allow') { continue }
        $sidValue = $null
        try {
            $sidValue = $rule.IdentityReference.Translate([System.Security.Principal.SecurityIdentifier]).Value
        } catch { }
        if ($null -ne $sidValue -and ($badSids -contains $sidValue)) {
            throw "Secret ACL contains broad principal: $($rule.IdentityReference.Value) ($sidValue) path=$Path"
        }
    }
}

function Get-JavaExecutablePath {
    if (-not [string]::IsNullOrWhiteSpace($env:JAVA_HOME)) {
        $candidate = Join-Path $env:JAVA_HOME 'bin\java.exe'
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { return $candidate }
    }
    $cmd = Get-Command java.exe -ErrorAction SilentlyContinue
    if ($null -ne $cmd) { return $cmd.Source }
    return $null
}

function Get-PowerShellHostPath {
    $candidates = @()
    if (-not [string]::IsNullOrWhiteSpace($PSHOME)) {
        if ($PSVersionTable.PSEdition -eq 'Core') {
            $candidates += (Join-Path $PSHOME 'pwsh.exe')
        }
        $candidates += (Join-Path $PSHOME 'powershell.exe')
        $candidates += (Join-Path $PSHOME 'pwsh.exe')
    }
    foreach ($name in @('pwsh.exe', 'powershell.exe')) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($null -ne $cmd) { $candidates += $cmd.Source }
    }
    foreach ($c in $candidates) {
        if (-not [string]::IsNullOrWhiteSpace($c) -and (Test-Path -LiteralPath $c -PathType Leaf)) { return $c }
    }
    throw 'No PowerShell host executable (pwsh.exe/powershell.exe) found for graceful shutdown helper.'
}

function Test-KeycloakPreflight {
    param(
        [string]$ExpectedH2Sha256 = '',
        [switch]$TestSkipSecretAclCheck
    )
    $errors = New-Object System.Collections.Generic.List[string]
    $info = [ordered]@{}

    if (-not (Test-Path -LiteralPath $script:KeycloakRoot -PathType Container)) {
        $errors.Add("Keycloak root not found: $($script:KeycloakRoot)")
    }
    $versionFile = Join-Path $script:KeycloakHome 'version.txt'
    if (-not (Test-Path -LiteralPath $versionFile -PathType Leaf)) {
        $errors.Add("version.txt not found: $versionFile")
    } else {
        $ver = (Get-Content -LiteralPath $versionFile -Raw -Encoding UTF8).Trim()
        $info['keycloak_version_raw'] = $ver
        if ($ver -notmatch [regex]::Escape($script:KeycloakVersion)) {
            $errors.Add("Keycloak version mismatch: expected $($script:KeycloakVersion), version.txt='$ver'")
        }
    }
    $kcBat = Join-Path $script:KeycloakHome 'bin\kc.bat'
    if (-not (Test-Path -LiteralPath $kcBat -PathType Leaf)) { $errors.Add("kc.bat not found: $kcBat") }
    $conf = Join-Path $script:KeycloakHome 'conf\keycloak.conf'
    if (-not (Test-Path -LiteralPath $conf -PathType Leaf)) { $errors.Add("keycloak.conf not found: $conf") }
    $h2 = Join-Path $script:KeycloakData 'dsbit_auth.mv.db'
    if (-not (Test-Path -LiteralPath $h2 -PathType Leaf)) {
        $errors.Add("Active H2 database not found: $h2")
    } else {
        $fi = Get-Item -LiteralPath $h2
        $info['h2_size_bytes'] = $fi.Length
        $info['h2_mtime'] = $fi.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
        if ($fi.Length -le 0) { $errors.Add("Active H2 database is empty: $h2") }
        $h2Hash = (Get-FileHash -LiteralPath $h2 -Algorithm SHA256).Hash.ToLowerInvariant()
        $info['h2_sha256'] = $h2Hash
        if (-not [string]::IsNullOrWhiteSpace($ExpectedH2Sha256) -and ($h2Hash -ne $ExpectedH2Sha256.ToLowerInvariant())) {
            $errors.Add("H2 SHA256 mismatch: expected $($ExpectedH2Sha256.ToLowerInvariant()) actual $h2Hash")
        }
    }
    if (-not (Test-Path -LiteralPath $script:KeycloakSecretFile -PathType Leaf)) {
        $errors.Add("Secret file not found: $($script:KeycloakSecretFile)")
    } elseif (-not $TestSkipSecretAclCheck) {
        try { Assert-KeycloakSecretAcl -Path $script:KeycloakSecretFile } catch { $errors.Add($_.Exception.Message) }
    }
    $java = Get-JavaExecutablePath
    if ([string]::IsNullOrWhiteSpace($java)) { $errors.Add('Java executable not found (JAVA_HOME/bin/java.exe or PATH).') } else { $info['java_exe'] = $java }
    $existing = @(Get-KeycloakProcesses)
    $info['existing_process_ids'] = @($existing | ForEach-Object { [int]$_.ProcessId })
    if ($existing.Count -gt 0) { $errors.Add("Keycloak process already running for root: $($info['existing_process_ids'] -join ',')") }
    $listeners = @(Get-KeycloakPortListeners -ListenPort $script:KeycloakPort)
    $info['port'] = $script:KeycloakPort
    $info['port_listener_pids'] = @($listeners | ForEach-Object { [int]$_.OwningProcess })
    if ($listeners.Count -gt 0) { $errors.Add("Port $($script:KeycloakPort) already in use by PID(s): $($info['port_listener_pids'] -join ',')") }
    if ($script:BaselineRealm -match '-local$') { $errors.Add("Baseline realm must not use -local suffix: $($script:BaselineRealm)") }
    if ($script:BaselineIssuer -match '-local') { $errors.Add("Baseline issuer must not contain -local: $($script:BaselineIssuer)") }
    $info['baseline_realm'] = $script:BaselineRealm
    $info['expected_issuer'] = $script:BaselineIssuer
    $info['bootstrap_done_present'] = (Test-Path -LiteralPath $script:KeycloakBootstrapDone -PathType Leaf)
    return [pscustomobject]@{ Ok = ($errors.Count -eq 0); Errors = @($errors); Info = $info }
}
