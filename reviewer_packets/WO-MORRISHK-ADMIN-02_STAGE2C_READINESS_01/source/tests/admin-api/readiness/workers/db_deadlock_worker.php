<?php
require dirname(__DIR__, 4) . '/tools/admin-api/readiness_bootstrap.php';

use app\components\admin\readiness\AuditGate;
use app\components\admin\readiness\DatabaseLockException;
use app\components\admin\readiness\PersistenceHelper;
use app\components\admin\readiness\ProductWriteHarness;
use app\components\admin\readiness\ReadinessException;

$args = readiness_parse_cli_args($argv);
$envFile = (string) ($args['env-file'] ?? '');
$auditDir = (string) ($args['audit-dir'] ?? '');
$resultFile = (string) ($args['result-file'] ?? '');
$firstId = (int) ($args['first-id'] ?? 0);
$secondId = (int) ($args['second-id'] ?? 0);
$ownReady = (string) ($args['own-ready'] ?? '');
$peerReady = (string) ($args['peer-ready'] ?? '');
if ($envFile === '' || $auditDir === '' || $resultFile === '' || $firstId <= 0 || $secondId <= 0 || $ownReady === '' || $peerReady === '') {
    fwrite(STDERR, "Invalid deadlock worker args\n");
    exit(2);
}

$result = ['ok' => false];
try {
    $pdo = readiness_pdo_from_root_env($envFile);
    $helper = new PersistenceHelper($auditDir);
    $gate = new AuditGate($helper);
    $harness = new ProductWriteHarness($pdo, $helper, $gate, 'deadlock-worker');
    $out = $harness->deadlockProbe($firstId, $secondId, $ownReady, $peerReady, 5);
    $result = ['ok' => true, 'result' => $out];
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