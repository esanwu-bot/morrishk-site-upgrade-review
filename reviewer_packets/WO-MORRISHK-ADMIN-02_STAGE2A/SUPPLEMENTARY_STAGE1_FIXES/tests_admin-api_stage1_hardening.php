<?php

/**
 * WO-MORRISHK-ADMIN-01 Stage 1 Reviewer Findings F-01/F-03/F-04（以及 F-02 静态检查）
 * 本地加固验证脚本（CLI）。
 *
 * 运行：php tests/admin-api/stage1_hardening.php
 */
if (PHP_SAPI !== 'cli') {
    fwrite(STDERR, "CLI only.\n");
    exit(1);
}

$root = dirname(__DIR__, 2);
require $root . '/vendor/autoload.php';
require $root . '/components/admin/AdminAccess.php';

$passed = 0;
$failed = 0;

function check($condition, $label, $detail = '')
{
    global $passed, $failed;
    if ($condition) {
        $passed++;
        echo "PASS {$label}\n";
    } else {
        $failed++;
        echo "FAIL {$label}" . ($detail !== '' ? " :: {$detail}" : '') . "\n";
    }
}

function runPhp($root, $code, array $envOverrides = [])
{
    $env = [
        'SystemRoot' => getenv('SystemRoot') ?: 'C:\\Windows',
        'PATH' => getenv('PATH') ?: '',
        'MORRISHK_ADMIN_DB_DSN' => 'mysql:host=127.0.0.1;port=3306;dbname=morrishk_admin_test',
        'MORRISHK_ADMIN_DB_USERNAME' => 'morrishk_admin_test',
        'MORRISHK_ADMIN_DB_PASSWORD' => 'test-only-placeholder',
        'MORRISHK_ADMIN_COOKIE_VALIDATION_KEY' => str_repeat('a', 64),
        'MORRISHK_ADMIN_ALLOWED_USER_IDS' => '1',
        'MORRISHK_ADMIN_ALLOWED_ROLES' => '',
        'MORRISHK_ADMIN_COOKIE_PATH' => '/api/admin',
        'MORRISHK_ADMIN_COOKIE_SAMESITE' => 'Lax',
        'MORRISHK_ADMIN_COOKIE_SECURE' => '0',
        'MORRISHK_ADMIN_SESSION_TIMEOUT' => '1800',
    ];
    foreach ($envOverrides as $key => $value) {
        if ($value === null) {
            unset($env[$key]);
        } else {
            $env[$key] = (string) $value;
        }
    }
    // PHP 7.4 在 Windows 上传数组命令可绕过 cmd 引号解析，避免非 ASCII 路径/引号问题。
    $command = [PHP_BINARY, '-r', $code];
    $process = proc_open($command, [
        0 => ['pipe', 'r'],
        1 => ['pipe', 'w'],
        2 => ['pipe', 'w'],
    ], $pipes, $root, $env);
    if (!is_resource($process)) {
        return ['exit' => -1, 'out' => '', 'err' => 'proc_open failed'];
    }
    fclose($pipes[0]);
    $out = stream_get_contents($pipes[1]);
    $err = stream_get_contents($pipes[2]);
    fclose($pipes[1]);
    fclose($pipes[2]);
    $exit = proc_close($process);
    return ['exit' => $exit, 'out' => (string) $out, 'err' => (string) $err];
}

$loadConfigCode = 'require "vendor/autoload.php"; require "config/admin-api.php";';
$loadConfigJson = 'require "vendor/autoload.php"; $c = require "config/admin-api.php"; echo json_encode(["secure" => $c["components"]["session"]["cookieParams"]["secure"]]);';

// F-01：默认按 production 处理，未设置 MORRISHK_ADMIN_ENV 且 COOKIE_SECURE=0 必须拒绝启动
$r = runPhp($root, $loadConfigCode, ['MORRISHK_ADMIN_COOKIE_SECURE' => '0', 'MORRISHK_ADMIN_ENV' => null]);
check($r['exit'] !== 0 && strpos($r['out'] . $r['err'], 'MORRISHK_ADMIN_COOKIE_SECURE must be enabled') !== false, 'F-01 unset env + insecure cookie is refused by default');

