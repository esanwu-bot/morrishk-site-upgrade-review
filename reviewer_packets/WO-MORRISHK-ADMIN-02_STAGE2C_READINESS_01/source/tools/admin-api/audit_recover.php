<?php

/**
 * CLI-only recovery scan for readiness verification.
 * Uses read-only admin DB credentials to resolve product revision; never writes DB.
 */
require __DIR__ . '/readiness_bootstrap.php';

use app\components\admin\readiness\AuditGate;
use app\components\admin\readiness\AuditRecovery;
use app\components\admin\readiness\PersistenceHelper;

$args = readiness_parse_cli_args($argv);
$required = ['env-file', 'audit-dir', 'lock-dir'];
foreach ($required as $key) {
    if (!isset($args[$key]) || $args[$key] === true || (string) $args[$key] === '') {
        fwrite(STDERR, "Missing required argument: --{$key}\n");
        exit(2);
    }
}

try {
    $pdo = readiness_pdo_from_admin_env((string) $args['env-file']);
    $helper = new PersistenceHelper((string) $args['audit-dir'], ['initialize' => false, 'create_dir' => false]);
    $gate = new AuditGate($helper);
    $recovery = new AuditRecovery($helper, $gate, (string) $args['lock-dir'], [
        'global_lock_wait_ms' => isset($args['global-lock-wait-ms']) ? (int) $args['global-lock-wait-ms'] : 1000,
        'product_lock_wait_ms' => isset($args['product-lock-wait-ms']) ? (int) $args['product-lock-wait-ms'] : 1000,
    ]);
    $resolver = readiness_revision_resolver_from_pdo($pdo);
    $result = $recovery->recoverAll($resolver);
    echo json_encode([
        'ok' => true,
        'result' => $result,
    ], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n";
    exit(0);
} catch (Throwable $e) {
    fwrite(STDERR, json_encode([
        'ok' => false,
        'error_class' => get_class($e),
        'error_code' => method_exists($e, 'getErrorCodeName') ? $e->getErrorCodeName() : null,
        'error' => $e->getMessage(),
    ], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n");
    exit(1);
}