<?php

/**
 * CLI-only manual resolution tool for recovery_unresolved/pending operations.
 * No HTTP unlock endpoint. Uses read-only admin DB credentials to read current revision.
 */
require __DIR__ . '/readiness_bootstrap.php';

use app\components\admin\readiness\AuditGate;
use app\components\admin\readiness\AuditRecovery;
use app\components\admin\readiness\PersistenceHelper;

$args = readiness_parse_cli_args($argv);
$required = ['env-file', 'audit-dir', 'lock-dir', 'operation-id', 'product-id', 'operator', 'reason', 'resolved-as'];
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
        'global_lock_wait_ms' => 1000,
        'product_lock_wait_ms' => 1000,
    ]);
    $resolver = readiness_revision_resolver_from_pdo($pdo);
    $record = $recovery->manualResolve(
        (string) $args['operation-id'],
        (int) $args['product-id'],
        (string) $args['operator'],
        (string) $args['reason'],
        (string) $args['resolved-as'],
        $resolver
    );
    echo json_encode([
        'ok' => true,
        'record' => $record,
        'gate' => $gate->summary(),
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