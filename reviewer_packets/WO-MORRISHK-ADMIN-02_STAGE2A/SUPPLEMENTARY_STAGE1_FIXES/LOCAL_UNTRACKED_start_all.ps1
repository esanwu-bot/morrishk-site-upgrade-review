#Requires -Version 5.1
<#
.SYNOPSIS
    一键启动 Morrishk 本地开发环境：MySQL 5.7.26 + Yii2 API (8080) + Next.js 前台 (3000)
    + 独立管理 API (8081) + 独立管理后台 React + Vite SPA (5174)。

.DESCRIPTION
    本机使用 phpStudy 的 MySQL 5.7.26、PHP 7.4.3 NTS 与 Node 22 运行。
    MySQL 5.7 对应项目生产 5.7 主线，本机 3306 端口包含 morris 库。
    服务默认使用本地 Mock 安全模式，不连接 Ds Bit 或任何真实上游。
    独立管理 API 从 tools\admin-api\.env.local 读取环境变量，默认使用隔离测试库
    morrishk_admin_test（合成数据），不连接 morris 或生产库。

.PARAMETER Stop
    停止由本脚本启动的 Yii2 API、Next.js 前台、独立管理 API 与独立管理后台进程
    （不停止 MySQL，避免影响其他项目）。

.PARAMETER RebuildFrontend
    启动前重新执行 Next.js 构建（next build --webpack）。

.PARAMETER FrontendPort
    Next.js 监听端口，默认 3000。

.PARAMETER ApiPort
    Yii2 API 监听端口，默认 8080。

.PARAMETER MysqlPort
    MySQL 5.7.26 端口，默认 3306。

.PARAMETER AdminApiPort
    独立管理 API 监听端口，默认 8081。

.PARAMETER AdminFrontendPort
    独立管理后台 React + Vite SPA 监听端口，默认 5174。

.PARAMETER DbUser
    MySQL 本地账号，默认优先读取 MORRISHK_DB_USERNAME，否则 root。

.PARAMETER DbPassword
    MySQL 本地密码，默认优先读取 MORRISHK_DB_PASSWORD，否则 root（phpStudy 本地默认）。

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\start_all.ps1

.EXAMPLE
    .\start_all.ps1 -RebuildFrontend

.EXAMPLE
    .\start_all.ps1 -Stop
#>
[CmdletBinding()]
param(
    [switch]$Stop,
    [switch]$RebuildFrontend,
    [int]$FrontendPort = 3000,
    [int]$ApiPort = 8080,
    [int]$MysqlPort = 3306,
    [int]$AdminApiPort = 8081,
    [int]$AdminFrontendPort = 5174,
    [string]$DbUser = '',
    [string]$DbPassword = ''
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($ProjectRoot)) {
    $ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
}
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
$FrontendDir = Join-Path $ProjectRoot 'frontend'
$AdminDir = Join-Path $ProjectRoot 'admin'
$AdminEnvFile = Join-Path $ProjectRoot 'tools\admin-api\.env.local'
$RuntimeDir = Join-Path $ProjectRoot 'runtime\start_all'
$ApiPidFile = Join-Path $RuntimeDir 'api.pid'
$FrontendPidFile = Join-Path $RuntimeDir 'frontend.pid'
$AdminApiPidFile = Join-Path $RuntimeDir 'admin-api.pid'
$AdminFrontendPidFile = Join-Path $RuntimeDir 'admin-frontend.pid'

$PhpExe = 'D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe'
$NodeDir = 'C:\Users\Administrator\.workbuddy-ai\binaries\node\versions\22.23.4-6'
$NodeExe = Join-Path $NodeDir 'node.exe'
$MySqlBase = 'D:\phpstudy_pro\Extensions\MySQL5.7.26'
$MySqlExe = Join-Path $MySqlBase 'bin\mysqld.exe'
$MySqlClient = Join-Path $MySqlBase 'bin\mysql.exe'
$MySqlIni = Join-Path $MySqlBase 'my.ini'

if ([string]::IsNullOrWhiteSpace($DbUser)) {
    if (-not [string]::IsNullOrWhiteSpace($env:MORRISHK_DB_USERNAME)) {
        $DbUser = $env:MORRISHK_DB_USERNAME
    } else {
        $DbUser = 'root'
    }
}
if ([string]::IsNullOrWhiteSpace($DbPassword)) {
    if (-not [string]::IsNullOrWhiteSpace($env:MORRISHK_DB_PASSWORD)) {
        $DbPassword = $env:MORRISHK_DB_PASSWORD
    } else {
        $DbPassword = 'root'
    }
}