// F-01：显式 production + COOKIE_SECURE=0 必须拒绝启动
$r = runPhp($root, $loadConfigCode, ['MORRISHK_ADMIN_COOKIE_SECURE' => '0', 'MORRISHK_ADMIN_ENV' => 'production']);
check($r['exit'] !== 0 && strpos($r['out'] . $r['err'], 'MORRISHK_ADMIN_COOKIE_SECURE must be enabled') !== false, 'F-01 production + insecure cookie is refused');

// F-01：显式 production + COOKIE_SECURE=1 可以启动，且 Secure=true
$r = runPhp($root, $loadConfigJson, ['MORRISHK_ADMIN_COOKIE_SECURE' => '1', 'MORRISHK_ADMIN_ENV' => 'production']);
check($r['exit'] === 0 && strpos($r['out'], '"secure":true') !== false, 'F-01 production + Secure cookie loads with secure=true', $r['out'] . $r['err']);

// F-01：本地显式 local + COOKIE_SECURE=0 可以启动，且 Secure=false
$r = runPhp($root, $loadConfigJson, ['MORRISHK_ADMIN_COOKIE_SECURE' => '0', 'MORRISHK_ADMIN_ENV' => 'local']);
check($r['exit'] === 0 && strpos($r['out'], '"secure":false') !== false, 'F-01 local + insecure cookie allowed only with explicit local env', $r['out'] . $r['err']);

// F-01：未知环境值拒绝
$r = runPhp($root, $loadConfigCode, ['MORRISHK_ADMIN_ENV' => 'staging', 'MORRISHK_ADMIN_COOKIE_SECURE' => '1']);
check($r['exit'] !== 0 && strpos($r['out'] . $r['err'], 'MORRISHK_ADMIN_ENV must be local or production') !== false, 'F-01 invalid admin env is refused');

// F-03：setup-test-db.php 拒绝远程 Host，必须在连接前失败
$r = runPhp($root, 'require "tools/admin-api/setup-test-db.php";', [
    'MORRISHK_MYSQL_HOST' => '10.1.2.3',
    'MORRISHK_MYSQL_PORT' => '3306',
    'MORRISHK_MYSQL_ROOT_USER' => 'dummy',
    'MORRISHK_MYSQL_ROOT_PASSWORD' => 'dummy',
    'MORRISHK_ADMIN_DB_PASSWORD' => 'dummy-app-password-1234',
]);
check($r['exit'] !== 0 && strpos($r['out'] . $r['err'], 'Refusing non-loopback') !== false, 'F-03 remote test DB host is refused before DDL', $r['out'] . $r['err']);

// F-03：异常端口拒绝
$r = runPhp($root, 'require "tools/admin-api/setup-test-db.php";', [
    'MORRISHK_MYSQL_HOST' => '127.0.0.1',
    'MORRISHK_MYSQL_PORT' => '99999',
    'MORRISHK_MYSQL_ROOT_USER' => 'dummy',
    'MORRISHK_MYSQL_ROOT_PASSWORD' => 'dummy',
    'MORRISHK_ADMIN_DB_PASSWORD' => 'dummy-app-password-1234',
]);
check($r['exit'] !== 0 && strpos($r['out'] . $r['err'], 'Invalid MORRISHK_MYSQL_PORT') !== false, 'F-03 invalid port is refused before DDL', $r['out'] . $r['err']);

// F-04：无 Status 属性或 Status=0 必须默认拒绝
$noStatus = new class {
    public function getId()
    {
        return '1';
    }
};
check(\app\components\admin\AdminAccess::isAllowed($noStatus) === false, 'F-04 identity without Status property is denied');

$zeroStatus = new class {
    public $Status = 0;
    public function getId()
    {
        return '1';
    }
};
check(\app\components\admin\AdminAccess::isAllowed($zeroStatus) === false, 'F-04 identity with Status=0 is denied');

// F-02：start_all.ps1 对无法读取命令行时必须 fail-closed（静态检查；本机未构造系统查询失败场景）
$startAll = (string) file_get_contents($root . '/start_all.ps1');
check(
    strpos($startAll, 'if ([string]::IsNullOrWhiteSpace($cmd))') !== false
    && strpos($startAll, '无法读取命令行，无法确认进程身份，已跳过停止') !== false,
    'F-02 start_all.ps1 fails closed when process command line is unreadable'
);

echo "\nSummary: {$passed} passed, {$failed} failed\n";
exit($failed > 0 ? 1 : 0);