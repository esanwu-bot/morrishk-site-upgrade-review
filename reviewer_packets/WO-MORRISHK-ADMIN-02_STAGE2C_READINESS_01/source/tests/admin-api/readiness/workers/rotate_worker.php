<?php
require dirname(__DIR__, 4) . '/tools/admin-api/readiness_bootstrap.php';

use app\components\admin\readiness\PersistenceHelper;

$args = readiness_parse_cli_args($argv);
$auditDir = (string) ($args['audit-dir'] ?? '');
$iterations = (int) ($args['iterations'] ?? 20);
$delayMs = (int) ($args['delay-ms'] ?? 5);
if ($auditDir === '' || $iterations <= 0) {
    fwrite(STDERR, "Invalid rotate worker args\n");
    exit(2);
}
try {
    $helper = new PersistenceHelper($auditDir);
    $rotations = [];
    for ($i = 0; $i < $iterations; $i++) {
        clearstatcache();
        $name = $helper->rotate();
        if ($name !== null) {
            $rotations[] = $name;
        }
        if ($delayMs > 0) {
            usleep($delayMs * 1000);
        }
    }
    echo json_encode(['rotations' => $rotations], JSON_UNESCAPED_SLASHES) . "\n";
    exit(0);
} catch (Throwable $e) {
    fwrite(STDERR, get_class($e) . ': ' . $e->getMessage() . "\n");
    exit(1);
}