function Write-Step {
    param([string]$Message)
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Write-Ok {
    param([string]$Message)
    Write-Host "    [OK] $Message" -ForegroundColor Green
}

function Write-Warn {
    param([string]$Message)
    Write-Host "    [WARN] $Message" -ForegroundColor Yellow
}

function Test-TcpPort {
    param([int]$Port)
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if (-not $iar.AsyncWaitHandle.WaitOne(500, $false)) {
            return $false
        }
        $client.EndConnect($iar)
        return $true
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

function Get-MySqlVersion {
    param([int]$Port, [string]$User, [string]$Password)
    if (-not (Test-Path -LiteralPath $MySqlClient)) { return $null }
    $mysqlArgs = @(
        '-h127.0.0.1',
        "-P$Port",
        "-u$User",
        '--connect-timeout=3',
        '-N',
        '-e',
        'SELECT VERSION();'
    )
    if (-not [string]::IsNullOrEmpty($Password)) {
        $mysqlArgs += "--password=$Password"
    }
    $oldEap = $ErrorActionPreference
    try {
        # mysql.exe 会向 stderr 打印 "Using a password..." 警告；
        # Windows PowerShell 5.1 在 ErrorActionPreference=Stop 时会把该警告当异常，这里临时降级。
        $ErrorActionPreference = 'Continue'
        $out = & $MySqlClient @mysqlArgs 2>$null
        $code = $LASTEXITCODE
    } catch {
        return $null
    } finally {
        $ErrorActionPreference = $oldEap
    }
    if ($code -ne 0) { return $null }
    $line = $out | Select-Object -First 1
    if ($null -eq $line) { return $null }
    return $line.ToString().Trim()
}

function Test-ApiHealthy {
    param([int]$Port)
    try {
        $r = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/v1/health" -TimeoutSec 3 -ErrorAction Stop
        if ($r.code -eq 0 -and $r.data -and $r.data.status -eq 'ok' -and $r.data.provider -eq 'mock') {
            return $true
        }
        return $false
    } catch {
        return $false
    }
}

function Test-FrontendHealthy {
    param([int]$Port)
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/de" -UseBasicParsing -TimeoutSec 5 -MaximumRedirection 0 -ErrorAction Stop
        return ($r.StatusCode -eq 200)
    } catch {
        return $false
    }
}

function Test-AdminApiHealthy {
    param([int]$Port)
    try {
        $r = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/admin/health" -TimeoutSec 3 -ErrorAction Stop
        if ($r.code -eq 0 -and $r.data -and $r.data.status -eq 'ok' -and $r.data.service -eq 'morrishk-admin-api') {
            return $true
        }
        return $false
    } catch {
        return $false
    }
}

function Test-AdminFrontendHealthy {
    param([int]$Port)
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/" -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
        return ($r.StatusCode -eq 200 -and $r.Content -match 'Morrishk')
    } catch {
        return $false
    }
}

function Get-ProcessCommandLine {
    param([int]$ProcessId)
    try {
        $p = Get-CimInstance Win32_Process -Filter "ProcessId=$ProcessId" -ErrorAction Stop
        if ($p) { return $p.CommandLine }
    } catch { }
    return ''
}

