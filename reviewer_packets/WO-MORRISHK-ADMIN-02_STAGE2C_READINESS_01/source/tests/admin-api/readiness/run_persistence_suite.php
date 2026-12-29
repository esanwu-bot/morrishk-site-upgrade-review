<?php
require __DIR__ . '/lib.php';

use app\components\admin\readiness\AuditGate;
use app\components\admin\readiness\CorruptAuditException;
use app\components\admin\readiness\PersistenceException;
use app\components\admin\readiness\PersistenceHelper;
use app\components\admin\readiness\ReadinessException;

$workDir = readiness_suite_start('persistence', $argv);
$workerDir = __DIR__ . '/workers';

// R01: actual PHP runtime + helper round trip.
echo "=== R01 PHP Persistence Helper ===\n";
check(PHP_VERSION === '7.4.3', 'R01_php_version_is_actual_target_7_4_3', PHP_VERSION);
check(extension_loaded('PDO') && extension_loaded('pdo_mysql'), 'R01_pdo_mysql_loaded');
check(extension_loaded('json') && extension_loaded('hash'), 'R01_json_hash_loaded');
check(!function_exists('fsync'), 'R01_fsync_absent_on_php_7_4_3_recorded_limitation');

$r01Dir = $workDir . '/r01_audit';
$helper = new PersistenceHelper($r01Dir);
check(is_dir($r01Dir) && is_file($helper->activeFile()), 'R01_helper_initializes_directory_and_active_file');
$rec = $helper->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r01-1',
    'product_id' => 10001,
    'before_revision' => 'sha256-' . str_repeat('1', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('2', 64),
    'actor' => 'r01-test',
]);
$all = $helper->readAll();
check(count($all) === 1 && $all[0]['record_id'] === $rec['record_id'], 'R01_append_then_scan_returns_persisted_record');
check(isset($all[0]['record_sha256']) && strlen($all[0]['record_sha256']) === 64 && ctype_xdigit($all[0]['record_sha256']), 'R01_checksum_field_present_and_valid_hex');
check($helper->fsyncUsed() === false, 'R01_runtime_fsync_not_called_recorded');

