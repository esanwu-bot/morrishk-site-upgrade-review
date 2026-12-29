<?php
require dirname(__DIR__, 4) . '/tools/admin-api/readiness_bootstrap.php';

use app\components\admin\readiness\AuditGate;
use app\components\admin\readiness\CommitFaultInjector;
use app\components\admin\readiness\DatabaseLockException;
use app\components\admin\readiness\PersistenceHelper;
use app\components\admin\readiness\ProductWriteHarness;
use app\components\admin\readiness\ReadinessException;

$args = readiness_parse_cli_args($argv);
$envFile = (string) ($args['env-file'] ?? '');
$auditDir = (string) ($args['audit-dir'] ?? '');
$resultFile = (string) ($args['result-file'] ?? '');
$productId = (int) ($args['product-id'] ?? 0);
$revision = (string) ($args['revision'] ?? '');
if ($envFile === '' || $auditDir === '' || $resultFile === '' || $productId <= 0 || $revision === '') {
    fwrite(STDERR, "Invalid db update worker args\n");
    exit(2);
}

$result = ['ok' => false];
try {
    $pdo = readiness_pdo_from_root_env($envFile);
    $helper = new PersistenceHelper($auditDir);
    $gate = new AuditGate($helper);
    $harness = new ProductWriteHarness($pdo, $helper, $gate, 'db-update-worker');

    $changes = [];
    if (isset($args['new-mid'])) {
        $changes['Mid'] = (int) $args['new-mid'];
    }
    if (isset($args['new-description'])) {
        $changes['Description'] = (string) $args['new-description'];
    }
    if (isset($args['new-quantity'])) {
        $changes['Quantity'] = (int) $args['new-quantity'];
    }
    $options = [];
    if (isset($args['delay-ms'])) {
        $options['pre_commit_delay_ms'] = (int) $args['delay-ms'];
    }
    if (isset($args['hold-after-update-ms'])) {
        $options['hold_after_update_ms'] = (int) $args['hold-after-update-ms'];
    }
    if (isset($args['lock-hold-before-pending-ms'])) {
        $options['lock_hold_before_pending_ms'] = (int) $args['lock-hold-before-pending-ms'];
    }
    if (isset($args['lock-timeout-seconds'])) {
        $options['lock_timeout_seconds'] = (int) $args['lock-timeout-seconds'];
    }
    if (isset($args['commit-mode'])) {
        $options['commit_mode'] = (string) $args['commit-mode'];
    } else {
        $options['commit_mode'] = CommitFaultInjector::MODE_SUCCESS;
    }
    if (!empty($args['inject-rollback'])) {
        $options['inject_rollback_before_pending'] = true;
    }
    if (!empty($args['omit-terminal-audit'])) {
        $options['omit_terminal_audit'] = true;
    }
    if (isset($args['operation-id'])) {
        $options['operation_id'] = (string) $args['operation-id'];
    }

    $updateResult = $harness->updateProduct($productId, $revision, $changes, $options);
    $result = ['ok' => true, 'result' => $updateResult];
} catch (DatabaseLockException $e) {
    $result = [
        'ok' => false,
        'exception_class' => get_class($e),
        'error_code' => $e->getErrorCodeName(),
        'driver_code' => $e->getDriverCode(),
        'sql_state' => $e->getSqlState(),
        'message' => $e->getMessage(),
    ];
} catch (ReadinessException $e) {
    $result = [
        'ok' => false,
        'exception_class' => get_class($e),
        'error_code' => $e->getErrorCodeName(),
        'message' => $e->getMessage(),
    ];
} catch (Throwable $e) {
    $result = [
        'ok' => false,
        'exception_class' => get_class($e),
        'message' => $e->getMessage(),
    ];
}
file_put_contents($resultFile, json_encode($result, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
exit(0);