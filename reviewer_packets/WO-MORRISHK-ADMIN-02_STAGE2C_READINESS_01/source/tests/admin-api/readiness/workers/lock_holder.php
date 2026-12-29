<?php
require dirname(__DIR__, 4) . '/tools/admin-api/readiness_bootstrap.php';

use app\components\admin\readiness\ProcessLock;

$args = readiness_parse_cli_args($argv);
$lockFile = (string) ($args['lock-file'] ?? '');
$readyFile = (string) ($args['ready-file'] ?? '');
$holdMs = (int) ($args['hold-ms'] ?? 2000);
if ($lockFile === '' || $readyFile === '') {
    fwrite(STDERR, "Invalid lock holder args\n");
    exit(2);
}
try {
    $lock = ProcessLock::acquire($lockFile, 2000);
    file_put_contents($readyFile, 'locked');
    usleep(max(1, $holdMs) * 1000);
    $lock->release();
    exit(0);
} catch (Throwable $e) {
    fwrite(STDERR, get_class($e) . ': ' . $e->getMessage() . "\n");
    exit(1);
}