<?php

/**
 * CLI-only gate status check for readiness tests and controlled operations.
 * No HTTP exposure.
 */
require __DIR__ . '/readiness_bootstrap.php';

use app\components\admin\readiness\AuditGate;
use app\components\admin\readiness\AuditRecovery;
use app\components\admin\readiness\PersistenceHelper;

$args = readiness_parse_cli_args($argv);
$auditDir = isset($args['audit-dir']) ? (string) $args['audit-dir'] : '';
$productId = isset($args['product-id']) ? (int) $args['product-id'] : 0;
if ($auditDir === '' || $productId <= 0) {
    fwrite(STDERR, "Usage: php audit_gate_check.php --audit-dir=... --product-id=...\n");
    exit(2);
}

try {
    $helper = new PersistenceHelper($auditDir, ['initialize' => false, 'create_dir' => false]);
    $gate = new AuditGate($helper);
    $summary = $gate->summary();
    $blocked = in_array($productId, $summary['blocked_products'], true);
    $result = [
        'audit_dir' => $auditDir,
        'product_id' => $productId,
        'allowed' => !$blocked,
        'blocked' => $blocked,
        'summary' => $summary,
    ];
    echo json_encode($result, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n";
    exit($blocked ? 10 : 0);
} catch (Throwable $e) {
    $result = [
        'audit_dir' => $auditDir,
        'product_id' => $productId,
        'allowed' => false,
        'blocked' => true,
        'fail_closed' => true,
        'error_class' => get_class($e),
        'error' => $e->getMessage(),
    ];
    echo json_encode($result, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n";
    exit(11);
}