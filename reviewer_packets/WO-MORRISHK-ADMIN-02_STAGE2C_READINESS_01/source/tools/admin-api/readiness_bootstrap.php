<?php

/**
 * Shared CLI bootstrap for Stage 2-C readiness tools and tests.
 * Contains no credentials; reads env files / environment variables at runtime.
 */

if (PHP_SAPI !== 'cli') {
    fwrite(STDERR, "CLI only.\n");
    exit(1);
}

$readinessRoot = dirname(__DIR__, 2);
require_once $readinessRoot . '/vendor/autoload.php';

spl_autoload_register(static function ($class) use ($readinessRoot) {
    $prefix = 'app\\';
    if (strncmp($class, $prefix, strlen($prefix)) !== 0) {
        return;
    }
    $relative = substr($class, strlen($prefix));
    $path = $readinessRoot . '/' . str_replace('\\', '/', $relative) . '.php';
    if (is_file($path)) {
        require $path;
    }
});

function readiness_load_env_file($path)
{
    if (!is_string($path) || $path === '' || !is_file($path)) {
        throw new RuntimeException('Env file not found: ' . $path);
    }
    foreach (file($path, FILE_IGNORE_NEW_LINES) as $line) {
        $line = trim($line);
        if ($line === '' || $line[0] === ';' || $line[0] === '#') {
            continue;
        }
        $pos = strpos($line, '=');
        if ($pos === false) {
            continue;
        }
        putenv(substr($line, 0, $pos) . '=' . substr($line, $pos + 1));
    }
}

function readiness_parse_cli_args($argv)
{
    $out = [];
    foreach (array_slice($argv, 1) as $arg) {
        if (strncmp($arg, '--', 2) !== 0) {
            continue;
        }
        $arg = substr($arg, 2);
        $pos = strpos($arg, '=');
        if ($pos === false) {
            $out[$arg] = true;
        } else {
            $out[substr($arg, 0, $pos)] = substr($arg, $pos + 1);
        }
    }
    return $out;
}

function readiness_pdo_from_admin_env($envFile = null)
{
    if ($envFile !== null && $envFile !== '') {
        readiness_load_env_file($envFile);
    }
    $dsn = getenv('MORRISHK_ADMIN_DB_DSN');
    $user = getenv('MORRISHK_ADMIN_DB_USERNAME');
    $pass = getenv('MORRISHK_ADMIN_DB_PASSWORD');
    if (!$dsn || !$user) {
        throw new RuntimeException('MORRISHK_ADMIN_DB_DSN / USERNAME are required.');
    }
    $pdo = new PDO($dsn, $user, $pass === false ? '' : $pass, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_EMULATE_PREPARES => false,
    ]);
    readiness_assert_test_database($pdo);
    return $pdo;
}

function readiness_pdo_from_root_env($envFile = null)
{
    if ($envFile !== null && $envFile !== '') {
        readiness_load_env_file($envFile);
    }
    $user = getenv('MORRISHK_MYSQL_ROOT_USER');
    $pass = getenv('MORRISHK_MYSQL_ROOT_PASSWORD');
    if (!$user) {
        throw new RuntimeException('MORRISHK_MYSQL_ROOT_USER is required for test DB writes.');
    }
    $host = getenv('MORRISHK_MYSQL_HOST') ?: '127.0.0.1';
    $port = (int) (getenv('MORRISHK_MYSQL_PORT') ?: 3306);
    if (!in_array($host, ['127.0.0.1', 'localhost', '::1'], true)) {
        throw new RuntimeException('Refusing non-loopback MySQL host: ' . $host);
    }
    $pdo = new PDO(
        'mysql:host=' . $host . ';port=' . $port . ';dbname=morrishk_admin_test;charset=utf8',
        $user,
        $pass === false ? '' : $pass,
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]
    );
    readiness_assert_test_database($pdo);
    return $pdo;
}

function readiness_assert_test_database(PDO $pdo)
{
    $db = (string) $pdo->query('SELECT DATABASE()')->fetchColumn();
    if ($db !== 'morrishk_admin_test') {
        throw new RuntimeException('Refusing non-test database: ' . $db);
    }
    return true;
}

function readiness_revision_resolver_from_pdo(PDO $pdo)
{
    return static function ($productId) use ($pdo) {
        $stmt = $pdo->prepare('SELECT * FROM `snsii_product` WHERE `id` = :id');
        $stmt->execute([':id' => (int) $productId]);
        $row = $stmt->fetch(PDO::FETCH_ASSOC);
        if (!$row) {
            return 'missing-product-row';
        }
        return \app\components\admin\ProductRevision::fromRow($row);
    };
}