<?php
require dirname(__DIR__, 4) . '/tools/admin-api/readiness_bootstrap.php';

use app\components\admin\readiness\PersistenceHelper;

$args = readiness_parse_cli_args($argv);
$auditDir = (string) ($args['audit-dir'] ?? '');
$worker = (string) ($args['worker'] ?? '0');
$count = (int) ($args['count'] ?? 10);
$delayMs = (int) ($args['delay-ms'] ?? 0);
$runId = (string) ($args['run-id'] ?? 'run');
if ($auditDir === '' || $count <= 0) {
    fwrite(STDERR, "Invalid append worker args\n");
    exit(2);
}
try {
    $helper = new PersistenceHelper($auditDir);
    for ($i = 1; $i <= $count; $i++) {
        $helper->append([
            'event' => 'pending_commit',
            'operation_id' => 'op-' . $runId . '-w' . $worker . '-' . $i,
            'product_id' => 900000 + (int) $worker,
            'before_revision' => 'sha256-' . str_repeat('a', 64),
            'expected_after_revision' => 'sha256-' . str_repeat('b', 64),
            'details' => ['worker' => $worker, 'seq' => $i, 'run_id' => $runId],
        ]);
        if ($delayMs > 0) {
            usleep($delayMs * 1000);
        }
    }
    exit(0);
} catch (Throwable $e) {
    fwrite(STDERR, get_class($e) . ': ' . $e->getMessage() . "\n");
    exit(1);
}