function Stop-StartedService {
    param(
        [string]$Name,
        [string]$PidFile,
        [string]$ExpectedPattern
    )
    if (-not (Test-Path -LiteralPath $PidFile)) {
        Write-Warn "$Name 未发现 PID 记录（$PidFile），跳过"
        return
    }
    $raw = (Get-Content -LiteralPath $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
    $procId = 0
    if (-not [int]::TryParse($raw, [ref]$procId)) {
        Write-Warn "$Name PID 文件内容无效，删除记录"
        Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
        return
    }
    $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
    if (-not $proc) {
        Write-Warn "$Name PID=$procId 已不存在，清理 PID 记录"
        Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
        return
    }
    $cmd = Get-ProcessCommandLine -ProcessId $procId
    if ([string]::IsNullOrWhiteSpace($cmd)) {
        Write-Warn "$Name PID=$procId 无法读取命令行，无法确认进程身份，已跳过停止（请手工确认）"
        return
    }
    if ($cmd -notmatch $ExpectedPattern) {
        Write-Warn "$Name PID=$procId 命令行不匹配 '$ExpectedPattern'，为避免误杀跳过（请手工确认）"
        return
    }
    Stop-Process -Id $procId -Force -ErrorAction Stop
    Start-Sleep -Milliseconds 500
    Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
    Write-Ok "$Name 已停止 (PID=$procId)"
}

if ($Stop) {
    Write-Step '停止由 start_all.ps1 启动的服务'
    Stop-StartedService -Name 'Next.js 前台' -PidFile $FrontendPidFile -ExpectedPattern 'next'
    Stop-StartedService -Name 'Yii2 API' -PidFile $ApiPidFile -ExpectedPattern 'php\.exe|router\.php'
    Stop-StartedService -Name '独立管理后台' -PidFile $AdminFrontendPidFile -ExpectedPattern 'vite'
    Stop-StartedService -Name '独立管理 API' -PidFile $AdminApiPidFile -ExpectedPattern 'php\.exe|router\.php'
    Write-Host ''
    Write-Host 'MySQL 未自动停止（避免影响其他使用 3306 的本地项目）。' -ForegroundColor DarkGray
    exit 0
}

Write-Step "项目目录: $ProjectRoot"
if (-not (Test-Path -LiteralPath $FrontendDir)) { throw "未找到前端目录: $FrontendDir" }
if (-not (Test-Path -LiteralPath $PhpExe)) { throw "未找到 PHP 7.4.3: $PhpExe" }
if (-not (Test-Path -LiteralPath $NodeExe)) { throw "未找到 Node 22: $NodeExe" }
if (-not (Test-Path -LiteralPath $MySqlExe)) { throw "未找到 MySQL 5.7.26: $MySqlExe" }
if (-not (Test-Path -LiteralPath (Join-Path $ProjectRoot 'web\api\router.php'))) { throw '未找到 Yii2 API 入口 web\api\router.php' }
if (-not (Test-Path -LiteralPath $AdminDir)) { throw "未找到独立管理后台目录: $AdminDir" }
if (-not (Test-Path -LiteralPath (Join-Path $AdminDir 'node_modules\vite\bin\vite.js'))) { throw '未找到独立管理后台 Vite CLI（请先在 admin 目录执行 pnpm install）' }
if (-not (Test-Path -LiteralPath $AdminEnvFile)) { throw "未找到独立管理 API 环境文件: $AdminEnvFile（请先复制 tools\admin-api\admin-api.env.example 为 .env.local 并填写本地隔离测试库配置）" }
if (-not (Test-Path -LiteralPath (Join-Path $ProjectRoot 'web\admin-api\router.php'))) { throw '未找到独立管理 API 入口 web\admin-api\router.php' }
New-Item -ItemType Directory -Path $RuntimeDir -Force | Out-Null

# ---------------------------------------------------------------------------
# 1. MySQL 5.7.26
# ---------------------------------------------------------------------------
Write-Step "检查 MySQL 5.7.26 (127.0.0.1:$MysqlPort)"
if (Test-TcpPort -Port $MysqlPort) {
    $ver = Get-MySqlVersion -Port $MysqlPort -User $DbUser -Password $DbPassword
    if ($ver) {
        if ($ver -notmatch '^5\.7\.') {
            Write-Warn "端口 $MysqlPort 上监听的 MySQL 版本是 $ver，不是预期的 5.7.x；脚本不会改动该实例"
        } else {
            Write-Ok "MySQL 已运行，版本 $ver"
        }
    } else {
        Write-Warn "端口 $MysqlPort 已被占用，但使用本地账号无法连接（可核对 -DbUser / -DbPassword）；继续启动前后台"
    }
} else {
    Write-Host "    未运行，启动 MySQL 5.7.26..."
    if (-not (Test-Path -LiteralPath $MySqlIni)) { throw "未找到 MySQL 配置: $MySqlIni" }
    $mysqlOut = Join-Path $RuntimeDir 'mysql.out.log'
    $mysqlErr = Join-Path $RuntimeDir 'mysql.err.log'
    Start-Process -FilePath $MySqlExe -ArgumentList @("--defaults-file=$MySqlIni", '--console') -WorkingDirectory $MySqlBase -WindowStyle Hidden -RedirectStandardOutput $mysqlOut -RedirectStandardError $mysqlErr | Out-Null

    $deadline = (Get-Date).AddSeconds(35)
    while ((Get-Date) -lt $deadline -and -not (Test-TcpPort -Port $MysqlPort)) {
        Start-Sleep -Milliseconds 500
    }
    if (-not (Test-TcpPort -Port $MysqlPort)) {
        Write-Warn 'MySQL 5.7.26 启动超时，最近错误日志如下:'
        $latestErr = Get-ChildItem -LiteralPath (Join-Path $MySqlBase 'data') -Filter '*.err' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($latestErr) { Get-Content -LiteralPath $latestErr.FullName -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        throw "MySQL 5.7.26 未能监听 127.0.0.1:$MysqlPort"
    }
    $ver = $null
    $deadline = (Get-Date).AddSeconds(20)
    while ((Get-Date) -lt $deadline -and -not $ver) {
        $ver = Get-MySqlVersion -Port $MysqlPort -User $DbUser -Password $DbPassword
        if (-not $ver) { Start-Sleep -Milliseconds 500 }
    }
    if ($ver) {
        if ($ver -notmatch '^5\.7\.') { throw "启动后的 MySQL 版本是 $ver，不是预期 5.7.x" }
        Write-Ok "MySQL 5.7.26 已启动，版本 $ver"
    } else {
        Write-Warn "MySQL 端口已监听，但账号无法读取版本；可核对 -DbUser / -DbPassword"
    }
}

# ---------------------------------------------------------------------------
# 2. Yii2 API (8080)
# ---------------------------------------------------------------------------
Write-Step "检查 Yii2 API (127.0.0.1:$ApiPort)"
if (Test-TcpPort -Port $ApiPort) {
    if (Test-ApiHealthy -Port $ApiPort) {
        Write-Ok "Yii2 API 已在运行（Mock 健康检查通过）"
    } else {
        throw "端口 $ApiPort 已被占用，且不是可用的 Yii2 API；请先释放端口或使用 -ApiPort 指定其他端口"
    }
} else {
    $apiOut = Join-Path $RuntimeDir 'api.out.log'
    $apiErr = Join-Path $RuntimeDir 'api.err.log'

    $saved = @{
        PRODUCT_DATA_PROVIDER    = $env:PRODUCT_DATA_PROVIDER
        MOCK_SCENARIO            = $env:MOCK_SCENARIO
        DSBIT_PRODUCT_READ_ENABLED = $env:DSBIT_PRODUCT_READ_ENABLED
        MORRISHK_API_DEBUG       = $env:MORRISHK_API_DEBUG
    }
    try {
        $env:PRODUCT_DATA_PROVIDER = 'mock'
        $env:MOCK_SCENARIO = 'normal'
        $env:DSBIT_PRODUCT_READ_ENABLED = 'false'
        Remove-Item Env:\MORRISHK_API_DEBUG -ErrorAction SilentlyContinue

        $apiProc = Start-Process -FilePath $PhpExe -ArgumentList @('-S', "127.0.0.1:$ApiPort", '-t', 'web/api', 'web/api/router.php') -WorkingDirectory $ProjectRoot -WindowStyle Hidden -RedirectStandardOutput $apiOut -RedirectStandardError $apiErr -PassThru
        Set-Content -LiteralPath $ApiPidFile -Value $apiProc.Id -Encoding ASCII
    } finally {
        foreach ($key in $saved.Keys) {
            $value = $saved[$key]
            if ($null -eq $value) {
                Remove-Item "Env:\$key" -ErrorAction SilentlyContinue
            } else {
                Set-Item "Env:\$key" -Value $value
            }
        }
    }

    $deadline = (Get-Date).AddSeconds(20)
    $ok = $false
    while ((Get-Date) -lt $deadline) {
        if (-not (Get-Process -Id $apiProc.Id -ErrorAction SilentlyContinue)) { break }
        if (Test-ApiHealthy -Port $ApiPort) { $ok = $true; break }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ok) {
        Write-Warn "Yii2 API 健康检查失败，查看日志: $apiErr"
        if (Test-Path -LiteralPath $apiErr) { Get-Content -LiteralPath $apiErr -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        if ($apiProc -and (Get-Process -Id $apiProc.Id -ErrorAction SilentlyContinue)) { Stop-Process -Id $apiProc.Id -Force -ErrorAction SilentlyContinue }
        Remove-Item -LiteralPath $ApiPidFile -Force -ErrorAction SilentlyContinue
        throw "Yii2 API 未能在 127.0.0.1:$ApiPort 正常启动"
    }
    Write-Ok "Yii2 API 已启动 (PID=$($apiProc.Id), Mock 模式)"
}

# ---------------------------------------------------------------------------
# 3. Next.js 前台 (3000)
# ---------------------------------------------------------------------------
Write-Step "检查 Next.js 前台 (127.0.0.1:$FrontendPort)"
if (Test-TcpPort -Port $FrontendPort) {
    if (Test-FrontendHealthy -Port $FrontendPort) {
        Write-Ok "Next.js 前台已在运行（/de 返回 HTTP 200）"
    } else {
        throw "端口 $FrontendPort 已被占用，且 /de 健康检查未通过；请先释放端口或使用 -FrontendPort 指定其他端口"
    }
} else {
    $nextBin = Join-Path $FrontendDir 'node_modules\next\dist\bin\next'
    if (-not (Test-Path -LiteralPath $nextBin)) { throw "未找到 Next.js CLI: $nextBin（请先在 frontend 安装依赖）" }
    $buildId = Join-Path $FrontendDir '.next\BUILD_ID'
    $frontOut = Join-Path $RuntimeDir 'frontend.out.log'
    $frontErr = Join-Path $RuntimeDir 'frontend.err.log'

    $savedPath = $env:Path
    $savedEnv = @{
        PATH            = $env:Path
        API_MODE        = $env:API_MODE
        API_BASE_URL    = $env:API_BASE_URL
        API_TIMEOUT_MS  = $env:API_TIMEOUT_MS
    }
    try {
        $env:Path = "$NodeDir;$env:Path"

        if ($RebuildFrontend -or -not (Test-Path -LiteralPath $buildId)) {
            Write-Host '    执行前端构建: next build --webpack ...'
            Push-Location -LiteralPath $FrontendDir
            try {
                & $NodeExe $nextBin build --webpack
                if ($LASTEXITCODE -ne 0) { throw "前端构建失败，退出码 $LASTEXITCODE" }
            } finally {
                Pop-Location
            }
            Write-Ok '前端构建完成'
        }

        $env:API_MODE = 'real'
        $env:API_BASE_URL = "http://127.0.0.1:$ApiPort/api/v1"
        $env:API_TIMEOUT_MS = '8000'

        $frontProc = Start-Process -FilePath $NodeExe -ArgumentList @($nextBin, 'start', '-p', "$FrontendPort", '-H', '127.0.0.1') -WorkingDirectory $FrontendDir -WindowStyle Hidden -RedirectStandardOutput $frontOut -RedirectStandardError $frontErr -PassThru
        Set-Content -LiteralPath $FrontendPidFile -Value $frontProc.Id -Encoding ASCII
    } finally {
        $env:Path = $savedPath
        foreach ($key in @('API_MODE', 'API_BASE_URL', 'API_TIMEOUT_MS')) {
            $value = $savedEnv[$key]
            if ($null -eq $value) {
                Remove-Item "Env:\$key" -ErrorAction SilentlyContinue
            } else {
                Set-Item "Env:\$key" -Value $value
            }
        }
    }

    $deadline = (Get-Date).AddSeconds(40)
    $ok = $false
    while ((Get-Date) -lt $deadline) {
        if (-not (Get-Process -Id $frontProc.Id -ErrorAction SilentlyContinue)) { break }
        if (Test-FrontendHealthy -Port $FrontendPort) { $ok = $true; break }
        Start-Sleep -Milliseconds 700
    }
    if (-not $ok) {
        Write-Warn "Next.js 前台健康检查失败，查看日志: $frontOut / $frontErr"
        if (Test-Path -LiteralPath $frontOut) { Get-Content -LiteralPath $frontOut -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        if (Test-Path -LiteralPath $frontErr) { Get-Content -LiteralPath $frontErr -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        if ($frontProc -and (Get-Process -Id $frontProc.Id -ErrorAction SilentlyContinue)) { Stop-Process -Id $frontProc.Id -Force -ErrorAction SilentlyContinue }
        Remove-Item -LiteralPath $FrontendPidFile -Force -ErrorAction SilentlyContinue
        throw "Next.js 前台未能在 127.0.0.1:$FrontendPort 正常启动"
    }
    Write-Ok "Next.js 前台已启动 (PID=$($frontProc.Id), API_MODE=real)"
}

# ---------------------------------------------------------------------------
# 4. 独立管理 API (8081)
# ---------------------------------------------------------------------------
Write-Step "检查独立管理 API (127.0.0.1:$AdminApiPort)"
if (Test-TcpPort -Port $AdminApiPort) {
    if (Test-AdminApiHealthy -Port $AdminApiPort) {
        Write-Ok "独立管理 API 已在运行（/api/admin/health 健康检查通过）"
    } else {
        throw "端口 $AdminApiPort 已被占用，且独立管理 API 健康检查未通过；请先释放端口或使用 -AdminApiPort 指定其他端口"
    }
} else {
    $adminApiOut = Join-Path $RuntimeDir 'admin-api.out.log'
    $adminApiErr = Join-Path $RuntimeDir 'admin-api.err.log'
    $savedAdminEnv = @{}
    try {
        Get-Content -LiteralPath $AdminEnvFile | ForEach-Object {
            $line = $_.Trim().TrimStart([char]0xFEFF)
            if ($line -eq '' -or $line.StartsWith(';') -or $line.StartsWith('#')) { return }
            $idx = $line.IndexOf('=')
            if ($idx -gt 0) {
                $key = $line.Substring(0, $idx).Trim()
                $value = $line.Substring($idx + 1).Trim()
                if (-not $savedAdminEnv.ContainsKey($key)) {
                    $savedAdminEnv[$key] = [Environment]::GetEnvironmentVariable($key, 'Process')
                }
                [Environment]::SetEnvironmentVariable($key, $value, 'Process')
            }
        }

        $adminApiProc = Start-Process -FilePath $PhpExe -ArgumentList @('-S', "127.0.0.1:$AdminApiPort", '-t', 'web/admin-api', 'web/admin-api/router.php') -WorkingDirectory $ProjectRoot -WindowStyle Hidden -RedirectStandardOutput $adminApiOut -RedirectStandardError $adminApiErr -PassThru
        Set-Content -LiteralPath $AdminApiPidFile -Value $adminApiProc.Id -Encoding ASCII
    } finally {
        foreach ($key in $savedAdminEnv.Keys) {
            $value = $savedAdminEnv[$key]
            if ($null -eq $value) {
                Remove-Item "Env:\$key" -ErrorAction SilentlyContinue
            } else {
                Set-Item "Env:\$key" -Value $value
            }
        }
    }

    $deadline = (Get-Date).AddSeconds(20)
    $ok = $false
    while ((Get-Date) -lt $deadline) {
        if (-not (Get-Process -Id $adminApiProc.Id -ErrorAction SilentlyContinue)) { break }
        if (Test-AdminApiHealthy -Port $AdminApiPort) { $ok = $true; break }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ok) {
        Write-Warn "独立管理 API 健康检查失败，查看日志: $adminApiOut / $adminApiErr"
        if (Test-Path -LiteralPath $adminApiOut) { Get-Content -LiteralPath $adminApiOut -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        if (Test-Path -LiteralPath $adminApiErr) { Get-Content -LiteralPath $adminApiErr -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        if ($adminApiProc -and (Get-Process -Id $adminApiProc.Id -ErrorAction SilentlyContinue)) { Stop-Process -Id $adminApiProc.Id -Force -ErrorAction SilentlyContinue }
        Remove-Item -LiteralPath $AdminApiPidFile -Force -ErrorAction SilentlyContinue
        throw "独立管理 API 未能在 127.0.0.1:$AdminApiPort 正常启动"
    }
    Write-Ok "独立管理 API 已启动 (PID=$($adminApiProc.Id), /api/admin)"
}

# ---------------------------------------------------------------------------
# 5. 独立管理后台 React + Vite SPA (5174)
# ---------------------------------------------------------------------------
Write-Step "检查独立管理后台 (127.0.0.1:$AdminFrontendPort)"
if (Test-TcpPort -Port $AdminFrontendPort) {
    if (Test-AdminFrontendHealthy -Port $AdminFrontendPort) {
        Write-Ok "独立管理后台已在运行（首页返回 HTTP 200）"
    } else {
        throw "端口 $AdminFrontendPort 已被占用，且独立管理后台健康检查未通过；请先释放端口或使用 -AdminFrontendPort 指定其他端口"
    }
} else {
    $adminViteEntry = Join-Path $AdminDir 'node_modules\vite\bin\vite.js'
    $adminFrontOut = Join-Path $RuntimeDir 'admin-frontend.out.log'
    $adminFrontErr = Join-Path $RuntimeDir 'admin-frontend.err.log'
    $savedFrontendEnv = @{}
    try {
        $adminFrontendVars = @{
            VITE_ADMIN_DEV_API_TARGET = "http://127.0.0.1:$AdminApiPort"
            VITE_ADMIN_PORT           = "$AdminFrontendPort"
        }
        foreach ($key in $adminFrontendVars.Keys) {
            $savedFrontendEnv[$key] = [Environment]::GetEnvironmentVariable($key, 'Process')
            [Environment]::SetEnvironmentVariable($key, $adminFrontendVars[$key], 'Process')
        }

        $adminFrontProc = Start-Process -FilePath $NodeExe -ArgumentList @($adminViteEntry, '--host', '127.0.0.1') -WorkingDirectory $AdminDir -WindowStyle Hidden -RedirectStandardOutput $adminFrontOut -RedirectStandardError $adminFrontErr -PassThru
        Set-Content -LiteralPath $AdminFrontendPidFile -Value $adminFrontProc.Id -Encoding ASCII
    } finally {
        foreach ($key in $savedFrontendEnv.Keys) {
            $value = $savedFrontendEnv[$key]
            if ($null -eq $value) {
                Remove-Item "Env:\$key" -ErrorAction SilentlyContinue
            } else {
                Set-Item "Env:\$key" -Value $value
            }
        }
    }

    $deadline = (Get-Date).AddSeconds(30)
    $ok = $false
    while ((Get-Date) -lt $deadline) {
        if (-not (Get-Process -Id $adminFrontProc.Id -ErrorAction SilentlyContinue)) { break }
        if (Test-AdminFrontendHealthy -Port $AdminFrontendPort) { $ok = $true; break }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ok) {
        Write-Warn "独立管理后台健康检查失败，查看日志: $adminFrontOut / $adminFrontErr"
        if (Test-Path -LiteralPath $adminFrontOut) { Get-Content -LiteralPath $adminFrontOut -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        if (Test-Path -LiteralPath $adminFrontErr) { Get-Content -LiteralPath $adminFrontErr -Tail 20 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "      $_" } }
        if ($adminFrontProc -and (Get-Process -Id $adminFrontProc.Id -ErrorAction SilentlyContinue)) { Stop-Process -Id $adminFrontProc.Id -Force -ErrorAction SilentlyContinue }
        Remove-Item -LiteralPath $AdminFrontendPidFile -Force -ErrorAction SilentlyContinue
        throw "独立管理后台未能在 127.0.0.1:$AdminFrontendPort 正常启动"
    }
    Write-Ok "独立管理后台已启动 (PID=$($adminFrontProc.Id))"
}

Write-Host ''
Write-Host '================ Morrishk 本地环境已就绪 ================' -ForegroundColor Green
Write-Host "  MySQL 5.7.26 : 127.0.0.1:$MysqlPort（数据库 morris）"
Write-Host "  Yii2 API     : http://127.0.0.1:$ApiPort/api/v1/health"
Write-Host "  Next.js 前台 : http://127.0.0.1:$FrontendPort/de   （/ja /es /id 同样可用）"
Write-Host "  独立管理 API : http://127.0.0.1:$AdminApiPort/api/admin/health"
Write-Host "  独立管理后台 : http://127.0.0.1:$AdminFrontendPort/   （React + Vite SPA）"
Write-Host "  日志目录     : $RuntimeDir"
Write-Host '  停止服务     : .\start_all.ps1 -Stop   （不停止 MySQL）'
Write-Host '  说明         : 前后台为本地 Mock 安全模式；独立管理后台仅使用隔离测试库 morrishk_admin_test'
Write-Host '=========================================================' -ForegroundColor Green