// R02: JSONL append completeness, ordering, checksum, secret rejection.
echo "=== R02 JSONL append ===\n";
$r02Dir = $workDir . '/r02_audit';
$h2 = new PersistenceHelper($r02Dir);
$beforeHash = hash_file('sha256', $h2->activeFile());
$r2a = $h2->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r02-a',
    'product_id' => 10001,
    'before_revision' => 'sha256-' . str_repeat('a', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('b', 64),
    'changed_fields' => ['Description'],
    'actor' => 'r02-test',
]);
$r2b = $h2->append([
    'event' => 'committed',
    'operation_id' => 'op-r02-a',
    'product_id' => 10001,
    'before_revision' => 'sha256-' . str_repeat('a', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('b', 64),
    'current_revision' => 'sha256-' . str_repeat('b', 64),
    'actor' => 'r02-test',
]);
$records = $h2->readAll();
check(count($records) === 2, 'R02_two_appends_two_records');
check($records[0]['event'] === 'pending_commit' && $records[1]['event'] === 'committed', 'R02_order_preserved');
$required = ['schema', 'record_id', 'recorded_at', 'event', 'operation_id', 'product_id', 'before_revision', 'expected_after_revision', 'record_sha256'];
$missing = [];
foreach ($required as $field) {
    if (!array_key_exists($field, $records[0])) {
        $missing[] = $field;
    }
}
check(empty($missing), 'R02_required_fields_complete', implode(',', $missing));
check($records[0]['record_id'] !== $records[1]['record_id'], 'R02_unique_record_ids');
check($h2->fsyncUsed() === false, 'R02_fsync_unavailable_limitation_recorded');
$sizeBeforeSecret = filesize($h2->activeFile());
$secretException = null;
try {
    $h2->append([
        'event' => 'committed',
        'operation_id' => 'op-secret-attempt',
        'product_id' => 10001,
        'access_token' => 'SYNTHETIC_SHOULD_NOT_PERSIST',
    ]);
} catch (Throwable $e) {
    $secretException = $e;
}
check($secretException instanceof PersistenceException, 'R02_secret_field_rejected', $secretException ? get_class($secretException) : 'none');
check(filesize($h2->activeFile()) === $sizeBeforeSecret, 'R02_rejected_secret_not_written');
$evidenceException = null;
try {
    $h2->append([
        'event' => 'committed',
        'operation_id' => 'op-evidence-attempt',
        'product_id' => 10001,
        'evidence' => ['full_payload' => 'SYNTHETIC_SHOULD_NOT_PERSIST'],
    ]);
} catch (Throwable $e) {
    $evidenceException = $e;
}
check($evidenceException instanceof PersistenceException, 'R02_full_evidence_key_rejected');
$contents = file_get_contents($h2->activeFile());
check(strpos($contents, 'SYNTHETIC_SHOULD_NOT_PERSIST') === false, 'R02_no_secret_value_in_file');
check(substr_count($contents, "\n") === 2, 'R02_exactly_two_newline_terminated_lines');
echo "R02_ACTIVE_FILE_SHA256 " . hash_file('sha256', $h2->activeFile()) . "\n";
echo "R02_CSV_RECORDS " . json_encode($records, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n";

// R03: persistence failure surfaced, no false success, recovery behavior.
echo "=== R03 Persistence failure ===\n";
$r03ValidDir = $workDir . '/r03_valid_audit';
$h3 = new PersistenceHelper($r03ValidDir);
$h3->append([
    'event' => 'pending_commit',
    'operation_id' => 'op-r03-valid',
    'product_id' => 10002,
    'before_revision' => 'sha256-' . str_repeat('c', 64),
    'expected_after_revision' => 'sha256-' . str_repeat('d', 64),
]);
$validHashBefore = hash_file('sha256', $h3->activeFile());

$badActiveDir = $workDir . '/r03_bad_active';
mkdir($badActiveDir, 0700, true);
mkdir($badActiveDir . '/audit.jsonl', 0700, true); // make active path a directory to force write failure
$h3bad = new PersistenceHelper($badActiveDir);
check_throws(function () use ($h3bad) {
    $h3bad->append([
        'event' => 'pending_commit',
        'operation_id' => 'op-r03-fail',
        'product_id' => 10003,
        'before_revision' => 'sha256-' . str_repeat('e', 64),
        'expected_after_revision' => 'sha256-' . str_repeat('f', 64),
    ]);
}, PersistenceException::class, 'R03_write_failure_throws_persistence_exception');
$gateBad = new AuditGate($h3bad);
check_throws(function () use ($gateBad) {
    $gateBad->assertProductWritable(10003);
}, ReadinessException::class, 'R03_scan_failure_fails_closed');

$fileAsDir = $workDir . '/r03_file_as_dir';
file_put_contents($fileAsDir, 'not a directory');
$constructorThrew = false;
try {
    new PersistenceHelper($fileAsDir, ['create_dir' => true]);
} catch (Throwable $e) {
    $constructorThrew = $e instanceof PersistenceException;
}
check($constructorThrew, 'R03_unwritable_audit_directory_surfaced');
check(hash_file('sha256', $h3->activeFile()) === $validHashBefore, 'R03_failed_other_target_does_not_touch_valid_audit');

// Corrupt line scan behavior (also supports R07 evidence).
$r03Corrupt = $workDir . '/r03_corrupt_audit';
mkdir($r03Corrupt, 0700, true);
file_put_contents($r03Corrupt . '/audit.jsonl', "{\"schema\":\"morrishk.admin.audit.v1\",\"event\":\"pending_commit\"\n");
$h3c = new PersistenceHelper($r03Corrupt, ['initialize' => false, 'create_dir' => false]);
$corruptThrew = false;
try {
    $h3c->readAll();
} catch (Throwable $e) {
    $corruptThrew = $e instanceof CorruptAuditException;
}
check($corruptThrew, 'R03_corrupt_jsonl_scan_fails_closed');
$gateCorrupt = new AuditGate($h3c);
$gateErr = null;
try {
    $gateCorrupt->assertProductWritable(10002);
} catch (Throwable $e) {
    $gateErr = $e;
}
check($gateErr !== null && $gateErr->getErrorCodeName() === 'AUDIT_GATE_UNAVAILABLE', 'R03_corrupt_gate_returns_50302_AUDIT_GATE_UNAVAILABLE');
echo "R03_VALID_AUDIT_SHA256_BEFORE " . $validHashBefore . "\n";
echo "R03_VALID_AUDIT_SHA256_AFTER " . hash_file('sha256', $h3->activeFile()) . "\n";

// R04: concurrent append from multiple processes.
echo "=== R04 Concurrent append ===\n";
$r04Dir = $workDir . '/r04_audit';
$h4 = new PersistenceHelper($r04Dir);
$php = readiness_php_binary();
$worker = $workerDir . '/append_worker.php';
$procs = [];
$workerCount = 4;
$recordCount = 25;
for ($w = 1; $w <= $workerCount; $w++) {
    $procs[$w] = readiness_proc_start([
        $php, $worker,
        '--audit-dir=' . $r04Dir,
        '--worker=' . $w,
        '--count=' . $recordCount,
        '--delay-ms=1',
        '--run-id=r04',
    ], dirname(__DIR__, 3));
}
$workerResults = [];
foreach ($procs as $w => $p) {
    $workerResults[$w] = readiness_proc_wait($p, 30);
}
$allWorkersOk = true;
foreach ($workerResults as $w => $res) {
    if ($res['exit_code'] !== 0) {
        $allWorkersOk = false;
        echo "R04_WORKER_{$w}_FAIL exit={$res['exit_code']} stderr={$res['stderr']}\n";
    }
}
check($allWorkersOk, 'R04_all_worker_processes_exit_0');
$r04Records = $h4->readAll();
check(count($r04Records) === $workerCount * $recordCount, 'R04_no_lost_records', 'count=' . count($r04Records));
$opIds = array_column($r04Records, 'operation_id');
check(count(array_unique($opIds)) === count($opIds), 'R04_no_duplicate_operation_ids');
$byWorker = [];
$orderOk = true;
foreach ($r04Records as $rec) {
    $w = $rec['details']['worker'];
    $seq = $rec['details']['seq'];
    $byWorker[$w][] = $seq;
}
for ($w = 1; $w <= $workerCount; $w++) {
    if (!isset($byWorker[$w]) || $byWorker[$w] !== range(1, $recordCount)) {
        $orderOk = false;
    }
}
check($orderOk, 'R04_per_worker_sequence_preserved_no_line_interleaving');
echo "R04_RECORD_COUNT " . count($r04Records) . "\n";

// R05: concurrent rotation and append coordination.
echo "=== R05 Audit rotation ===\n";
$r05Dir = $workDir . '/r05_audit';
$h5 = new PersistenceHelper($r05Dir);
$rotEmpty = $h5->rotate();
check($rotEmpty === null, 'R05_empty_active_rotate_returns_null');
$appender = readiness_proc_start([
    $php, $worker,
    '--audit-dir=' . $r05Dir,
    '--worker=9',
    '--count=60',
    '--delay-ms=10',
    '--run-id=r05',
], dirname(__DIR__, 3));
$rotator = readiness_proc_start([
    $php, $workerDir . '/rotate_worker.php',
    '--audit-dir=' . $r05Dir,
    '--iterations=30',
    '--delay-ms=15',
], dirname(__DIR__, 3));
$appRes = readiness_proc_wait($appender, 30);
$rotRes = readiness_proc_wait($rotator, 30);
check($appRes['exit_code'] === 0, 'R05_appender_exit_0', $appRes['stderr']);
check($rotRes['exit_code'] === 0, 'R05_rotator_exit_0', $rotRes['stderr']);
$rotJson = json_decode(trim($rotRes['stdout']), true);
$rotationCount = isset($rotJson['rotations']) ? count($rotJson['rotations']) : 0;
check($rotationCount >= 1, 'R05_rotation_occurred_during_appends', 'rotations=' . $rotationCount);
$r05Records = $h5->readAll();
check(count($r05Records) === 60, 'R05_no_lost_records_across_rotation', 'count=' . count($r05Records));
$seqs = [];
foreach ($r05Records as $rec) {
    $seqs[] = $rec['details']['seq'];
}
check($seqs === range(1, 60), 'R05_global_record_order_preserved_across_rotated_and_active_files');
$r05Files = readiness_dir_list($r05Dir);
$rotatedCount = count(array_filter($r05Files, static function ($f) {
    return (bool) preg_match('/^audit-[0-9]{6}\.jsonl$/', $f);
}));
check($rotatedCount === $rotationCount, 'R05_rotated_file_count_matches_worker_report', "files={$rotatedCount} reported={$rotationCount}");
echo "R05_FILES " . json_encode($r05Files, JSON_UNESCAPED_SLASHES) . "\n";

readiness_finish();