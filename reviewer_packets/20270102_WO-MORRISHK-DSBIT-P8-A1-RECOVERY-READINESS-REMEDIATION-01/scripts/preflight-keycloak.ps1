param(
    [string]$Root = 'F:\DsBit-Keycloak',
    [string]$ProcessName = 'java.exe',
    [int]$Port = 8081,
    [string]$BaselineRealm = 'dsbit-business-api',
    [string]$ExpectedH2Sha256 = '',
    [switch]$TestSkipSecretAclCheck
)

Set-StrictMode -Version Latest
. "$PSScriptRoot\common.ps1" -Root $Root -ProcessName $ProcessName -Port $Port -BaselineRealm $BaselineRealm

$result = Test-KeycloakPreflight -ExpectedH2Sha256 $ExpectedH2Sha256 -TestSkipSecretAclCheck:$TestSkipSecretAclCheck
$payload = [ordered]@{
    ok = $result.Ok
    errors = @($result.Errors)
    info = $result.Info
}
$payload | ConvertTo-Json -Depth 8
if (-not $result.Ok) { exit 1 }
exit 0
