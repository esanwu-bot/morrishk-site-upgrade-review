param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api'
)

Set-StrictMode -Version Latest
. "$PSScriptRoot\common.ps1" -Root $Root -ProcessName $ProcessName -Port $Port -BaselineRealm $BaselineRealm

$kcBat = Join-Path $script:KeycloakHome 'bin\kc.bat'
$logsDir = Join-Path $script:KeycloakRoot 'logs'
$runDir = Join-Path $script:KeycloakRoot 'run'
$dataParent = Join-Path $script:KeycloakRoot 'data'
foreach ($d in @($dataParent, $logsDir, $runDir)) {
    if (-not (Test-Path -LiteralPath $d -PathType Container)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
}

$env:KC_DB = 'dev-file'
$env:KC_DB_URL = "jdbc:h2:file:$($script:KeycloakData.Replace('\','/'))/dsbit_auth;NON_KEYWORDS=VALUE;DB_CLOSE_ON_EXIT=FALSE;WRITE_DELAY=0"
$env:KC_HTTP_HOST = '127.0.0.1'
$env:KC_HTTP_PORT = [string]$script:KeycloakPort
$env:KC_HOSTNAME = $script:KeycloakBaseUrl
$env:KC_HEALTH_ENABLED = 'true'
$env:KC_HTTP_MANAGEMENT_HEALTH_ENABLED = 'false'
$env:KC_LOG_CONSOLE_COLOR = 'false'

$stdoutLog = Join-Path $logsDir 'keycloak.stdout.log'
$stderrLog = Join-Path $logsDir 'keycloak.stderr.log'
if (Test-Path -LiteralPath $stdoutLog) { Move-Item -LiteralPath $stdoutLog -Destination "$stdoutLog.prev" -Force -ErrorAction SilentlyContinue }
if (Test-Path -LiteralPath $stderrLog) { Move-Item -LiteralPath $stderrLog -Destination "$stderrLog.prev" -Force -ErrorAction SilentlyContinue }

$argsLine = "start-dev --http-host=127.0.0.1 --http-port=$($script:KeycloakPort) --hostname=$($script:KeycloakBaseUrl) --health-enabled=true --http-management-health-enabled=false"
$cmdLine = "/c `"$kcBat`" $argsLine"
$proc = Start-Process -FilePath $env:ComSpec -ArgumentList $cmdLine -WindowStyle Hidden -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog -PassThru
$proc.WaitForExit()
exit $proc.ExitCode
